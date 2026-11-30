"""Dataset de fine-tuning del Navegante (Entregable 4).

Cada ejemplo es un par (entrada, salida) para el ROL del Navegante:

    entrada  = el prompt EXACTO que recibe el Navegante en el sistema del D3: prompts/navegante_v1.txt
               rellenado con observar() del entorno (mismas funciones del D3: Entorno.observar,
               plantilla_navegante, render_navegante, bloque_correccion). No se cambia el prompt: el
               agente ajustado recibe lo mismo que el agente base, asi el efecto medido es el de los pesos.
    salida   = una linea en el formato del prompt, construida por PROGRAMA (no por otro modelo):
               "Meta hacia: D | Elijo: MOV | (f, c) | valor: 0 | adyacente: sí"
               MOV  = un movimiento optimo segun BFS desde la posicion actual hasta la meta
                      (si hay empate, se prefiere una celda no visitada y luego el orden Arriba, Abajo,
                      Izquierda, Derecha).
               (f, c) = la coordenada de ESA misma linea de "Movimientos posibles" (copiada, no calculada).

Las dos causas de error del Navegante diagnosticadas en las trazas del D3 quedan cubiertas por la etiqueta:
nombre != coordenada (46 % de sus propuestas) y elegir el muro que esta en la direccion de la meta (22 %).

Estados (para que el modelo no vea solo rutas perfectas):
    ruta_optima   episodios que siguen siempre la etiqueta (eps = 0).
    desvio        episodios con exploracion: con prob. eps el caminante toma un vecino libre al azar,
                  asi aparecen celdas "(ya visitada)", historiales con vueltas y callejones sin salida.
                  La etiqueta sigue siendo la jugada optima DESDE donde quedo (como DAgger con experto BFS).
    reintento     copia de un estado con el bloque <correccion> que el orquestador agrega cuando ninguna
                  propuesta sobrevivio (motivo = el que genera validar() para un movimiento ilegal tipico).

Separacion del set de evaluacion: los 20 laberintos de evaluacion (id 0 = D1, ids 1-19 = semillas
2027-2045) nunca se usan. Train/val/prueba salen de semillas disjuntas (100000+, 200000+, 300000+), fuera
tambien del rango de la demo (10000-99999). `verificar_separacion` compara el hash de cada grilla contra
los de evaluacion y entre splits, y falla si hay alguna coincidencia.

Uso (desde la raiz del repo):
    python -m src.datos_ft                         # 4000 train / 400 val / 400 prueba en data/ft/
    python -m src.datos_ft --train 6000 --val 400 --prueba 400 --out data/ft
"""
import argparse
import hashlib
import json
import random
import re
from collections import Counter, deque
from pathlib import Path

from .maze import generar_laberinto
from .tools import Entorno, NOMBRES, DELTA
from .prompts import plantilla_navegante, render_navegante, bloque_correccion
from .agents import parse_navegante

RAIZ = Path(__file__).resolve().parent.parent
SEMILLAS = {"train": 100_000, "val": 200_000, "prueba": 300_000}
VERSION_PROMPTS = "v1"


# ============================================================================ utilidades
def hash_grilla(lab):
    return hashlib.sha1(json.dumps(lab, separators=(",", ":")).encode()).hexdigest()[:16]


def distancias(lab, meta):
    """Distancia BFS de cada celda libre a la meta."""
    n = len(lab)
    meta = tuple(meta)
    dist = {meta: 0}
    q = deque([meta])
    while q:
        f, c = q.popleft()
        for _, dr, dc in [(n_, *DELTA[n_]) for n_ in NOMBRES]:
            g = (f + dr, c + dc)
            if 0 <= g[0] < n and 0 <= g[1] < n and lab[g[0]][g[1]] == 0 and g not in dist:
                dist[g] = dist[(f, c)] + 1
                q.append(g)
    return dist


def meta_hacia(direccion):
    """'Abajo (2 filas) y Izquierda (6 columnas)' -> 'Abajo e Izquierda' (mismo estilo que los ejemplos)."""
    nombres = re.findall(r"(Arriba|Abajo|Izquierda|Derecha)", direccion)
    if len(nombres) == 2:
        conj = "e" if nombres[1].startswith("I") else "y"
        return f"{nombres[0]} {conj} {nombres[1]}"
    return nombres[0] if nombres else ""


def jugadas_optimas(env, dist):
    """Vecinos libres que bajan en 1 la distancia BFS a la meta: [(nombre, celda), ...]."""
    d0 = dist[env.pos]
    return [(nm, c) for nm, c in env.libres() if dist.get(c, 10**9) == d0 - 1]


def elegir_etiqueta(env, optimas):
    """Desempate: no visitada primero, luego el orden Arriba, Abajo, Izquierda, Derecha."""
    return min(optimas, key=lambda x: (x[1] in env.visitadas, NOMBRES.index(x[0])))


def respuesta(obs, nombre, celda):
    return (f"Meta hacia: {meta_hacia(obs.direccion_meta)} | Elijo: {nombre} | "
            f"({celda[0]}, {celda[1]}) | valor: 0 | adyacente: sí")


def _direcciones_meta(direccion):
    return set(re.findall(r"(Arriba|Abajo|Izquierda|Derecha)", direccion))


# ============================================================================ un estado -> un ejemplo
def ejemplo(env, dist, plantilla, split, semilla_lab, episodio, tipo, rng, p_reintento):
    obs = env.observar()
    optimas = jugadas_optimas(env, dist)
    nombre, celda = elegir_etiqueta(env, optimas)
    correccion, motivo = "", None
    if tipo != "ruta_optima" and rng.random() < p_reintento:
        malos = [nm for nm in NOMBRES if env.celda_de(nm) is None or env.valor(env.celda_de(nm)) == 1]
        if malos:
            hacia = _direcciones_meta(obs.direccion_meta)
            preferidos = [nm for nm in malos if nm in hacia] or malos     # el error tipico: ir hacia la meta
            malo = rng.choice(preferidos)
            cm = env.celda_de(malo) or (env.pos[0] + DELTA[malo][0], env.pos[1] + DELTA[malo][1])
            motivo = env.validar(malo, cm, 0).motivo
            if rng.random() < 0.5:                                      # estilo del Critico: agrega libres
                motivo += f". Celdas libres: {env.texto_libres(env.libres())}."
            correccion = bloque_correccion(
                motivo, f"las únicas celdas libres vecinas son {env.texto_libres(env.libres())}", VERSION_PROMPTS)
            tipo = "reintento"
    prompt = render_navegante(plantilla, obs, env, correccion, VERSION_PROMPTS)
    hacia = _direcciones_meta(obs.direccion_meta)
    bloqueada = any(env.celda_de(nm) is None or env.valor(env.celda_de(nm)) == 1 for nm in hacia)
    return {
        "split": split, "semilla_lab": semilla_lab, "hash_lab": hash_grilla(env.lab), "episodio": episodio,
        "tipo": tipo, "lab": env.lab, "pos": list(env.pos), "meta": list(env.meta),
        "ruta": [list(p) for p in env.ruta], "dist_meta": dist[env.pos],
        "optimas": [[nm, list(c)] for nm, c in optimas], "libres": [[nm, list(c)] for nm, c in env.libres()],
        "nombre_objetivo": nombre, "celda_objetivo": list(celda),
        "meta_bloqueada": bloqueada,                         # algun vecino en direccion de la meta es muro/borde
        "aleja_de_meta": nombre not in hacia,                # la jugada correcta NO va hacia la meta
        "a_visitada": celda in env.visitadas,                # retroceso (callejon sin salida)
        "motivo_correccion": motivo,
        "prompt": prompt, "respuesta": respuesta(obs, nombre, celda),
    }


# ============================================================================ episodios
def episodios_de_laberinto(lab, semilla_lab, split, plantilla, rng, n_episodios=3, eps_opciones=(0.0, 0.3, 0.6),
                           dist_min=6, max_pasos=40, p_guardar=0.3, p_reintento=0.15):
    n = len(lab)
    libres = [(f, c) for f in range(n) for c in range(n) if lab[f][c] == 0]
    out = []
    for e in range(n_episodios):
        for _ in range(200):                                   # inicio y meta a distancia >= dist_min
            a, b = rng.sample(libres, 2)
            dist = distancias(lab, b)
            if dist.get(a, 0) >= dist_min:
                break
        else:
            continue
        eps = eps_opciones[e % len(eps_opciones)]
        tipo = "ruta_optima" if eps == 0 else "desvio"
        env = Entorno(lab, a, b)
        pasos = 0
        while env.pos != env.meta and pasos < max_pasos:
            if rng.random() < p_guardar:
                out.append(ejemplo(env, dist, plantilla, split, semilla_lab, e, tipo, rng, p_reintento))
            optimas = jugadas_optimas(env, dist)
            if eps and rng.random() < eps:                     # exploracion: vecino libre al azar
                vecinos = env.libres()
                nuevos = [x for x in vecinos if x[1] not in env.visitadas]
                _, celda = rng.choice(nuevos if (nuevos and rng.random() < 0.7) else vecinos)
            else:
                _, celda = elegir_etiqueta(env, optimas)
            env.mover(celda)
            pasos += 1
    return out


def construir_split(split, n_ejemplos, seed=0, **kw):
    rng = random.Random(f"{split}-{seed}")
    plantilla = plantilla_navegante(VERSION_PROMPTS, fewshot=True, observar=True)
    datos, i = [], 0
    while len(datos) < n_ejemplos:
        s = SEMILLAS[split] + i
        lab, _, _ = generar_laberinto(s)                       # mismo generador que los 20 de evaluacion
        datos += episodios_de_laberinto(lab, s, split, plantilla, rng, **kw)
        i += 1
    rng.shuffle(datos)
    return datos[:n_ejemplos]


# ============================================================================ verificaciones
def verificar_etiquetas(datos):
    """100 % automatico: la salida se parsea con el MISMO parser del sistema, validar() la aprueba
    (nombre = coordenada, celda libre) y la celda es una jugada optima segun BFS."""
    malos = []
    for k, x in enumerate(datos):
        p = parse_navegante(x["respuesta"])
        env = Entorno(x["lab"], tuple(x["ruta"][0]), tuple(x["meta"]))
        env.pos = tuple(x["pos"])
        h = env.validar(p.nombre, p.coord, p.valor)
        optimas = {tuple(c) for _, c in x["optimas"]}
        if h.esperado[0] != "APRUEBO" or tuple(p.coord) not in optimas or p.valor != 0:
            malos.append(k)
    return malos


def verificar_separacion(splits, eval_path=None):
    eval_path = Path(eval_path or RAIZ / "data" / "laberintos_9x9.json")
    evaluacion = json.loads(eval_path.read_text(encoding="utf-8"))
    h_eval = {hash_grilla(x["laberinto"]) for x in evaluacion}
    hashes = {s: {x["hash_lab"] for x in d} for s, d in splits.items()}
    semillas = {s: sorted({x["semilla_lab"] for x in d}) for s, d in splits.items()}
    rep = {
        "laberintos_evaluacion": len(h_eval),
        "laberintos_por_split": {s: len(h) for s, h in hashes.items()},
        "rango_semillas": {s: [v[0], v[-1]] for s, v in semillas.items()},
        "semillas_evaluacion": "id 0 = laberinto del D1; ids 1-19 = semillas 2027-2045",
        "coincidencias_con_evaluacion": {s: len(h & h_eval) for s, h in hashes.items()},
        "coincidencias_entre_splits": {
            f"{a}-{b}": len(hashes[a] & hashes[b]) for a in hashes for b in hashes if a < b},
    }
    rep["ok"] = (all(v == 0 for v in rep["coincidencias_con_evaluacion"].values())
                 and all(v == 0 for v in rep["coincidencias_entre_splits"].values()))
    return rep


def _situacion(prompt):
    return prompt.split("<situacion>")[-1].split("</situacion>")[0]


def estadisticas(datos):
    n = len(datos)
    tipos = Counter(x["tipo"] for x in datos)
    return {
        "n": n,
        "laberintos": len({x["hash_lab"] for x in datos}),
        "por_tipo": dict(tipos),
        "movimiento_objetivo": dict(Counter(x["nombre_objetivo"] for x in datos)),
        "frac_meta_bloqueada": round(sum(x["meta_bloqueada"] for x in datos) / n, 3),
        "frac_aleja_de_meta": round(sum(x["aleja_de_meta"] for x in datos) / n, 3),
        "frac_retroceso_a_visitada": round(sum(x["a_visitada"] for x in datos) / n, 3),
        "frac_con_visitadas_en_vecinos": round(sum("(ya visitada)" in _situacion(x["prompt"]) for x in datos) / n, 3),
        "dist_meta_prom": round(sum(x["dist_meta"] for x in datos) / n, 2),
        "largo_prompt_caracteres_prom": round(sum(len(x["prompt"]) for x in datos) / n),
    }


# ============================================================================ muestra para revision manual
def _ascii(x):
    pos, meta = tuple(x["pos"]), tuple(x["meta"])
    vis = {tuple(p) for p in x["ruta"]}
    filas = ["     " + " ".join(str(c) for c in range(len(x["lab"])))]
    for f, fila in enumerate(x["lab"]):
        s = []
        for c, v in enumerate(fila):
            s.append("P" if (f, c) == pos else "M" if (f, c) == meta else "#" if v else "v" if (f, c) in vis else ".")
        filas.append(f"  {f}  " + " ".join(s))
    return "\n".join(filas)


def muestra_revision(datos, n=50, seed=7):
    """Muestra al azar (semilla fija) para que el equipo revise a mano. Se escribe en Markdown (para leer)
    y CSV (para anotar). El revisor comprueba en el mapa: (1) la celda de la respuesta es vecina y libre,
    (2) el nombre corresponde a esa celda, (3) la jugada acerca a la meta por un camino mas corto."""
    rng = random.Random(seed)
    idx = sorted(rng.sample(range(len(datos)), min(n, len(datos))))
    md = ["# Muestra para revisión manual del dataset del Navegante", "",
          f"{len(idx)} ejemplos elegidos al azar (semilla {seed}) de `train.jsonl`. "
          "Leyenda: P = posición, M = meta, # = muro, v = visitada, . = libre.",
          "Por cada ejemplo, marquen en `muestra_revision.csv`: `correcta` (sí/no), `revisor` y una nota si algo falla.", ""]
    filas = []
    for k in idx:
        x = datos[k]
        vecinos = _situacion(x["prompt"]).split("Movimientos posibles:\n")[-1].strip()
        md += [f"## Ejemplo {k} — laberinto semilla {x['semilla_lab']}, tipo `{x['tipo']}`", "",
               f"Posición {tuple(x['pos'])}, meta {tuple(x['meta'])}, distancia BFS {x['dist_meta']}", "",
               "```", _ascii(x), "", vecinos, "```",
               (f"Corrección recibida: {x['motivo_correccion']}\n" if x["motivo_correccion"] else ""),
               f"**Respuesta (etiqueta):** `{x['respuesta']}`", ""]
        filas.append({"indice": k, "semilla_lab": x["semilla_lab"], "tipo": x["tipo"], "pos": tuple(x["pos"]),
                      "meta": tuple(x["meta"]), "respuesta": x["respuesta"], "correcta": "", "revisor": "", "nota": ""})
    return "\n".join(md), filas


# ============================================================================ CLI
def escribir_jsonl(path, datos):
    with open(path, "w", encoding="utf-8") as f:
        for x in datos:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")


def leer_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def sha256_archivo(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv=None):
    import csv
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train", type=int, default=4000)
    ap.add_argument("--val", type=int, default=400)
    ap.add_argument("--prueba", type=int, default=400)
    ap.add_argument("--out", default=str(RAIZ / "data" / "ft"))
    ap.add_argument("--muestra", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    splits = {s: construir_split(s, n, a.seed) for s, n in [("train", a.train), ("val", a.val), ("prueba", a.prueba)]}
    for s, d in splits.items():
        malos = verificar_etiquetas(d)
        assert not malos, f"{len(malos)} etiquetas invalidas en {s}: {malos[:5]}"
    sep = verificar_separacion(splits)
    assert sep["ok"], f"Separacion fallida: {sep}"

    info = {"version_prompts": VERSION_PROMPTS, "origen_etiquetas": "BFS (programa); ningun modelo genera salidas",
            "verificacion_automatica": "100 % de los ejemplos: parse_navegante + validar() = APRUEBO + jugada optima BFS",
            "separacion": sep, "splits": {}}
    for s, d in splits.items():
        p = out / f"{s}.jsonl"
        escribir_jsonl(p, d)
        info["splits"][s] = {**estadisticas(d), "archivo": p.name, "sha256": sha256_archivo(p)}
    md, filas = muestra_revision(splits["train"], a.muestra)
    (out / "muestra_revision.md").write_text(md, encoding="utf-8")
    with open(out / "muestra_revision.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    info["muestra_revision"] = {"n": len(filas), "semilla": 7, "archivo": "muestra_revision.csv"}
    (out / "estadisticas.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return info


if __name__ == "__main__":
    main()
