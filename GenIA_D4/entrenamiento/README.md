---
base_model: Qwen/Qwen2.5-1.5B-Instruct
library_name: peft
license: apache-2.0
language: [es]
tags: [lora, peft, maze, navigation, generative-ai-udec]
---

# Navegante ajustado (LoRA) — Grupo 2, Generative AI 580694 (UdeC)

Adapter LoRA para **Qwen/Qwen2.5-1.5B-Instruct** (revisión `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`), entrenado para el rol
del **Navegante** del sistema multiagente que recorre laberintos 9×9 (Entregable 4). El Crítico y el
Árbitro del sistema siguen usando el modelo base.

- **Tarea:** dado el prompt `navegante_v1.txt` (mapa, posición, meta, vecinos con coordenada y valor),
  responder en una línea `Meta hacia: D | Elijo: MOV | (f, c) | valor: 0 | adyacente: sí`, con la jugada
  óptima según BFS y la coordenada copiada de su línea.
- **Datos:** 4000 pares de entrenamiento de 286 laberintos generados
  (semillas 100000+), etiquetas producidas por programa (BFS), sin otro modelo. Separación verificada
  contra los 20 laberintos de evaluación. Script para regenerarlos: `src/datos_ft.py` en https://github.com/Cata-X/GenIA.
- **Entrenamiento:** SFT con LoRA r=16, alpha=32, dropout=0.05, módulos
  q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj; lr=0.0002 (cosine, warmup 0.05),
  1 época(s), batch efectivo 16, 250 pasos;
  loss solo sobre la respuesta. Loss de validación 0.1188 → 0.0116.
  Hardware: Tesla T4, 117.1 min.

![curvas de loss](curvas_loss.png)

## Uso

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", revision="989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
                                            torch_dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, "elizabethecheverria/qwen2.5-1.5b-navegante-lora")
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", revision="989aa7980e4cf806f80c7fef2b1adb7bc71aa306")
```

En el repositorio del proyecto: `QwenLLM(adapter="elizabethecheverria/qwen2.5-1.5b-navegante-lora", adapter_revision=<commit>)`.
