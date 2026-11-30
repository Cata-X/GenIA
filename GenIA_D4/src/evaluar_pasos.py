"""Evaluacion por paso del Navegante, fuera del sistema: Navegante base vs Navegante ajustado sobre los
MISMOS estados del split `prueba` (laberintos de semillas 300000+, que no estan ni en train/val ni en los
20 de evaluacion).

Mide el rol del agente aislado del resto del sistema y con mucho mas N que los 20 laberintos: cada estado
recibe una salida greedy (T=0) de cada modelo, con exactamente el mismo prompt, y se clasifica con las
mismas categorias de `calidad_navegante` (valida y optima, valida no acerca, muro/borde,
nombre≠coordenada, ilegible). La comparacion es pareada (McNemar exacto) sobre "valida" y "optima".

    python -m src.evaluar_pasos --adapter USUARIO/repo --adapter-revision <commit> --n 400
    python -m src.evaluar_pasos --llm simulado --n 50          # ensayo sin GPU
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from .calidad_navegante import CATEGORIAS, clasificar
from .datos_ft import leer_jsonl
from .evaluate import RAIZ


def evaluar_pasos(llm, path=None, n=None, lote=8, max_new_tokens=60, out_dir=None):
    import pandas as pd
    path = Path(path or RAIZ / "data" / "ft" / "prueba.jsonl")
    datos = leer_jsonl(path)[: n or None]
    prompts = [x["prompt"] for x in datos]
    salidas = {}
    for nombre, usar in [("base", False), ("ajustado", True)]:
        v = llm.vista(usar)
        salidas[nombre] = []
        for i in range(0, len(prompts), lote):
            salidas[nombre] += v.generar_lote(prompts[i:i + lote], max_new_tokens, lote_max=lote)
            print(f"\r{nombre}: {len(salidas[nombre])}/{len(prompts)}", end="", flush=True)
        print()
    filas = []
    for k, x in enumerate(datos):
        fila = {"indice": k, "semilla_lab": x["semilla_lab"], "tipo": x["tipo"], "pos": tuple(x["pos"]),
                "meta": tuple(x["meta"]), "meta_bloqueada": x["meta_bloqueada"], "objetivo": x["respuesta"]}
        for nombre in salidas:
            cat, _ = clasificar(x["lab"], tuple(x["pos"]), tuple(x["meta"]), salidas[nombre][k])
            fila[f"salida_{nombre}"] = salidas[nombre][k].strip()
            fila[f"cat_{nombre}"] = cat
        filas.append(fila)
    df = pd.DataFrame(filas)
    res = resumen_pasos(df)
    out_dir = Path(out_dir or RAIZ / "results")
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / "pasos_prueba.csv", index=False)
    res["tabla"].to_csv(out_dir / "pasos_resumen.csv", index=False)
    (out_dir / "pasos_resumen.json").write_text(json.dumps(
        {k: v for k, v in res.items() if k != "tabla"}, ensure_ascii=False, indent=2), encoding="utf-8")
    return df, res


def resumen_pasos(df):
    import pandas as pd
    from .analisis import wilson, mcnemar_exacto
    n = len(df)
    filas = []
    for nombre in ["base", "ajustado"]:
        c = Counter(df[f"cat_{nombre}"])
        fila = {"Navegante": nombre, "n": n}
        for cat in CATEGORIAS:
            fila[cat] = c[cat]
        val = c["válida y óptima"] + c["válida, no acerca"]
        lo, hi = wilson(val, n)
        fila.update({"% válidas": round(100 * val / n, 1), "IC95 válidas": f"{100 * lo:.0f}–{100 * hi:.0f}",
                     "% óptimas": round(100 * c["válida y óptima"] / n, 1)})
        trampa = df[df.meta_bloqueada]
        if len(trampa):
            fila["% válidas con la meta bloqueada"] = round(
                100 * trampa[f"cat_{nombre}"].isin(["válida y óptima", "válida, no acerca"]).mean(), 1)
        filas.append(fila)
    valida = lambda s: s.isin(["válida y óptima", "válida, no acerca"])
    b, c, p = mcnemar_exacto(valida(df.cat_base), valida(df.cat_ajustado))
    bo, co, po = mcnemar_exacto(df.cat_base == "válida y óptima", df.cat_ajustado == "válida y óptima")
    return {"tabla": pd.DataFrame(filas), "n": n,
            "mcnemar_validas": {"solo_base": b, "solo_ajustado": c, "p": p},
            "mcnemar_optimas": {"solo_base": bo, "solo_ajustado": co, "p": po}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--llm", choices=["qwen", "simulado"], default="qwen")
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--adapter-revision", default=None)
    ap.add_argument("--datos", default=None, help="jsonl de estados (default data/ft/prueba.jsonl)")
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--lote", type=int, default=8)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    if a.llm == "qwen":
        from .llm import QwenLLM
        assert a.adapter, "Falta --adapter (repo de Hugging Face o carpeta local)"
        llm = QwenLLM(adapter=a.adapter, adapter_revision=a.adapter_revision)
    else:
        from .llm_simulado import LLMSimulado
        llm = LLMSimulado()
    df, res = evaluar_pasos(llm, a.datos, a.n, a.lote, out_dir=a.out)
    import pandas as pd
    pd.set_option("display.width", 220)
    print(res["tabla"].to_string(index=False))
    print("McNemar (válidas):", res["mcnemar_validas"], "| McNemar (óptimas):", res["mcnemar_optimas"])


if __name__ == "__main__":
    main()
