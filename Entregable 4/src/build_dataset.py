"""Construye el dataset de fine-tuning del NAVEGANTE (Entregable 4).

Cada ejemplo es un par (entrada, salida) con el MISMO formato que el Navegante ve y produce dentro
del sistema del D3:

    entrada  = prompts/navegante_v1.txt renderizado con observar() (igual que en orchestrator.py,
               configuracion `completo`: few-shot + lista de vecinos + memoria de visitadas)
    salida   = "Meta hacia: D | Elijo: MOV | (f, c) | valor: 0 | adyacente: sí"

Fuente de los datos
    Laberintos 9x9 NUEVOS generados con el mismo generador del D2/D3 (`maze.generar_laberinto`), con
    semillas disjuntas de las de evaluacion (evaluacion: id 0 = laberinto del D1, id i = semilla 2026+i,
    i=1..19). Entrenamiento: semillas 100000+i. Validacion: semillas 200000+i.

Como se produce cada salida correcta (etiquetado)
    Sin modelo mas grande: un BFS desde la meta da la distancia de cada celda libre a la meta. El
    movimiento correcto es un vecino libre cuya distancia es exactamente 1 menor (siguiente paso de una
    ruta optima). Si hay varios, se prefiere el no visitado y luego el orden Arriba, Abajo, Izquierda,
    Derecha. La coordenada y el valor se toman de la misma linea de "Movimientos posibles".

Que estados se incluyen
    Se recorre cada laberinto varias veces con una politica epsilon-optima: con prob. 1-eps se sigue la
    etiqueta y con prob. eps se da un paso libre al azar (eps en {0, 0.3, 0.6}). Asi el dataset tiene
    estados fuera de la ruta optima (desvios, celdas "(ya visitada)", callejones) y la etiqueta sigue
    siendo el paso optimo DESDE ese estado: el modelo aprende a recuperarse, que es justo donde fallaba.
    Una fraccion de ejemplos (por defecto 10%) incluye el bloque de correccion que el orquestador inserta
    en un reintento, con un motivo realista (muro / fuera del mapa).

Separacion del set de evaluacion
    Ademas de usar semillas disjuntas, se descarta cualquier laberinto de entrenamiento/validacion cuya
    matriz sea identica a la de uno de los 20 de evaluacion, y cualquier laberinto de validacion cuya
    matriz aparezca en entrenamiento. Los conteos quedan en data/ft/manifest.json.

Salidas (en data/ft/):
    train.jsonl, val.jsonl      un ejemplo por linea (prompt, completion y metadatos)
    manifest.json               configuracion, tamanos, estadisticas y verificacion de separacion
    muestra_revision.md         muestra aleatoria para la REVISION MANUAL (con casillas para marcar)

Uso (desde la carpeta "Entregable 4"):
    python -m src.build_dataset                       # valores por defecto
    python -m src.build_dataset --n-train 400 --n-val 40 --max-train 4000 --max-val 400
"""
import argparse
import hashlib
import json
import random
from collections import Counter, deque
from pathlib import Path

from .maze import generar_laberinto, DIRS
from .tools import Entorno, NOMBRES
from .prompts import plantilla_navegante, render_navegante, bloque_correccion
from .agents import parse_navegante

RAIZ = Path(__file__).resolve().parent.parent
EVAL_PATH = RAIZ / "data" / "laberintos_9x9.json"
OUT_DIR = RAIZ / "data" / "ft"

SEMILLA_TRAIN = 100_000
SEMILLA_VAL = 200_000
EPSILONS = (0.0, 0.3, 0.6)
MAX_PASOS = 81                      # igual que el sistema (Config.max_pasos)


# ---------------------------------------------------------------------------- utilidades
def hash_lab(lab):
    return hashlib.sha1(json.dumps(lab).encode()).hexdigest()[:16]


def distancias_a_meta(lab, meta):
    """BFS desde la meta: distancia (en pasos) de cada celda libre a la meta."""
    n = len(lab)
    dist = {tuple(meta): 0}
    q = deque([tuple(meta)])
    while q:
        r, c = q.popleft()
        for _, dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and lab[nr][nc] == 0 and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return dist


def meta_hacia(pos, meta):
    """Primer segmento de la salida, con el mismo estilo de los ejemplos del prompt:
    'Derecha', 'Abajo y Derecha', 'Arriba e Izquierda'."""
    partes = []
    df, dc = meta[0] - pos[0], meta[1] - pos[1]
    if df:
        partes.append("Abajo" if df > 0 else "Arriba")
    if dc:
        partes.append("Derecha" if dc > 0 else "Izquierda")
    if len(partes) == 2:
        return partes[0] + (" e " if partes[1].startswith("I") else " y ") + partes[1]
    return partes[0]


def movimientos_optimos(env, dist):
    """Vecinos libres que reducen en 1 la distancia a la meta, en orden Arriba..Derecha."""
    d = dist[env.pos]
    return [(nombre, celda) for nombre, celda in env.libres() if dist.get(celda) == d - 1]


def etiqueta(env, dist):
    opt = movimientos_optimos(env, dist)
    assert opt, f"sin movimiento optimo desde {env.pos}"
    no_visitados = [o for o in opt if o[1] not in env.visitadas]
    nombre, celda = (no_visitados or opt)[0]
    texto = (f"Meta hacia: {meta_hacia(env.pos, env.meta)} | Elijo: {nombre} | "
             f"({celda[0]}, {celda[1]}) | valor: 0 | adyacente: sí")
    return nombre, celda, texto, [o[0] for o in opt]


def correccion_realista(env, rng):
    """Bloque de reintento como lo arma orchestrator.py, con un movimiento ilegal plausible."""
    ilegales = []
    for nombre in NOMBRES:
        c = env.celda_de(nombre)
        if c is None:
            ilegales.append(f"{nombre} está fuera del mapa")
        elif env.valor(c) == 1:
            ilegales.append(f"{nombre} ({c[0]}, {c[1]}) es un muro (valor 1)")
    if not ilegales:
        return ""
    motivo = rng.choice(ilegales)
    return bloque_correccion(motivo, f"las únicas celdas libres vecinas son {env.texto_libres(env.libres())}")


# ---------------------------------------------------------------------------- generacion
def ejemplos_de_laberinto(lab, inicio, meta, seed, split, plantilla, rng, p_correccion):
    dist = distancias_a_meta(lab, meta)
    out = []
    for eps in EPSILONS:
        env = Entorno(lab, inicio, meta)
        paso = 0
        while env.pos != env.meta and len(env.ruta) - 1 < MAX_PASOS:
            paso += 1
            obs = env.observar()
            nombre, celda, texto, opt = etiqueta(env, dist)
            corr = correccion_realista(env, rng) if rng.random() < p_correccion else ""
            prompt = render_navegante(plantilla, obs, env, corr)
            out.append({
                "split": split, "seed": seed, "eps": eps, "paso": paso,
                "pos": list(env.pos), "meta": list(env.meta),
                "dist_meta": dist[env.pos],
                "movimiento": nombre, "optimos": opt,
                "elige_visitada": celda in env.visitadas,
                "contra_direccion_meta": nombre not in meta_hacia(env.pos, env.meta),
                "correccion": bool(corr),
                "prompt": prompt, "completion": texto,
            })
            # politica que genera los estados (la etiqueta NO depende de esto)
            if rng.random() < eps:
                env.mover(rng.choice(env.libres())[1])
            else:
                env.mover(celda)
    return out


def verificar(ej, lab):
    """Re-verifica cada etiqueta con el parser y las reglas del sistema (independiente de etiqueta())."""
    p = parse_navegante(ej["completion"])
    pos, meta = tuple(ej["pos"]), tuple(ej["meta"])
    env = Entorno(lab, pos, meta)
    celda = env.celda_de(p.nombre)
    assert p.nombre == ej["movimiento"], ej["completion"]
    assert celda is not None and env.valor(celda) == 0, "la etiqueta pisa un muro o sale del mapa"
    assert p.coord == celda and p.valor == 0, "coordenada o valor mal copiados"
    dist = distancias_a_meta(lab, meta)
    assert dist[celda] == dist[pos] - 1, "la etiqueta no acorta la distancia a la meta"


def construir_split(nombre, semilla_base, n_lab, max_ej, excluir, plantilla, rng, p_correccion):
    ejemplos, hashes, descartados = [], set(), 0
    i = 0
    while len(hashes) < n_lab:
        seed = semilla_base + i
        i += 1
        lab, inicio, meta = generar_laberinto(seed)
        h = hash_lab(lab)
        if h in excluir or h in hashes:
            descartados += 1
            continue
        hashes.add(h)
        ejs = ejemplos_de_laberinto(lab, tuple(inicio), tuple(meta), seed, nombre, plantilla, rng, p_correccion)
        for e in ejs:
            verificar(e, lab)
            e["hash_lab"] = h
            e["laberinto"] = lab
        ejemplos += ejs
    # quitar duplicados exactos (mismo prompt) y submuestrear
    vistos, unicos = set(), []
    for e in ejemplos:
        if e["prompt"] not in vistos:
            vistos.add(e["prompt"])
            unicos.append(e)
    rng.shuffle(unicos)
    if max_ej and len(unicos) > max_ej:
        unicos = unicos[:max_ej]
    for k, e in enumerate(unicos):
        e["id"] = f"{nombre}-{k:05d}"
    return unicos, hashes, descartados


def estadisticas(ejs):
    n = len(ejs) or 1
    return {
        "ejemplos": len(ejs),
        "laberintos": len({e["hash_lab"] for e in ejs}),
        "por_movimiento": dict(Counter(e["movimiento"] for e in ejs)),
        "frac_contra_direccion_meta": round(sum(e["contra_direccion_meta"] for e in ejs) / n, 3),
        "frac_elige_visitada": round(sum(e["elige_visitada"] for e in ejs) / n, 3),
        "frac_con_correccion": round(sum(e["correccion"] for e in ejs) / n, 3),
        "frac_varios_optimos": round(sum(len(e["optimos"]) > 1 for e in ejs) / n, 3),
        "por_eps": dict(Counter(str(e["eps"]) for e in ejs)),
    }


def dibujar(lab, pos, meta, visitadas=()):
    filas = []
    for r, fila in enumerate(lab):
        s = ""
        for c, v in enumerate(fila):
            if (r, c) == tuple(pos):
                s += " P"
            elif (r, c) == tuple(meta):
                s += " M"
            elif v == 1:
                s += " #"
            else:
                s += " ."
        filas.append(f"{r} {s}")
    return "   " + " ".join(str(c) for c in range(len(lab))) + "\n" + "\n".join(filas)


def escribir_muestra(ejs, n, rng, path):
    muestra = rng.sample(ejs, min(n, len(ejs)))
    lineas = ["# Muestra para revisión manual del dataset del Navegante",
              "",
              f"{len(muestra)} ejemplos elegidos al azar (semilla fija) de `train.jsonl`. Para cada uno, revisar a mano",
              "en el dibujo que el movimiento elegido (1) va a una celda libre, (2) tiene la coordenada correcta y",
              "(3) es un paso de una ruta más corta hacia la meta. Marcar [x] si es correcto y anotar cualquier error.",
              "P = posición actual, M = meta, # = muro, . = libre. Filas hacia abajo, columnas hacia la derecha.",
              "",
              "Revisado por: ____________________   Fecha: __________   Correctos: ___ / " + str(len(muestra)),
              ""]
    for e in muestra:
        lineas += [f"## {e['id']}  (semilla {e['seed']}, paso {e['paso']}, eps {e['eps']})",
                   "", "```", dibujar(e["laberinto"], e["pos"], e["meta"]), "```", "",
                   f"- Posición {tuple(e['pos'])} → meta {tuple(e['meta'])}, distancia BFS {e['dist_meta']}",
                   f"- Movimientos óptimos: {', '.join(e['optimos'])}",
                   f"- Salida: `{e['completion']}`",
                   "- [ ] correcto    Observación: ", ""]
    path.write_text("\n".join(lineas), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n-train", type=int, default=400, help="laberintos de entrenamiento")
    ap.add_argument("--n-val", type=int, default=40, help="laberintos de validacion")
    ap.add_argument("--max-train", type=int, default=4000, help="tope de ejemplos de entrenamiento (0 = sin tope)")
    ap.add_argument("--max-val", type=int, default=400, help="tope de ejemplos de validacion (0 = sin tope)")
    ap.add_argument("--p-correccion", type=float, default=0.10, help="fraccion con bloque de reintento")
    ap.add_argument("--n-muestra", type=int, default=50, help="ejemplos para la revision manual")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    a = ap.parse_args()

    rng = random.Random(a.seed)
    plantilla = plantilla_navegante("v1", fewshot=True, observar=True)   # mismo prompt que `completo`

    evaluacion = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    hashes_eval = {hash_lab(d["laberinto"]) for d in evaluacion}

    train, h_train, desc_train = construir_split("train", SEMILLA_TRAIN, a.n_train, a.max_train,
                                                 hashes_eval, plantilla, rng, a.p_correccion)
    val, h_val, desc_val = construir_split("val", SEMILLA_VAL, a.n_val, a.max_val,
                                           hashes_eval | h_train, plantilla, rng, a.p_correccion)

    # verificacion de separacion (se recalcula sobre lo que se escribe)
    sep = {
        "semillas_evaluacion": "id 0 = laberinto del Entregable 1; id i = 2026+i (i = 1..19)",
        "semillas_train": f"{SEMILLA_TRAIN}..", "semillas_val": f"{SEMILLA_VAL}..",
        "laberintos_eval": len(hashes_eval),
        "coincidencias_train_eval": len({e["hash_lab"] for e in train} & hashes_eval),
        "coincidencias_val_eval": len({e["hash_lab"] for e in val} & hashes_eval),
        "coincidencias_train_val": len({e["hash_lab"] for e in train} & {e["hash_lab"] for e in val}),
        "descartados_por_coincidir": {"train": desc_train, "val": desc_val},
    }
    assert sep["coincidencias_train_eval"] == sep["coincidencias_val_eval"] == sep["coincidencias_train_val"] == 0

    a.out.mkdir(parents=True, exist_ok=True)
    for nombre, ejs in (("train", train), ("val", val)):
        with open(a.out / f"{nombre}.jsonl", "w", encoding="utf-8") as f:
            for e in ejs:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
    manifest = {
        "agente": "Navegante", "prompt": "prompts/navegante_v1.txt (few-shot + observar, config `completo`)",
        "fuente": "laberintos 9x9 generados con maze.generar_laberinto (mismo generador del D2/D3)",
        "etiquetado": "BFS desde la meta; salida = siguiente paso de una ruta optima (sin modelo mas grande)",
        "politica_de_estados": f"epsilon-optima, eps en {list(EPSILONS)}; max {MAX_PASOS} pasos",
        "args": {k: str(v) for k, v in vars(a).items()},
        "train": estadisticas(train), "val": estadisticas(val), "separacion": sep,
    }
    (a.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    escribir_muestra(train, a.n_muestra, random.Random(a.seed + 1), a.out / "muestra_revision.md")

    print(json.dumps({k: manifest[k] for k in ("train", "val", "separacion")}, ensure_ascii=False, indent=2))
    print(f"\nEscrito en {a.out}")


if __name__ == "__main__":
    main()
