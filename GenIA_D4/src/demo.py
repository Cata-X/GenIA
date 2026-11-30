"""Demo para el video del D4 (<= 3 min): un laberinto NUEVO, Navegante base vs Navegante ajustado sobre
la MISMA entrada, con los mensajes entre agentes visibles.

    python -m src.demo --adapter USUARIO/repo --adapter-revision <commit>               # semilla al azar
    python -m src.demo --adapter ... --semilla 12345 --sistema-base                    # + corrida completa base
    python -m src.demo --llm simulado                                                  # ensayo sin GPU

Que se ve:
  1. El sistema con el Navegante AJUSTADO recorre el laberinto (mensajes Orquestador / Navegante (ajustado) /
     Crítico / Árbitro / Entorno, en vivo).
  2. En cada ronda, con el mismo prompt y la misma semilla, se le pide su respuesta al Navegante BASE
     ("Navegante base (sombra)"); se imprime al lado, marcada ✓ (valida) o ✗ (con su tipo de error). La
     sombra no cambia el recorrido: solo muestra que haria el agente base ante la misma entrada.
  3. Opcional (--sistema-base): el sistema del D3 completo (Navegante base) en el mismo laberinto.
Las trazas completas (con prompts) quedan en traces/demo_<semilla>_ft.jsonl y traces/demo_<semilla>_base.jsonl.
"""
import argparse
import random
from pathlib import Path

from .calidad_navegante import clasificar
from .datos_ft import distancias
from .evaluate import RAIZ
from .maze import bfs, dibujar, generar_laberinto
from .orchestrator import CONFIGS, Tracer, resolver

MARCA = {"válida y óptima": "✓ óptima", "válida, no acerca": "✓ válida", "muro/borde": "✗ muro/borde",
         "nombre≠coordenada": "✗ nombre≠coord", "ilegible": "✗ ilegible"}


def observador_sombra(llm, lab, meta, k, temperatura):
    """Pide al Navegante base k respuestas con el mismo prompt y semilla que recibio el ajustado."""
    dist = distancias(lab, meta)
    base = llm.vista(False)
    cuenta = {"base_validas": 0, "ft_validas": 0, "total": 0}

    def obs(prompt, props_ft, seed, tr):
        sal = base.generar(prompt, 60, n=k, temperatura=temperatura if k > 1 else 0.0, seed=seed)
        pos = tuple(tr.contexto["pos"])
        for s_ft, s_b in zip([p.crudo for p in props_ft], sal):
            c_ft, _ = clasificar(lab, pos, meta, s_ft, dist)
            c_b, _ = clasificar(lab, pos, meta, s_b, dist)
            cuenta["total"] += 1
            cuenta["ft_validas"] += c_ft.startswith("válida")
            cuenta["base_validas"] += c_b.startswith("válida")
            tr.msg("Navegante base (sombra)", "Demo", f"{s_b.strip()}   [{MARCA[c_b]}]  vs ajustado [{MARCA[c_ft]}]")
    return obs, cuenta


def demo(llm, semilla=None, sistema_base=False, traces_dir=None):
    semilla = semilla or random.randint(10_000, 99_999)
    lab, a, b = generar_laberinto(semilla)
    print(f"Semilla de la demo: {semilla} | inicio {a} | meta {b} | óptimo {len(bfs(lab, a, b)) - 1} pasos")
    print(f"Modelo: {llm.descripcion}\n")
    dibujar(lab, [], a, b)
    traces_dir = Path(traces_dir or RAIZ / "traces")
    traces_dir.mkdir(parents=True, exist_ok=True)

    cfg = CONFIGS["ft_navegante"]
    print("\n========== SISTEMA CON EL NAVEGANTE AJUSTADO (+ Navegante base en sombra, misma entrada) ==========")
    p_ft = traces_dir / f"demo_{semilla}_ft.jsonl"
    p_ft.unlink(missing_ok=True)
    tr = Tracer(path=p_ft, verbose=True, guardar_prompts=True, ancho=170)
    obs, cuenta = observador_sombra(llm, lab, b, cfg.k, cfg.temperatura)
    r = resolver(llm, lab, a, b, cfg, id_lab=semilla, tracer=tr, observador=obs)
    tr.volcar()
    print(f"\nVEREDICTO (ajustado): {r['estado']} | pasos: {r['pasos']} (óptimo {len(bfs(lab, a, b)) - 1}) | "
          f"rondas sin candidato: {r['contadores']['rondas_vacias']}")
    print(f"Propuestas válidas sobre las mismas entradas: ajustado {cuenta['ft_validas']}/{cuenta['total']} | "
          f"base {cuenta['base_validas']}/{cuenta['total']}")
    dibujar(lab, r["ruta"], a, b)

    rb = None
    if sistema_base:
        print("\n========== SISTEMA DEL D3 (Navegante base), MISMO LABERINTO ==========")
        p_b = traces_dir / f"demo_{semilla}_base.jsonl"
        p_b.unlink(missing_ok=True)
        trb = Tracer(path=p_b, verbose=True, guardar_prompts=True, ancho=170)
        rb = resolver(llm, lab, a, b, CONFIGS["completo"], id_lab=semilla, tracer=trb)
        trb.volcar()
        print(f"\nVEREDICTO (base): {rb['estado']} | pasos: {rb['pasos']} | "
              f"rondas sin candidato: {rb['contadores']['rondas_vacias']}")
        dibujar(lab, rb["ruta"], a, b)
    print(f"\nTrazas: {p_ft}" + (f" y {traces_dir / f'demo_{semilla}_base.jsonl'}" if sistema_base else ""))
    return r, rb, cuenta


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--semilla", type=int, default=None)
    ap.add_argument("--llm", choices=["qwen", "simulado"], default="qwen")
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--adapter-revision", default=None)
    ap.add_argument("--sistema-base", action="store_true", help="correr además el sistema del D3 completo")
    a = ap.parse_args(argv)
    if a.llm == "qwen":
        from .llm import QwenLLM
        assert a.adapter, "Falta --adapter"
        llm = QwenLLM(adapter=a.adapter, adapter_revision=a.adapter_revision)
    else:
        from .llm_simulado import LLMSimulado
        llm = LLMSimulado()
    demo(llm, a.semilla, a.sistema_base)


if __name__ == "__main__":
    main()
