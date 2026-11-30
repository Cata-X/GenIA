"""Pruebas del Entregable 4 (sin GPU): dataset, separacion, cableado del adapter, evaluacion por paso."""
import json
import pytest

from src import datos_ft
from src.agents import parse_navegante
from src.calidad_navegante import clasificar, calidad_traza
from src.evaluate import evaluar, importar_d3, hechos_previos, cargar_dataset
from src.llm import VistaLLM, vista
from src.llm_simulado import LLMSimulado
from src.orchestrator import CONFIGS, Tracer, resolver
from src.tools import Entorno


@pytest.fixture(scope="module")
def pequeno():
    return {s: datos_ft.construir_split(s, n) for s, n in [("train", 120), ("val", 30), ("prueba", 30)]}


def test_etiquetas_validas_y_optimas(pequeno):
    for d in pequeno.values():
        assert datos_ft.verificar_etiquetas(d) == []


def test_respuesta_en_formato_del_prompt(pequeno):
    for x in pequeno["train"][:40]:
        assert x["respuesta"].startswith("Meta hacia: ") and x["respuesta"].endswith("| valor: 0 | adyacente: sí")
        p = parse_navegante(x["respuesta"])
        assert p.nombre == x["nombre_objetivo"] and list(p.coord) == x["celda_objetivo"]
        # la coordenada de la etiqueta aparece tal cual en la linea de "Movimientos posibles" del prompt
        sit = x["prompt"].split("<situacion>")[-1]
        assert f"- {p.nombre}: ({p.coord[0]}, {p.coord[1]}) -> valor 0 [libre]" in sit


def test_prompt_identico_al_del_sistema(pequeno):
    """El prompt del dataset es el que arma el orquestador del D3 para ese estado."""
    from src.prompts import plantilla_navegante, render_navegante
    x = next(e for e in pequeno["train"] if e["tipo"] != "reintento")
    env = Entorno(x["lab"], tuple(x["ruta"][0]), tuple(x["meta"]))
    for c in x["ruta"][1:]:
        env.mover(tuple(c))
    assert env.pos == tuple(x["pos"])
    assert render_navegante(plantilla_navegante("v1"), env.observar(), env) == x["prompt"]


def test_meta_hacia():
    assert datos_ft.meta_hacia("Abajo (2 filas) y Izquierda (6 columnas)") == "Abajo e Izquierda"
    assert datos_ft.meta_hacia("Arriba (4 filas) y Derecha (1 columnas)") == "Arriba y Derecha"
    assert datos_ft.meta_hacia("Izquierda (6 columnas)") == "Izquierda"


def test_separacion_de_evaluacion(pequeno):
    rep = datos_ft.verificar_separacion(pequeno)
    assert rep["ok"] and rep["laberintos_evaluacion"] == 20
    ev = {datos_ft.hash_grilla(x["laberinto"]) for x in cargar_dataset(None, 20)}
    malo = {"train": [dict(pequeno["train"][0], hash_lab=next(iter(ev)))]}
    assert not datos_ft.verificar_separacion(malo)["ok"]          # detecta una fuga


def test_hay_estados_dificiles(pequeno):
    st = datos_ft.estadisticas(pequeno["train"])
    assert st["frac_meta_bloqueada"] > 0.3 and st["frac_retroceso_a_visitada"] > 0.03
    assert set(st["por_tipo"]) == {"ruta_optima", "desvio", "reintento"}


class Espia(LLMSimulado):
    """Registra que agente uso el adapter."""
    def __init__(self):
        super().__init__(seed=0)
        self.registro = []

    def generar(self, prompt, max_new_tokens=60, n=1, temperatura=0.0, seed=None, adapter=False):
        self.registro.append((prompt.lstrip()[:60], adapter))
        return super().generar(prompt, max_new_tokens, n, temperatura, seed, adapter)

    def generar_lote(self, prompts, max_new_tokens=60, adapter=False, **kw):
        for p in prompts:
            self.registro.append((p.lstrip()[:60], adapter))
        return super().generar_lote(prompts, max_new_tokens, adapter, **kw)


def test_solo_el_navegante_usa_el_adapter():
    llm = Espia()
    x = cargar_dataset(None, 20)[2]
    resolver(llm, x["laberinto"], tuple(x["inicio"]), tuple(x["meta"]), CONFIGS["ft_navegante"], id_lab=2)
    nav = {a for p, a in llm.registro if "Navegante" in p}
    otros = {a for p, a in llm.registro if "Navegante" not in p}
    assert nav == {True} and otros <= {False} and otros
    llm.registro.clear()
    resolver(llm, x["laberinto"], tuple(x["inicio"]), tuple(x["meta"]), CONFIGS["completo"], id_lab=2)
    assert {a for _, a in llm.registro} == {False}


def test_ft_solo_cambia_los_pesos():
    a, b = CONFIGS["completo"].a_dict(), CONFIGS["ft_navegante"].a_dict()
    distintos = {k for k in a if a[k] != b[k]}
    assert distintos == {"nombre", "navegante_ft"}


def test_vista_sin_adapter():
    class Plano:
        def generar(self, *a, **k): return ["x"]
    assert vista(Plano(), False).generar("p") == ["x"]
    with pytest.raises(ValueError):
        vista(Plano(), True)
    assert isinstance(LLMSimulado().vista(True), VistaLLM)


def test_clasificar():
    lab = [[0, 1], [0, 0]]
    assert clasificar(lab, (0, 0), (1, 1), "Meta hacia: Abajo | Elijo: Abajo | (1, 0) | valor: 0")[0] == "válida y óptima"
    assert clasificar(lab, (0, 0), (1, 1), "Elijo: Derecha | (0, 1) | valor: 0")[0] == "muro/borde"
    assert clasificar(lab, (0, 0), (1, 1), "Elijo: Derecha | (1, 0) | valor: 0")[0] == "nombre≠coordenada"
    assert clasificar(lab, (0, 0), (1, 1), "no sé")[0] == "ilegible"


def test_evaluacion_d4_e_importar_d3(tmp_path):
    out, tr = tmp_path / "r", tmp_path / "t"
    d3 = tmp_path / "d3"
    p3 = evaluar(LLMSimulado(seed=0), ["aleatorio", "completo", "sin_critico"], 3, d3, tmp_path / "t3")
    importar_d3(p3, out)
    p = evaluar(LLMSimulado(seed=0), None, 3, out, tr)            # por defecto: ft_navegante
    assert hechos_previos(p) == {(i, m) for i in range(3) for m in ["aleatorio", "completo", "ft_navegante"]}
    fila = calidad_traza(tr / "ft_navegante.jsonl")
    assert fila["propuestas"] > 0 and fila["% válidas"] > 50


def test_evaluar_pasos_simulado(tmp_path, pequeno):
    from src.evaluar_pasos import evaluar_pasos
    datos_ft.escribir_jsonl(tmp_path / "prueba.jsonl", pequeno["prueba"])
    df, res = evaluar_pasos(LLMSimulado(seed=1), tmp_path / "prueba.jsonl", out_dir=tmp_path)
    t = res["tabla"].set_index("Navegante")
    assert t.loc["ajustado", "% válidas"] > t.loc["base", "% válidas"]
    assert (tmp_path / "pasos_resumen.csv").exists()


def test_demo_simulada(tmp_path):
    from src.demo import demo
    r, rb, cuenta = demo(LLMSimulado(seed=0), semilla=12345, sistema_base=True, traces_dir=tmp_path)
    assert cuenta["total"] > 0 and (tmp_path / "demo_12345_ft.jsonl").exists()
    eventos = [json.loads(l) for l in open(tmp_path / "demo_12345_ft.jsonl", encoding="utf-8")]
    assert any(e.get("de") == "Navegante base (sombra)" for e in eventos)


transformers = pytest.importorskip("transformers")


def test_tokenizacion_enmascara_el_prompt(tmp_path, pequeno):
    """La perdida solo cubre la respuesta + <|im_end|>, y el prompt es el mismo texto que usa QwenLLM."""
    from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders
    from transformers import PreTrainedTokenizerFast
    from src.entrenar import tokenizar, texto_chat, Colador
    t = Tokenizer(models.BPE())
    t.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    t.decoder = decoders.ByteLevel()
    esp = ["<|endoftext|>", "<|im_start|>", "<|im_end|>"]
    t.train_from_iterator([x["prompt"] for x in pequeno["train"][:20]],
                          trainers.BpeTrainer(vocab_size=500, special_tokens=esp,
                                              initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    tok = PreTrainedTokenizerFast(tokenizer_object=t, eos_token="<|im_end|>", pad_token="<|endoftext|>",
                                  additional_special_tokens=esp)
    tok.chat_template = ("{% for m in messages %}<|im_start|>{{ m['role'] }}\n{{ m['content'] }}<|im_end|>\n"
                         "{% endfor %}{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}")
    x = pequeno["train"][0]
    e = tokenizar(tok, x, 10_000)
    resp = [i for i, l in zip(e["input_ids"], e["labels"]) if l != -100]
    assert tok.decode(resp) == x["respuesta"] + "<|im_end|>"
    n_p = sum(1 for l in e["labels"] if l == -100)
    assert tok.decode(e["input_ids"][:n_p]) == texto_chat(tok, x["prompt"])
    assert tokenizar(tok, x, 10) is None                          # demasiado largo -> se descarta
    lote = Colador(tok.pad_token_id)([e, tokenizar(tok, pequeno["train"][1], 10_000)])
    assert lote["input_ids"].shape == lote["labels"].shape == lote["attention_mask"].shape
