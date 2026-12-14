"""Elenco de vozes do Universo Palito (fase 2, rodada 2): desenhar → congelar → clonar.

    /opt/v/qwen/bin/python elenco.py <pasta_saida>

1. Qwen3-TTS VoiceDesign cria a voz de cada personagem a partir de uma descrição e grava uma referência (~9 s).
2. Essa referência fica congelada: é ela que garante a mesma voz do começo ao fim de um vídeo longo.
3. Qwen3-TTS Base (o motor que venceu o teste cego em fala) clona a referência nas frases do personagem.
Saída: <pasta>/<voz>/ref.wav, ref.txt, frase1..3.wav e tempos.json.
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

REF_PALITO = ("Olá, eu sou o Palito. Hoje eu vou te contar uma história que começa num lugar inesperado, "
              "com uma pergunta simples e uma resposta que ninguém esperava.")
REF_NARRADOR = ("Esta é uma história que começa num lugar inesperado, com uma pergunta simples "
                "e uma resposta que ninguém esperava.")

PERSONAS = {
    "cientista": {
        "voz": "A Brazilian man around 35, enthusiastic and curious science communicator, bright clear voice, "
               "slightly fast pace, smiling tone, slows down for big reveals.",
        "sotaque": "Speaks Brazilian Portuguese with a São Paulo (paulistano) accent.",
        "frases": ["Hipótese do dia: um pedacinho de matéria menor que uma bola de tênis pode iluminar uma cidade inteira.",
                   "Parece exagero? Então vamos abrir um átomo e ver o que tem lá dentro.",
                   "E aqui vem a parte mais incrível... a matéria é quase toda vazia."],
    },
    "viajante": {
        "voz": "A Brazilian man around 55, deep warm theatrical storyteller voice, cinematic narration, "
               "dramatic pauses, captivating.",
        "sotaque": "Speaks Brazilian Portuguese with a Rio de Janeiro (carioca) accent.",
        "frases": ["Em mil novecentos e dez, numa madrugada abafada no Rio de Janeiro, quatro navios apontaram os canhões para a cidade.",
                   "Ninguém sabia o que viria depois... nem mesmo quem deu a ordem.",
                   "Segura firme, que nós vamos voltar no tempo."],
    },
    "pensador": {
        "voz": "A Brazilian man around 65, calm serene reflective voice, soft and slow, long thoughtful pauses, wise.",
        "sotaque": "Speaks Brazilian Portuguese with a gentle Minas Gerais (mineiro) accent.",
        "frases": ["E se tudo o que você chama de escolha... já estivesse decidido antes de você nascer?",
                   "Sócrates dizia que só sabia que nada sabia. Talvez ele estivesse certo.",
                   "Respira. Pensa comigo, sem pressa."],
    },
    "geek": {
        "voz": "A young Brazilian man around 25, fast energetic tech enthusiast, short punchy sentences, "
               "casual excited tone.",
        "sotaque": "Speaks Brazilian Portuguese with a young São Paulo accent.",
        "frases": ["Seu celular tem mais poder de processamento do que a NASA usou pra chegar na Lua.",
                   "Parece mágica, mas é só física, código e muita engenharia. Bora ver como.",
                   "Spoiler: a parte difícil não é o chip. É a fábrica."],
    },
    "investigador": {
        "voz": "A Brazilian man around 30, playful energetic detective-like storyteller, lots of variation in tone "
               "and rhythm, humorous and curious.",
        "sotaque": "Speaks Brazilian Portuguese with a Northeastern Brazilian accent from Recife, Pernambuco.",
        "frases": ["Existe uma árvore no Japão que sobreviveu a uma bomba atômica. E ela continua de pé até hoje.",
                   "Duvida? Eu também duvidei. Então fui atrás das pistas.",
                   "Caso encerrado! Ou quase..."],
    },
}
NEUTRO = "Speaks standard neutral Brazilian Portuguese, with no strong regional accent."
NARRADOR = {
    "frases": ["Em mil oitocentos e oito, uma frota inteira cruzou o oceano levando um império em fuga.",
               "O que aconteceu naquela noite mudaria o Brasil para sempre.",
               "E esta é a história que quase ninguém conta."],
    "grave": "A Brazilian man around 45, deep firm documentary narrator voice, serious and immersive, measured pace, "
             "cinematic. Speaks standard neutral Brazilian Portuguese.",
    "caloroso": "A Brazilian man around 40, warm intimate documentary narrator voice, close and engaging, "
                "measured pace, cinematic. Speaks standard neutral Brazilian Portuguese.",
}


def vozes() -> list[dict]:
    lista = []
    for nome, p in PERSONAS.items():
        lista.append({"id": f"{nome}-sotaque", "instruct": f"{p['voz']} {p['sotaque']}", "ref": REF_PALITO,
                      "frases": p["frases"]})
        lista.append({"id": f"{nome}-neutro", "instruct": f"{p['voz']} {NEUTRO}", "ref": REF_PALITO,
                      "frases": p["frases"]})
    for v in ("grave", "caloroso"):
        lista.append({"id": f"narrador-{v}", "instruct": NARRADOR[v], "ref": REF_NARRADOR, "frases": NARRADOR["frases"]})
    return lista


def main() -> None:
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    saida = Path(sys.argv[1])
    lista = vozes()

    def salvar(out: Path, wav, sr) -> float:
        a = np.asarray(wav, dtype="float32").reshape(-1)
        out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out), a, sr, subtype="PCM_16")
        return round(len(a) / sr, 2)

    t0 = time.monotonic()
    design = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0",
                                           dtype=torch.bfloat16)
    for v in lista:
        torch.manual_seed(7)
        w, sr = design.generate_voice_design(text=v["ref"], language="Portuguese", instruct=v["instruct"])
        v["ref_s"] = salvar(saida / v["id"] / "ref.wav", w[0], sr)
        (saida / v["id"] / "ref.txt").write_text(v["ref"], encoding="utf-8")
        print(json.dumps({"desenhada": v["id"], "ref_s": v["ref_s"]}), flush=True)
    del design
    gc.collect()
    torch.cuda.empty_cache()

    clone = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
    for v in lista:
        ref = str(saida / v["id"] / "ref.wav")
        v["frases_s"] = []
        for i, texto in enumerate(v["frases"], 1):
            torch.manual_seed(7)
            w, sr = clone.generate_voice_clone(text=texto, language="Portuguese", ref_audio=ref, ref_text=v["ref"])
            v["frases_s"].append(salvar(saida / v["id"] / f"frase{i}.wav", w[0], sr))
        (saida / v["id"] / "voz.json").write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"clonada": v["id"], "frases_s": v["frases_s"]}), flush=True)
    print(json.dumps({"total_s": round(time.monotonic() - t0, 1)}), flush=True)


if __name__ == "__main__":
    main()
