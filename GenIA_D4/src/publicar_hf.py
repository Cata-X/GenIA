"""Publica el adapter LoRA del Navegante en Hugging Face (acceso abierto) y fija el commit.

Sube entrenamiento/adapter/ + una tarjeta del modelo (README.md) con el modelo base, los datos, los
hiperparametros, las curvas de loss y la forma de cargarlo. Guarda en entrenamiento/hf.json el repo y el
COMMIT exacto que quedo publicado: ese commit es el que se pasa como --adapter-revision al evaluar, asi
los resultados reportados salen de los mismos pesos que estan en el link.

Requiere un token con permiso de escritura (en Colab: `from huggingface_hub import notebook_login;
notebook_login()`, o la variable HF_TOKEN).

    python -m src.publicar_hf --repo USUARIO/qwen2.5-1.5b-navegante-lora
"""
import argparse
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REPO_GITHUB = "https://github.com/Cata-X/GenIA"


def tarjeta(repo_id, info, stats):
    h = info["hiperparametros"]
    tr = stats["splits"]["train"] if stats else {}
    return f"""---
base_model: {info['modelo_base']}
library_name: peft
license: apache-2.0
language: [es]
tags: [lora, peft, maze, navigation, generative-ai-udec]
---

# Navegante ajustado (LoRA) — Grupo 2, Generative AI 580694 (UdeC)

Adapter LoRA para **{info['modelo_base']}** (revisión `{info['revision_base']}`), entrenado para el rol
del **Navegante** del sistema multiagente que recorre laberintos 9×9 (Entregable 4). El Crítico y el
Árbitro del sistema siguen usando el modelo base.

- **Tarea:** dado el prompt `navegante_v1.txt` (mapa, posición, meta, vecinos con coordenada y valor),
  responder en una línea `Meta hacia: D | Elijo: MOV | (f, c) | valor: 0 | adyacente: sí`, con la jugada
  óptima según BFS y la coordenada copiada de su línea.
- **Datos:** {tr.get('n', '?')} pares de entrenamiento de {tr.get('laberintos', '?')} laberintos generados
  (semillas 100000+), etiquetas producidas por programa (BFS), sin otro modelo. Separación verificada
  contra los 20 laberintos de evaluación. Script para regenerarlos: `src/datos_ft.py` en {REPO_GITHUB}.
- **Entrenamiento:** SFT con LoRA r={h['r']}, alpha={h['alpha']}, dropout={h['dropout']}, módulos
  {', '.join(h['target_modules'])}; lr={h['lr']} ({h['scheduler']}, warmup {h['warmup']}),
  {h['epocas']} época(s), batch efectivo {info['batch_efectivo']}, {info['pasos_optimizacion']} pasos;
  loss solo sobre la respuesta. Loss de validación {info['loss_val_inicial']:.4f} → {info['loss_val_final']:.4f}.
  Hardware: {info['hardware']['gpu']}, {info['tiempo_entrenamiento_s'] / 60:.1f} min.

![curvas de loss](curvas_loss.png)

## Uso

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
base = AutoModelForCausalLM.from_pretrained("{info['modelo_base']}", revision="{info['revision_base']}",
                                            torch_dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, "{repo_id}")
tok = AutoTokenizer.from_pretrained("{info['modelo_base']}", revision="{info['revision_base']}")
```

En el repositorio del proyecto: `QwenLLM(adapter="{repo_id}", adapter_revision=<commit>)`.
"""


def publicar(repo_id, entrenamiento=None, datos=None, privado=False, token=None):
    from huggingface_hub import HfApi
    entrenamiento = Path(entrenamiento or RAIZ / "entrenamiento")
    datos = Path(datos or RAIZ / "data" / "ft")
    adapter = entrenamiento / "adapter"
    assert (adapter / "adapter_model.safetensors").exists(), f"No hay adapter en {adapter}: corre src.entrenar"
    info = json.loads((entrenamiento / "entrenamiento_info.json").read_text(encoding="utf-8"))
    stats_p = datos / "estadisticas.json"
    stats = json.loads(stats_p.read_text(encoding="utf-8")) if stats_p.exists() else None
    (adapter / "README.md").write_text(tarjeta(repo_id, info, stats), encoding="utf-8")
    for extra in ["curvas_loss.png", "curvas_loss.csv", "entrenamiento_info.json"]:
        if (entrenamiento / extra).exists():
            (adapter / extra).write_bytes((entrenamiento / extra).read_bytes())
    if stats:
        (adapter / "estadisticas_datos.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    api = HfApi(token=token)
    api.create_repo(repo_id, repo_type="model", private=privado, exist_ok=True)
    commit = api.upload_folder(repo_id=repo_id, folder_path=str(adapter), repo_type="model",
                               commit_message="Adapter LoRA del Navegante (Entregable 4, Grupo 2)")
    revision = getattr(commit, "oid", None) or api.model_info(repo_id).sha
    hf = {"repo_id": repo_id, "url": f"https://huggingface.co/{repo_id}", "revision": revision,
          "url_commit": f"https://huggingface.co/{repo_id}/tree/{revision}", "privado": privado}
    (entrenamiento / "hf.json").write_text(json.dumps(hf, indent=2), encoding="utf-8")
    print(json.dumps(hf, indent=2))
    return hf


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, help="USUARIO/nombre-del-repo en Hugging Face")
    ap.add_argument("--entrenamiento", default=None)
    ap.add_argument("--privado", action="store_true", help="NO usar para la entrega: el link debe ser abierto")
    a = ap.parse_args(argv)
    publicar(a.repo, a.entrenamiento, privado=a.privado)


if __name__ == "__main__":
    main()
