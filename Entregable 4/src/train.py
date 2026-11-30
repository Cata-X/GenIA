"""Fine-tuning LoRA del NAVEGANTE sobre Qwen2.5-1.5B-Instruct (Entregable 4).

Parte del MISMO modelo base que usa todo el sistema (src/llm.py: MODEL_NAME + MODEL_REVISION fijada).
Solo se entrena un adapter LoRA; el Critico y el Arbitro siguen usando el modelo base.

Que hace
    1. Lee data/ft/train.jsonl y data/ft/val.jsonl (generados por src/build_dataset.py).
    2. Tokeniza con la plantilla de chat de Qwen EXACTAMENTE como en inferencia (llm.QwenLLM._texto):
       un mensaje de usuario con el prompt + la respuesta del asistente. La perdida se calcula solo sobre
       la respuesta (los tokens del prompt van con label -100), incluido <|im_end|> para que aprenda a parar.
    3. Entrena LoRA (fp16, T4) con evaluacion periodica de la perdida de validacion.
    4. Guarda: adapter, curvas de perdida (PNG y PDF), historial (CSV/JSON) y entrenamiento.json
       (hiperparametros, tamanos de datos, tiempo, GPU).
    5. Mide la precision POR PASO en validacion del modelo base vs. el fine-tuneado (mismo prompt,
       greedy, max_new_tokens=60, como el Navegante del sistema): formato, celda legal, coordenada
       correcta y movimiento optimo. -> metricas_paso.json
    6. Opcional: publica el adapter en Hugging Face (--push-to-hub usuario/nombre).

Uso (Colab con GPU T4, desde la carpeta "Entregable 4"):
    pip install -r requirements.txt
    python -m src.build_dataset
    python -m src.train --max-train 64 --max-val 32 --epochs 1 --eval-n 16      # prueba de humo (~3 min)
    python -m src.train                                                        # corrida completa
    python -m src.train --push-to-hub USUARIO/qwen2.5-1.5b-navegante-laberintos-lora
"""
import argparse
import csv
import json
import math
import random
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


# ============================================================================ datos
def leer_jsonl(path, maximo=0, seed=0):
    ejs = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    if maximo and len(ejs) > maximo:
        ejs = random.Random(seed).sample(ejs, maximo)
    return ejs


def texto_prompt(tok, prompt):
    """Mismo texto que construye llm.QwenLLM._texto en inferencia."""
    return tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True)


def tokenizar(tok, ejs, max_len):
    out, largos, descartados = [], [], 0
    for e in ejs:
        pre = texto_prompt(tok, e["prompt"])
        completo = tok.apply_chat_template(
            [{"role": "user", "content": e["prompt"]}, {"role": "assistant", "content": e["completion"]}],
            tokenize=False)
        assert completo.startswith(pre), "la plantilla de chat no produce el prompt como prefijo"
        ids_p = tok(pre, add_special_tokens=False)["input_ids"]
        ids_r = tok(completo[len(pre):], add_special_tokens=False)["input_ids"]   # respuesta + <|im_end|>\n
        ids = ids_p + ids_r
        if len(ids) > max_len:
            descartados += 1
            continue
        largos.append(len(ids))
        out.append({"input_ids": ids, "labels": [-100] * len(ids_p) + ids_r})
    return out, largos, descartados


class Collator:
    def __init__(self, pad_id):
        self.pad_id = pad_id

    def __call__(self, feats):
        import torch
        n = max(len(f["input_ids"]) for f in feats)
        ids, att, lab = [], [], []
        for f in feats:
            k = n - len(f["input_ids"])          # padding a la derecha en entrenamiento
            ids.append(f["input_ids"] + [self.pad_id] * k)
            att.append([1] * len(f["input_ids"]) + [0] * k)
            lab.append(f["labels"] + [-100] * k)
        return {"input_ids": torch.tensor(ids), "attention_mask": torch.tensor(att), "labels": torch.tensor(lab)}


# ============================================================================ evaluacion por paso
def evaluar_pasos(model, tok, ejs, lote=8, max_new_tokens=60):
    """Precision por paso del Navegante (una sola propuesta greedy, como k=1 en el sistema)."""
    import torch
    from .agents import parse_navegante
    from .tools import Entorno

    tok.padding_side = "left"
    res = {"n": 0, "formato": 0, "legal": 0, "coord_correcta": 0, "optimo": 0}
    salidas = []
    model.eval()
    for i in range(0, len(ejs), lote):
        bloque = ejs[i:i + lote]
        textos = [texto_prompt(tok, e["prompt"]) for e in bloque]
        enc = tok(textos, return_tensors="pt", padding=True).to(model.device)
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
            gen = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                 pad_token_id=tok.eos_token_id)
        largo = enc["input_ids"].shape[1]
        for e, g in zip(bloque, gen):
            txt = tok.decode(g[largo:], skip_special_tokens=True)
            p = parse_navegante(txt)
            env = Entorno(e["laberinto"], tuple(e["pos"]), tuple(e["meta"]))
            celda = env.celda_de(p.nombre) if p.nombre else None
            legal = celda is not None and env.valor(celda) == 0
            res["n"] += 1
            res["formato"] += int(p.nombre is not None and p.coord is not None)
            res["legal"] += int(legal)
            res["coord_correcta"] += int(legal and p.coord == celda)
            res["optimo"] += int(legal and p.nombre in e["optimos"])
            salidas.append({"id": e["id"], "salida": txt.strip(), "esperado": e["completion"],
                            "optimos": e["optimos"], "legal": legal})
    tok.padding_side = "right"
    n = res["n"] or 1
    tasas = {k: round(v / n, 4) for k, v in res.items() if k != "n"}
    return {"n": res["n"], **tasas}, salidas


# ============================================================================ graficos
def graficar(historial, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tr = [(h["step"], h["loss"]) for h in historial if "loss" in h]
    ev = [(h["step"], h["eval_loss"]) for h in historial if "eval_loss" in h]
    fig, ax = plt.subplots(figsize=(4.2, 2.6))
    if tr:
        ax.plot(*zip(*tr), label="entrenamiento", lw=1.4)
    if ev:
        ax.plot(*zip(*ev), "o-", label="validación", lw=1.4, ms=3)
    ax.set_xlabel("paso de optimización")
    ax.set_ylabel("pérdida (entropía cruzada)")
    ax.set_yscale("log")
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out_dir / f"curvas_loss.{ext}", dpi=200)
    plt.close(fig)


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train", type=Path, default=RAIZ / "data" / "ft" / "train.jsonl")
    ap.add_argument("--val", type=Path, default=RAIZ / "data" / "ft" / "val.jsonl")
    ap.add_argument("--out", type=Path, default=RAIZ / "outputs" / "navegante-lora")
    ap.add_argument("--max-train", type=int, default=0, help="usar solo N ejemplos (0 = todos)")
    ap.add_argument("--max-val", type=int, default=0)
    ap.add_argument("--max-len", type=int, default=2048)
    # LoRA
    ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    # optimizacion
    ap.add_argument("--epochs", type=float, default=1.0)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--warmup", type=float, default=0.05)
    ap.add_argument("--logging-steps", type=int, default=5)
    ap.add_argument("--eval-steps", type=int, default=25)
    ap.add_argument("--seed", type=int, default=2026)
    # evaluacion por paso y publicacion
    ap.add_argument("--eval-n", type=int, default=200, help="ejemplos de val para precision por paso (0 = omitir)")
    ap.add_argument("--push-to-hub", default="", help="repo de Hugging Face, p. ej. usuario/navegante-lora")
    a = ap.parse_args()

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments, set_seed
    from peft import LoraConfig, get_peft_model
    from .llm import MODEL_NAME, MODEL_REVISION

    assert torch.cuda.is_available(), "No hay GPU: en Colab activa la T4 (Entorno de ejecución > Cambiar tipo)"
    set_seed(a.seed)
    a.out.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ modelo y datos
    tok = AutoTokenizer.from_pretrained(MODEL_NAME, revision=MODEL_REVISION)
    tok.padding_side = "right"
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, revision=MODEL_REVISION,
                                                 torch_dtype=torch.float16, device_map={"": 0})
    model.config.use_cache = False

    ej_train = leer_jsonl(a.train, a.max_train, a.seed)
    ej_val = leer_jsonl(a.val, a.max_val, a.seed)
    ds_train, largos, desc_tr = tokenizar(tok, ej_train, a.max_len)
    ds_val, largos_v, desc_v = tokenizar(tok, ej_val, a.max_len)
    print(f"train: {len(ds_train)} ejemplos (descartados por largo: {desc_tr}) | "
          f"val: {len(ds_val)} (descartados: {desc_v}) | tokens por ejemplo: "
          f"min {min(largos)}, prom {sum(largos) / len(largos):.0f}, max {max(largos)}")

    # ------------------------------------------------------------------ precision por paso ANTES (base)
    ej_eval = ej_val[: a.eval_n] if a.eval_n else []
    metr_base = None
    if ej_eval:
        print(f"\nPrecisión por paso del modelo BASE en {len(ej_eval)} ejemplos de validación...")
        model.config.use_cache = True
        metr_base, sal_base = evaluar_pasos(model, tok, ej_eval)
        model.config.use_cache = False
        print("  base:", metr_base)

    # ------------------------------------------------------------------ LoRA
    lora_cfg = LoraConfig(r=a.r, lora_alpha=a.alpha, lora_dropout=a.dropout, bias="none", task_type="CAUSAL_LM",
                          target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, lora_cfg)
    for p in model.parameters():                 # pesos LoRA en fp32 (requisito de fp16 mixto en la T4)
        if p.requires_grad:
            p.data = p.data.float()
    entrenables = sum(p.numel() for p in model.parameters() if p.requires_grad)
    totales = sum(p.numel() for p in model.parameters())
    print(f"parámetros entrenables: {entrenables:,} de {totales:,} ({100 * entrenables / totales:.2f}%)")

    pasos_por_epoca = math.ceil(len(ds_train) / (a.batch * a.grad_accum))
    args = TrainingArguments(
        output_dir=str(a.out / "checkpoints"),
        num_train_epochs=a.epochs,
        per_device_train_batch_size=a.batch,
        per_device_eval_batch_size=a.batch,
        gradient_accumulation_steps=a.grad_accum,
        learning_rate=a.lr,
        lr_scheduler_type="cosine",
        warmup_ratio=a.warmup,
        weight_decay=0.0,
        fp16=True,
        logging_steps=a.logging_steps,
        eval_strategy="steps",
        eval_steps=a.eval_steps,
        save_strategy="no",
        report_to="none",
        remove_unused_columns=False,
        label_names=["labels"],
        seed=a.seed,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
    )
    trainer = Trainer(model=model, args=args, train_dataset=ds_train, eval_dataset=ds_val,
                      data_collator=Collator(tok.pad_token_id))

    # ------------------------------------------------------------------ entrenamiento
    t0 = time.time()
    trainer.train()
    minutos = (time.time() - t0) / 60
    eval_final = trainer.evaluate()
    trainer.state.log_history.append({**eval_final, "step": trainer.state.global_step})
    print(f"\nentrenamiento: {minutos:.1f} min | eval_loss final: {eval_final['eval_loss']:.4f}")

    # ------------------------------------------------------------------ guardar
    dir_adapter = a.out / "adapter"
    model.save_pretrained(dir_adapter)
    tok.save_pretrained(dir_adapter)
    hist = trainer.state.log_history
    (a.out / "log_history.json").write_text(json.dumps(hist, indent=2), encoding="utf-8")
    with open(a.out / "loss.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["step", "epoch", "train_loss", "eval_loss", "learning_rate"])
        for h in hist:
            if "loss" in h or "eval_loss" in h:
                w.writerow([h.get("step"), h.get("epoch"), h.get("loss", ""), h.get("eval_loss", ""),
                            h.get("learning_rate", "")])
    graficar(hist, a.out)

    # ------------------------------------------------------------------ precision por paso DESPUES
    metr_ft = None
    if ej_eval:
        print(f"\nPrecisión por paso del modelo FINE-TUNEADO en {len(ej_eval)} ejemplos de validación...")
        model.config.use_cache = True
        metr_ft, sal_ft = evaluar_pasos(model, tok, ej_eval)
        print("  fine-tuneado:", metr_ft)
        (a.out / "metricas_paso.json").write_text(json.dumps(
            {"conjunto": f"primeros {len(ej_eval)} ejemplos de data/ft/val.jsonl (laberintos de validación, "
                         f"disjuntos de entrenamiento y evaluación)",
             "base": metr_base, "fine_tuneado": metr_ft,
             "salidas": [{"base": b["salida"], "ft": f["salida"], **{k: f[k] for k in ("id", "esperado", "optimos")}}
                         for b, f in zip(sal_base, sal_ft)]},
            ensure_ascii=False, indent=2), encoding="utf-8")

    info = {
        "modelo_base": MODEL_NAME, "revision": MODEL_REVISION, "agente": "Navegante",
        "metodo": "LoRA (PEFT), pérdida solo sobre la respuesta",
        "lora": {"r": a.r, "alpha": a.alpha, "dropout": a.dropout, "target_modules": sorted(lora_cfg.target_modules)},
        "optimizacion": {"epocas": a.epochs, "lr": a.lr, "scheduler": "cosine", "warmup_ratio": a.warmup,
                         "batch_por_dispositivo": a.batch, "grad_accum": a.grad_accum,
                         "batch_efectivo": a.batch * a.grad_accum, "pasos_por_epoca": pasos_por_epoca,
                         "pasos_totales": trainer.state.global_step, "precision": "fp16 mixto",
                         "gradient_checkpointing": True, "max_len": a.max_len, "seed": a.seed},
        "datos": {"train": len(ds_train), "val": len(ds_val), "descartados_por_largo": desc_tr + desc_v,
                  "tokens_prom": round(sum(largos) / len(largos)), "tokens_max": max(largos)},
        "parametros_entrenables": entrenables,
        "tiempo_entrenamiento_min": round(minutos, 1),
        "hardware": torch.cuda.get_device_name(0),
        "eval_loss_final": eval_final["eval_loss"],
        "precision_por_paso": {"base": metr_base, "fine_tuneado": metr_ft},
    }
    (a.out / "entrenamiento.json").write_text(json.dumps(info, ensure_ascii=False, indent=2, default=str),
                                              encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2, default=str))

    # ------------------------------------------------------------------ Hugging Face
    if a.push_to_hub:
        from huggingface_hub import HfApi
        model.push_to_hub(a.push_to_hub, private=False)
        tok.push_to_hub(a.push_to_hub, private=False)
        api = HfApi()
        for nombre in ("entrenamiento.json", "loss.csv", "curvas_loss.png", "metricas_paso.json"):
            if (a.out / nombre).exists():
                api.upload_file(path_or_fileobj=str(a.out / nombre), path_in_repo=nombre, repo_id=a.push_to_hub)
        api.upload_file(path_or_fileobj=tarjeta_modelo(info).encode("utf-8"), path_in_repo="README.md",
                        repo_id=a.push_to_hub)
        print(f"\nPublicado en https://huggingface.co/{a.push_to_hub}")


def tarjeta_modelo(info):
    o, l, d = info["optimizacion"], info["lora"], info["datos"]
    return f"""---
base_model: {info['modelo_base']}
library_name: peft
license: apache-2.0
language: [es]
tags: [lora, maze, multi-agent]
---

# Navegante LoRA — laberintos 9x9 (Generative AI 580694, Grupo 2, Entregable 4)

Adapter LoRA para el agente **Navegante** del sistema multiagente (Navegante, Crítico, Árbitro) que
recorre laberintos 9x9 paso a paso. Los otros agentes usan el modelo base sin cambios.

- **Modelo base:** `{info['modelo_base']}` (revisión `{info['revision']}`)
- **Datos:** {d['train']} ejemplos de entrenamiento y {d['val']} de validación, generados con
  `src/build_dataset.py` sobre laberintos nuevos (semillas disjuntas del set de evaluación). La salida
  correcta de cada ejemplo es el siguiente paso de una ruta óptima calculada con BFS (sin modelo más grande).
- **Método:** LoRA r={l['r']}, alpha={l['alpha']}, dropout={l['dropout']}, módulos {', '.join(l['target_modules'])};
  pérdida solo sobre la respuesta.
- **Optimización:** {o['epocas']} época(s), lr {o['lr']} ({o['scheduler']}, warmup {o['warmup_ratio']}),
  batch efectivo {o['batch_efectivo']}, {o['precision']}, {o['pasos_totales']} pasos.
- **Hardware / tiempo:** {info['hardware']}, {info['tiempo_entrenamiento_min']} min.
- **Pérdida de validación final:** {info['eval_loss_final']:.4f}
- **Precisión por paso (validación):** base {info['precision_por_paso']['base']} →
  fine-tuneado {info['precision_por_paso']['fine_tuneado']}

## Uso

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
base = AutoModelForCausalLM.from_pretrained("{info['modelo_base']}", revision="{info['revision']}",
                                            torch_dtype="float16", device_map="auto")
model = PeftModel.from_pretrained(base, "<este repo>")
tok = AutoTokenizer.from_pretrained("{info['modelo_base']}", revision="{info['revision']}")
```

El prompt de entrada es `prompts/navegante_v1.txt` del repositorio del curso, renderizado por el sistema.
"""


if __name__ == "__main__":
    main()
