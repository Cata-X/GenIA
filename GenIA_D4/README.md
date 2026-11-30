# Entregable 4 — Fine-tuning del Navegante (Grupo 2, Generative AI 580694)

Mismo problema desde el D1: **Qwen2.5-1.5B-Instruct** debe recorrer un laberinto 9×9 (0 = libre, 1 = muro)
sin pisar muros ni saltar celdas, hasta la meta, con el mismo verificador (`evaluar_ruta`) y los mismos 20
laberintos. El D4 toma el sistema multiagente del D3 (Navegante → Crítico-Corrector → Árbitro) y **ajusta
con LoRA los pesos del Navegante**; el Crítico y el Árbitro siguen con el modelo base.

| | |
|---|---|
| Modelo base | `Qwen/Qwen2.5-1.5B-Instruct` @ `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` (el mismo desde el D2) |
| Adapter publicado | [`elizabethecheverria/qwen2.5-1.5b-navegante-lora`](https://huggingface.co/elizabethecheverria/qwen2.5-1.5b-navegante-lora) — commit [`5be90db8`](https://huggingface.co/elizabethecheverria/qwen2.5-1.5b-navegante-lora/tree/5be90db80d1e4b17eb024baa1c7ef3632ad9c08b) (`entrenamiento/hf.json`) |
| Video | [Ver video](https://drive.google.com/file/d/17pYlZLzKokHicvLj3bjcHCi0xbHl3cB-/view?usp=sharing) |
| Informe | [`Informe/Entregable_4.pdf`](Informe/Entregable_4.pdf) |
| Cuaderno | `notebooks/Entregable4_GenAI.ipynb` (Colab, GPU T4) |

## 1. Por qué el Navegante, y por qué fine-tuning

Evidencia de las trazas del D3 (`../GenIA_D3/traces/completo.jsonl`, 1 374 propuestas del Navegante en los 20
laberintos; se reproduce con `python -m src.calidad_navegante`):

| Propuesta del Navegante (D3, sistema completo) | n | % |
|---|---|---|
| Válida y óptima (acerca a la meta) | 274 | 19,9 |
| Válida, no acerca | 161 | 11,7 |
| Muro o borde (nombre y coordenada coherentes) | 308 | 22,4 |
| Nombre ≠ coordenada | 629 | 45,8 |
| Ilegible | 2 | 0,1 |

- **Los errores nacen en el Navegante:** solo el 32 % de sus propuestas es válida; 18/20 corridas del D3
  terminan por 4 rondas sin candidatos. En 442 de los 629 desajustes la coordenada ni siquiera es vecina (la
  inventa en vez de copiarla), y en 264 de los 308 muros elige el que está en la dirección de la meta.
- **El Crítico y el Árbitro no son el cuello de botella:** el Crítico coincide con `validar()` en el 79 %
  (1 088/1 372) y sus 34 errores graves los frena `mover()`; quitarlo deja el mismo 2/20. El Árbitro decidió
  solo 61 veces porque casi nunca hay ≥ 2 candidatos válidos.
- **El prompting llegó a su techo:** few-shot, `observar()` (que ya le entrega la coordenada escrita),
  self-consistency (k = 3) y el reintento con el hecho corregido dejan el desajuste nombre/coordenada en
  41–46 % en todas las variantes (73 % sin `observar()`). El error está en cómo el modelo genera, no en la
  información que recibe: eso es lo que cambian los pesos.

## 2. Datos de entrenamiento (`src/datos_ft.py` → `data/ft/`)

- **Pares entrada → salida para el rol del Navegante.** Entrada = el prompt **exacto** del Navegante en el
  sistema (`prompts/navegante_v1.txt` rellenado por `Entorno.observar()` y `render_navegante`, las mismas
  funciones del D3; una prueba lo comprueba). Salida = una línea en el formato del prompt con la **jugada
  óptima según BFS** y la coordenada copiada de su línea de «Movimientos posibles».
- **Fuente:** laberintos generados con el mismo generador de los 20 de evaluación (`generar_laberinto`), con
  semillas **100000+ (train), 200000+ (val), 300000+ (prueba)**; inicio y meta al azar (distancia ≥ 6).
- **Etiquetas por programa (BFS), sin ningún modelo.** Desempate: celda no visitada, luego Arriba, Abajo,
  Izquierda, Derecha. **Verificación automática del 100 %:** cada salida se lee con `parse_navegante`,
  `validar()` la aprueba y es jugada óptima. **Revisión manual:** 50 ejemplos al azar (semilla 7) en
  `data/ft/muestra_revision.md`, a marcar en `muestra_revision.csv`.
- **Estados (no solo rutas perfectas):** `ruta_optima` (sigue la etiqueta), `desvio` (con prob. 0,3 o 0,6
  toma un vecino al azar: aparecen celdas «(ya visitada)», historiales con vueltas y callejones; la etiqueta
  es la jugada óptima desde donde quedó, como DAgger con experto BFS) y `reintento` (15 % de los estados no
  óptimos llevan el bloque `<correccion>` que agrega el orquestador, con el motivo típico: el muro en
  dirección de la meta).
- **Tamaño por defecto:** 4 000 train (286 laberintos) · 400 val · 400 prueba. En train: 62 % de los
  estados tienen un muro o borde en la dirección de la meta, en 22 % la jugada correcta **no** va hacia la
  meta y en 16 % es retroceder a una celda visitada (`data/ft/estadisticas.json`).
- **Separación demostrada:** `verificar_separacion` compara el hash de cada grilla con los 20 de evaluación
  (id 0 = D1, semillas 2027–2045) y entre splits: 0 coincidencias (falla si hay alguna). Las semillas
  también quedan fuera del rango de la demo (10000–99999). Regenerar da los mismos archivos (sha256 en
  `estadisticas.json`).

## 3. Entrenamiento (`src/entrenar.py` → `entrenamiento/`)

SFT con **LoRA** (PEFT) sobre el modelo base congelado: r = 16, α = 32, dropout 0,05, módulos
`q,k,v,o,gate,up,down`; lr 2e-4 coseno con 5 % de warmup; 1 época; batch 2 × acumulación 8 (efectivo 16,
250 pasos); fp16 (base) + adapter en fp32; gradient checkpointing; **pérdida solo sobre la respuesta** (el
prompt va con −100). La entrada se formatea con la misma función que usa `QwenLLM` al inferir.
Salidas: `curvas_loss.csv/.png/.pdf` (loss de entrenamiento cada 5 pasos y de validación cada 25, más la
inicial), `entrenamiento_info.json` (hiperparámetros, sha256 de los datos, tiempo, GPU, VRAM pico,
versiones) y `adapter/`. Tiempo esperado en T4: 40–60 min.

`src/publicar_hf.py` sube el adapter con su tarjeta y guarda el **commit** en `entrenamiento/hf.json`; las
evaluaciones cargan el adapter **desde Hugging Face con ese commit** (`QwenLLM(adapter=repo,
adapter_revision=commit)`), así los resultados salen de los pesos del link.

## 4. Sistema y evaluación

- `ft_navegante` = `completo` del D3 con un único cambio: el Navegante usa el adapter (`Config.navegante_ft`).
  Mismos prompts v1, k = 3, T = 0,7, semillas por (laberinto, paso, ronda), reintentos y corte. El modelo base
  se carga una vez; el Crítico y el Árbitro llaman con el adapter desactivado (`disable_adapter()`), es decir,
  con los pesos base exactos. Una prueba verifica que solo las llamadas del Navegante usan el adapter.
- **Tabla principal (20 laberintos, mismo verificador):** aleatorio (control), baseline, agente D2, sistema
  D3 y sistema D4. Las cuatro primeras filas se importan de `../GenIA_D3/results/resultados_d3.csv`
  (`--importar-d3`): mismo código, laberintos y semillas. Comparación pareada con McNemar contra `completo`.
- **Calidad del Navegante** dentro del sistema (`src/calidad_navegante.py`): mismas categorías de la sección 1,
  D3 vs D4.
- **Evaluación por paso** (`src/evaluar_pasos.py`): Navegante base vs ajustado sobre los mismos 400 estados del
  split `prueba`, salida greedy, McNemar pareado. Aísla el rol y da más N que los 20 laberintos.
- **Caso de fallo:** `traces/caso_fallo_ft_navegante.jsonl` (`python -m src.analisis --caso-fallo`).
- Extra opcional: `ft_sin_critico`.

## 5. Cómo reproducir

Colab (T4): abrir `notebooks/Entregable4_GenAI.ipynb` y ejecutar en orden. Por consola, desde `GenIA_D4/`:

```bash
pip install -r requirements.txt
python -m pytest -q tests                                   # sin GPU: 56 pruebas
python -m src.datos_ft                                      # data/ft/ (determinista)
python -m src.entrenar                                      # entrenamiento/ (GPU)
python -m src.publicar_hf --repo elizabethecheverria/qwen2.5-1.5b-navegante-lora
REPO=elizabethecheverria/qwen2.5-1.5b-navegante-lora; REV=$(python -c "import json;print(json.load(open('entrenamiento/hf.json'))['revision'])")
python -m src.evaluar_pasos --adapter $REPO --adapter-revision $REV --n 400
python -m src.evaluate --importar-d3 ../GenIA_D3/results/resultados_d3.csv --adapter $REPO --adapter-revision $REV
python -m src.analisis --caso-fallo
python -m src.calidad_navegante
python -m src.demo --adapter $REPO --adapter-revision $REV --semilla 12345      # lo que muestra el video
```

Sin GPU, `--llm simulado` ejecuta el cableado con un modelo falso (solo para probar el código; no se reporta).

## 6. Estructura

```
prompts/                 un archivo por agente, versionado (sin cambios desde el D3: v1)
src/datos_ft.py          dataset del Navegante, verificación de etiquetas, separación, muestra manual
src/entrenar.py          SFT con LoRA, curvas de loss, tiempo y hardware
src/publicar_hf.py       sube el adapter + tarjeta a Hugging Face y fija el commit
src/llm.py               QwenLLM con adapter opcional; vista(adapter) por agente
src/orchestrator.py      sistema del D3 + Config.navegante_ft (ft_navegante, ft_sin_critico)
src/evaluate.py          20 laberintos, importar_d3, resultados_d4.csv (reanudable)
src/evaluar_pasos.py     base vs ajustado por paso (prueba)
src/calidad_navegante.py clasificación de las propuestas del Navegante desde las trazas
src/analisis.py          tablas, IC de Wilson, McNemar, caso de fallo
src/demo.py              video: Navegante ajustado + Navegante base en sombra con la misma entrada
data/laberintos_9x9.json los 20 de evaluación (idénticos al D2/D3)
data/ft/                 train/val/prueba.jsonl, estadisticas.json, muestra_revision.md/.csv
entrenamiento/           curvas, entrenamiento_info.json, hf.json (el adapter vive en Hugging Face)
results/ traces/         resultados_d4.csv, resumen.csv, calidad_navegante.csv, pasos_*.csv, *.jsonl
```

## 7. Decisiones que conviene declarar en el PDF

- El agente ajustado recibe **el mismo prompt** que el base (`navegante_v1.txt`): la diferencia medida es de pesos.
- La etiqueta es la jugada óptima con el mapa completo (un experto BFS); el modelo solo ve el prompt, así
  que puede aprender la parte local (copiar la coordenada, no elegir muros) mejor que la planificación global.
- Las filas del D3 se importan, no se vuelven a correr; `ft_navegante` usa las mismas semillas que `completo`,
  así la comparación es pareada.
- La evaluación por paso usa greedy (T = 0) para comparar los dos modelos de forma determinista; el sistema
  usa T = 0,7 y k = 3 como en el D3.
- En las trazas del D4 el agente aparece como «Navegante (ajustado)».

## 8. Checklist

- [x] Dataset generado y `muestra_revision.csv` revisada a mano (resultado: 50/50 correctos; 10 eligen una celda ya visitada y en todos el retroceso es correcto). Verificación adicional: las 4 000 etiquetas de `train.jsonl` se comprobaron con un BFS independiente, 0 errores
- [x] Entrenamiento en T4: `curvas_loss.png`, `entrenamiento_info.json`
- [x] Adapter público en Hugging Face y `hf.json` con el commit
- [x] `evaluar_pasos` (400 estados) y `ft_navegante` en los 20 laberintos con el adapter **cargado desde HF**
- [x] `resumen.csv`, `calidad_navegante.csv`, caso de fallo en `traces/`
- [x] Video ≤ 3 min con `src.demo` (base y ajustado sobre la misma entrada)
- [x] PDF de 1 página: grafo con el Navegante marcado, datos, configuración + curvas, tabla control + 4 sistemas
- [x] Push al repo; links de GitHub, Hugging Face y video abiertos sin iniciar sesión
