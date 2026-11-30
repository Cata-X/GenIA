"""Fine-tuning del Navegante con LoRA (Entregable 4).

Metodo: SFT (aprendizaje supervisado) con un adapter LoRA sobre Qwen/Qwen2.5-1.5B-Instruct, la MISMA
revision fijada desde el D2. Los pesos base quedan congelados; solo se entrena el adapter. La perdida se
calcula SOLO sobre los tokens de la respuesta (el prompt se enmascara con -100), asi el modelo aprende a
responder, no a repetir el prompt.

La entrada se formatea con la MISMA funcion que usa el sistema en inferencia (`texto_chat`, el chat
template de Qwen con un unico mensaje de usuario), para que el Navegante ajustado vea exactamente lo
mismo al entrenar y al correr.

Salidas en --salida (por defecto entrenamiento/):
    adapter/                 adapter_model.safetensors + adapter_config.json (lo que se sube a Hugging Face)
    curvas_loss.csv          paso, epoca, loss de entrenamiento y de validacion
    curvas_loss.png          grafico para el PDF
    entrenamiento_info.json  metodo, hiperparametros, datos (sha256), tiempo, hardware, versiones

Uso (Colab T4, desde la raiz del repo):
    python -m src.entrenar                                  # configuracion por defecto (ver HIPER)
    python -m src.entrenar --epocas 2 --lr 1e-4             # cambiar hiperparametros
"""
import argparse
import json
import math
import platform
import random
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

HIPER = dict(
    r=16, alpha=32, dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lr=2e-4, epocas=1, batch=2, acumulacion=8, warmup=0.05, scheduler="cosine", weight_decay=0.0,
    max_len=2048, n_val_eval=200, eval_cada=25, log_cada=5, seed=2026,
)


# ============================================================================ datos
def texto_chat(tok, prompt):
    """Identico a QwenLLM._texto: un solo mensaje de usuario + prompt de generacion del asistente."""
    return tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True)


def tokenizar(tok, ejemplo, max_len):
    """input_ids = prompt + respuesta + <|im_end|>; labels = -100 en el prompt (solo se aprende la respuesta)."""
    ids_p = tok(texto_chat(tok, ejemplo["prompt"]), add_special_tokens=False)["input_ids"]
    fin = tok.convert_tokens_to_ids("<|im_end|>")
    ids_r = tok(ejemplo["respuesta"], add_special_tokens=False)["input_ids"] + [fin]
    ids = ids_p + ids_r
    if len(ids) > max_len:
        return None
    return {"input_ids": ids, "labels": [-100] * len(ids_p) + ids_r}


class Colador:
    """Rellena a la derecha: input_ids con pad, labels con -100, attention_mask 0 en el relleno."""

    def __init__(self, pad_id):
        self.pad_id = pad_id

    def __call__(self, lote):
        import torch
        n = max(len(x["input_ids"]) for x in lote)
        ids = torch.full((len(lote), n), self.pad_id, dtype=torch.long)
        lab = torch.full((len(lote), n), -100, dtype=torch.long)
        att = torch.zeros((len(lote), n), dtype=torch.long)
        for i, x in enumerate(lote):
            k = len(x["input_ids"])
            ids[i, :k] = torch.tensor(x["input_ids"])
            lab[i, :k] = torch.tensor(x["labels"])
            att[i, :k] = 1
        return {"input_ids": ids, "labels": lab, "attention_mask": att}


def cargar_tokenizado(tok, path, max_len, n=None, seed=0):
    from .datos_ft import leer_jsonl
    datos = leer_jsonl(path)
    if n is not None and n < len(datos):
        datos = random.Random(seed).sample(datos, n)
    out = [t for t in (tokenizar(tok, x, max_len) for x in datos) if t is not None]
    return out, len(datos) - len(out)


# ============================================================================ graficos
def guardar_curvas(log_history, salida):
    import csv
    filas = {}
    for h in log_history:
        if "step" not in h:
            continue
        f = filas.setdefault(h["step"], {"paso": h["step"], "epoca": h.get("epoch")})
        if "loss" in h:
            f["loss_train"] = h["loss"]
        if "eval_loss" in h:
            f["loss_val"] = h["eval_loss"]
        if "learning_rate" in h:
            f["lr"] = h["learning_rate"]
    filas = [filas[k] for k in sorted(filas)]
    with open(salida / "curvas_loss.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["paso", "epoca", "loss_train", "loss_val", "lr"])
        w.writeheader()
        w.writerows(filas)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        tr = [(f["paso"], f["loss_train"]) for f in filas if "loss_train" in f]
        va = [(f["paso"], f["loss_val"]) for f in filas if "loss_val" in f]
        fig, ax = plt.subplots(figsize=(4.2, 2.6), dpi=200)
        if tr:
            ax.plot(*zip(*tr), color="#2E7D4F", lw=1.4, label="entrenamiento")
        if va:
            ax.plot(*zip(*va), color="#6A3D9A", lw=1.4, marker="o", ms=3, label="validación")
        ax.set_xlabel("paso de optimización")
        ax.set_ylabel("loss (solo respuesta)")
        ax.set_yscale("log")
        ax.grid(alpha=0.3, lw=0.5)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(salida / "curvas_loss.png")
        fig.savefig(salida / "curvas_loss.pdf")
        plt.close(fig)
    except ImportError:
        pass
    return filas


# ============================================================================ entrenamiento
def entrenar(datos_dir=None, salida=None, modelo=None, revision=None, hiper=None, n_train=None, cpu_prueba=False):
    import torch
    import transformers
    import peft
    from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments, TrainerCallback
    from peft import LoraConfig, get_peft_model
    from .llm import MODEL_NAME, MODEL_REVISION

    h = {**HIPER, **(hiper or {})}
    datos_dir = Path(datos_dir or RAIZ / "data" / "ft")
    salida = Path(salida or RAIZ / "entrenamiento")
    salida.mkdir(parents=True, exist_ok=True)
    modelo = modelo or MODEL_NAME
    revision = revision if revision is not None else (MODEL_REVISION if modelo == MODEL_NAME else None)
    cuda = torch.cuda.is_available()
    if not cuda and not cpu_prueba:
        raise SystemExit("No hay GPU: en Colab activa la T4 (Entorno de ejecución > Cambiar tipo).")
    transformers.set_seed(h["seed"])

    tok = AutoTokenizer.from_pretrained(modelo, revision=revision)
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    train, desc_t = cargar_tokenizado(tok, datos_dir / "train.jsonl", h["max_len"], n_train, h["seed"])
    val, desc_v = cargar_tokenizado(tok, datos_dir / "val.jsonl", h["max_len"], h["n_val_eval"], h["seed"])
    largos = [len(x["input_ids"]) for x in train]
    print(f"train {len(train)} (descartados por largo {desc_t}) | val {len(val)} | "
          f"tokens por ejemplo: prom {sum(largos) / len(largos):.0f}, max {max(largos)}")

    dtype = torch.float16 if cuda else torch.float32               # la T4 no soporta bf16
    base = AutoModelForCausalLM.from_pretrained(modelo, revision=revision, torch_dtype=dtype,
                                                device_map="auto" if cuda else None)
    base.config.use_cache = False
    base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    base.enable_input_require_grads()
    lora = LoraConfig(r=h["r"], lora_alpha=h["alpha"], lora_dropout=h["dropout"],
                      target_modules=h["target_modules"], bias="none", task_type="CAUSAL_LM")
    model = get_peft_model(base, lora)
    for p in model.parameters():                                   # adapter en fp32 (GradScaler de fp16)
        if p.requires_grad:
            p.data = p.data.float()
    entrenables = sum(p.numel() for p in model.parameters() if p.requires_grad)
    totales = sum(p.numel() for p in model.parameters())
    print(f"parámetros entrenables: {entrenables:,} de {totales:,} ({100 * entrenables / totales:.2f} %)")

    pasos_epoca = math.ceil(len(train) / (h["batch"] * h["acumulacion"]))
    kw_eval = {"eval_strategy": "steps"}
    try:
        TrainingArguments(output_dir=str(salida / "tmp"), **kw_eval)
    except TypeError:                                              # transformers < 4.46
        kw_eval = {"evaluation_strategy": "steps"}
    args = TrainingArguments(
        output_dir=str(salida / "checkpoints"), per_device_train_batch_size=h["batch"],
        per_device_eval_batch_size=h["batch"], gradient_accumulation_steps=h["acumulacion"],
        learning_rate=h["lr"], num_train_epochs=h["epocas"], lr_scheduler_type=h["scheduler"],
        warmup_ratio=h["warmup"], weight_decay=h["weight_decay"], logging_steps=h["log_cada"],
        eval_steps=h["eval_cada"], save_strategy="no", fp16=cuda, report_to=[], seed=h["seed"],
        remove_unused_columns=False, dataloader_num_workers=0, use_cpu=not cuda, **kw_eval)

    class Reloj(TrainerCallback):
        def on_train_begin(self, *a, **k):
            self.t0 = time.time()

        def on_train_end(self, *a, **k):
            self.segundos = time.time() - self.t0

    reloj = Reloj()
    trainer = Trainer(model=model, args=args, train_dataset=train, eval_dataset=val,
                      data_collator=Colador(pad_id), callbacks=[reloj])
    if cuda:
        torch.cuda.reset_peak_memory_stats()
    eval_inicial = trainer.evaluate()                              # loss antes de entrenar (paso 0)
    trainer.train()                                                # (train() reinicia log_history)
    eval_final = trainer.evaluate()
    trainer.state.log_history.insert(0, {"step": 0, "epoch": 0.0, "eval_loss": eval_inicial["eval_loss"]})

    adapter_dir = salida / "adapter"
    model.save_pretrained(adapter_dir)
    tok.save_pretrained(adapter_dir)
    curvas = guardar_curvas(trainer.state.log_history, salida)

    from .datos_ft import sha256_archivo
    info = {
        "agente": "Navegante", "metodo": "SFT con LoRA (PEFT); pesos base congelados; loss solo en la respuesta",
        "modelo_base": modelo, "revision_base": revision,
        "hiperparametros": h, "batch_efectivo": h["batch"] * h["acumulacion"],
        "pasos_optimizacion": trainer.state.global_step, "pasos_por_epoca": pasos_epoca,
        "parametros_entrenables": entrenables, "parametros_totales": totales,
        "datos": {"train": len(train), "val_usado_en_eval": len(val), "descartados_por_largo": desc_t + desc_v,
                  "tokens_prom": round(sum(largos) / len(largos)), "tokens_max": max(largos),
                  "sha256_train": sha256_archivo(datos_dir / "train.jsonl"),
                  "sha256_val": sha256_archivo(datos_dir / "val.jsonl")},
        "loss_val_inicial": eval_inicial["eval_loss"], "loss_val_final": eval_final["eval_loss"],
        "loss_train_final": next((f["loss_train"] for f in reversed(curvas) if "loss_train" in f), None),
        "tiempo_entrenamiento_s": round(reloj.segundos, 1),
        "hardware": {"gpu": torch.cuda.get_device_name(0) if cuda else "CPU (solo prueba)",
                     "vram_total_gb": round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1) if cuda else None,
                     "vram_pico_gb": round(torch.cuda.max_memory_allocated() / 2**30, 2) if cuda else None,
                     "precision": "fp16 (base) + fp32 (adapter), mixed precision" if cuda else "fp32",
                     "python": platform.python_version()},
        "versiones": {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__},
    }
    (salida / "entrenamiento_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: info[k] for k in ["pasos_optimizacion", "loss_val_inicial", "loss_val_final",
                                           "tiempo_entrenamiento_s", "hardware"]}, ensure_ascii=False, indent=2))
    print(f"Adapter guardado en {adapter_dir}")
    return info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datos", default=None, help="carpeta con train.jsonl y val.jsonl (default data/ft)")
    ap.add_argument("--salida", default=None, help="carpeta de salida (default entrenamiento/)")
    ap.add_argument("--n-train", type=int, default=None, help="usar solo n ejemplos de train")
    for k in ["r", "alpha", "epocas", "batch", "acumulacion", "eval_cada", "max_len", "n_val_eval"]:
        ap.add_argument("--" + k.replace("_", "-"), type=int, default=None)
    for k in ["lr", "dropout", "warmup"]:
        ap.add_argument("--" + k, type=float, default=None)
    a = ap.parse_args(argv)
    hiper = {k: v for k, v in vars(a).items() if k in HIPER and v is not None}
    entrenar(a.datos, a.salida, hiper=hiper, n_train=a.n_train)


if __name__ == "__main__":
    main()
