"""Calidad de las propuestas del Navegante, leida de las trazas del sistema (D3 y D4).

Cada propuesta (cada muestra de las k=3 por ronda) se clasifica contra el laberinto real:

    ilegible              no se pudo leer un movimiento y una coordenada
    nombre≠coordenada     la coordenada escrita no es la celda a la que lleva el nombre (el fallo del D1-D3)
    muro/borde            nombre y coordenada coinciden, pero la celda es muro o esta fuera del mapa
    válida, no acerca     celda libre y coherente, pero no baja la distancia BFS a la meta
    válida y óptima       celda libre y coherente que baja en 1 la distancia BFS a la meta

Ademas: de los "muro/borde", cuantos van en la direccion de la meta (el sesgo diagnosticado en el D3), y
de los "nombre≠coordenada", cuantos escriben una coordenada que ni siquiera es vecina.

    python -m src.calidad_navegante                                   # D3 completo vs D4 ft_navegante
    python -m src.calidad_navegante --traza X.jsonl --traza Y.jsonl   # cualquier conjunto de trazas
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

from .agents import parse_navegante
from .datos_ft import distancias
from .evaluate import RAIZ, cargar_dataset
from .maze import generar_laberinto
from .tools import DELTA, NOMBRES

CATEGORIAS = ["válida y óptima", "válida, no acerca", "muro/borde", "nombre≠coordenada", "ilegible"]


def clasificar(lab, pos, meta, texto, dist=None):
    """Devuelve (categoria, detalles) para UNA salida del Navegante en la posicion `pos`."""
    dist = dist or distancias(lab, meta)
    n = len(lab)
    p = parse_navegante(texto)
    det = {}
    if p.nombre is None or p.coord is None:
        return "ilegible", det
    dr, dc = DELTA[p.nombre]
    cn = (pos[0] + dr, pos[1] + dc)
    libre = lambda c: 0 <= c[0] < n and 0 <= c[1] < n and lab[c[0]][c[1]] == 0
    if tuple(p.coord) != cn:
        det["coord_no_vecina"] = abs(p.coord[0] - pos[0]) + abs(p.coord[1] - pos[1]) != 1
        return "nombre≠coordenada", det
    if not libre(cn):
        mf, mc = meta[0] - pos[0], meta[1] - pos[1]
        hacia = {"Abajo" if mf > 0 else "Arriba"} if mf else set()
        hacia |= ({"Derecha" if mc > 0 else "Izquierda"} if mc else set())
        det["hacia_meta"] = p.nombre in hacia
        return "muro/borde", det
    return ("válida y óptima" if dist.get(cn, 10**9) < dist.get(tuple(pos), 10**9) else "válida, no acerca"), det


def _lab_de(id_, labs):
    if id_ in labs:
        return labs[id_]
    lab, a, b = generar_laberinto(int(id_))                 # trazas de demo: id = semilla de la demo
    return {"laberinto": lab, "inicio": a, "meta": b}


def calidad_traza(path, labs=None):
    labs = labs or {x["id"]: x for x in cargar_dataset(None, 20)}
    cats, extra, dist_cache = Counter(), Counter(), {}
    with open(path, encoding="utf-8") as f:
        for linea in f:
            ev = json.loads(linea)
            if ev.get("tipo") != "mensaje" or not str(ev.get("de", "")).startswith("Navegante") \
                    or "sombra" in str(ev.get("de", "")):
                continue
            x = _lab_de(ev["id"], labs)
            key = ev["id"]
            if key not in dist_cache:
                dist_cache[key] = distancias(x["laberinto"], tuple(x["meta"]))
            c, det = clasificar(x["laberinto"], tuple(ev["pos"]), tuple(x["meta"]), ev["contenido"], dist_cache[key])
            cats[c] += 1
            for k, v in det.items():
                extra[k] += int(v)
    n = sum(cats.values())
    fila = {"propuestas": n}
    for c in CATEGORIAS:
        fila[c] = cats[c]
        fila[f"% {c}"] = round(100 * cats[c] / n, 1) if n else float("nan")
    fila["% válidas"] = round(100 * (cats["válida y óptima"] + cats["válida, no acerca"]) / n, 1) if n else float("nan")
    fila["muro hacia la meta"] = extra["hacia_meta"]
    fila["coord no vecina"] = extra["coord_no_vecina"]
    return fila


def tabla(trazas):
    import pandas as pd
    labs = {x["id"]: x for x in cargar_dataset(None, 20)}
    filas = []
    for nombre, path in trazas.items():
        if Path(path).exists():
            filas.append({"sistema": nombre, **calidad_traza(path, labs)})
        else:
            print(f"(no existe {path}: se omite)")
    return pd.DataFrame(filas)


def trazas_por_defecto():
    d3 = RAIZ.parent / "GenIA_D3" / "traces" / "completo.jsonl"
    return {"D3 completo (Navegante base)": d3 if d3.exists() else RAIZ / "traces" / "completo.jsonl",
            "D4 ft_navegante (Navegante ajustado)": RAIZ / "traces" / "ft_navegante.jsonl",
            "D4 ft_sin_critico": RAIZ / "traces" / "ft_sin_critico.jsonl"}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--traza", action="append", default=None, help="ruta a un .jsonl (repetible)")
    ap.add_argument("--out", default=str(RAIZ / "results" / "calidad_navegante.csv"))
    a = ap.parse_args(argv)
    trazas = {Path(t).stem: t for t in a.traza} if a.traza else trazas_por_defecto()
    t = tabla(trazas)
    import pandas as pd
    pd.set_option("display.width", 220)
    print(t.to_string(index=False))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(a.out, index=False)
    print(f"\nEscrito: {a.out}")


if __name__ == "__main__":
    main()
