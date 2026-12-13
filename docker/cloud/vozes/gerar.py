"""Teste cego de vozes na GPU (fase 2 do PLANO_RUNPOD.md). Roda dentro do venv de cada motor:

    python gerar.py <motor> <pasta_saida> [<ref.wav> <texto da ref>]

Motores: qwen-custom, qwen-design, qwen-clone, chatterbox, f5. Cada frase vira <pasta>/<motor>/fraseN.wav e um
`tempos.json` com o tempo de carga e de geração. Falha de um motor não afeta os outros (cada um roda à parte).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

FRASES = [
    "Você sabia que uma revolta de marinheiros quase bombardeou o Rio de Janeiro?",
    "Às três da madrugada, os canhões giraram devagar... e apontaram para a cidade.",
    "João Cândido, o Almirante Negro, deu a ordem sem levantar a voz.",
    "Era vinte e dois de novembro de mil novecentos e dez.",
    "Mais de dois mil homens, quatro navios de guerra e uma única exigência: o fim da chibata.",
]
NARRADOR = ("Narrador brasileiro de documentário, voz masculina grave e madura, sotaque do Brasil, "
            "ritmo pausado, tom sério e envolvente, como num filme histórico.")


def salvar(out: Path, wav, sr: int) -> float:
    import numpy as np
    import soundfile as sf

    a = np.asarray(wav, dtype="float32").reshape(-1)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), a, sr, subtype="PCM_16")
    return round(len(a) / sr, 2)


def main() -> None:
    motor, pasta = sys.argv[1], Path(sys.argv[2]) / sys.argv[1]
    ref = sys.argv[3] if len(sys.argv) > 3 else ""
    ref_txt = sys.argv[4] if len(sys.argv) > 4 else ""
    import torch

    t0 = time.monotonic()
    tempos: dict = {"motor": motor, "frases": []}

    if motor.startswith("qwen"):
        from qwen_tts import Qwen3TTSModel

        repo = {"qwen-custom": "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
                "qwen-design": "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                "qwen-clone": "Qwen/Qwen3-TTS-12Hz-1.7B-Base"}[motor]
        model = Qwen3TTSModel.from_pretrained(repo, device_map="cuda:0", dtype=torch.bfloat16)

        def gerar(texto):
            if motor == "qwen-custom":
                w, sr = model.generate_custom_voice(text=texto, language="Portuguese", speaker="Ryan", instruct=NARRADOR)
            elif motor == "qwen-design":
                w, sr = model.generate_voice_design(text=texto, language="Portuguese", instruct=NARRADOR)
            else:
                w, sr = model.generate_voice_clone(text=texto, language="Portuguese", ref_audio=ref, ref_text=ref_txt)
            return w[0], sr

    elif motor == "chatterbox":
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS

        model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")

        def gerar(texto):
            kw = {"audio_prompt_path": ref} if ref else {}
            w = model.generate(texto, language_id="pt", exaggeration=0.5, cfg_weight=0.5, **kw)
            return w.squeeze(0).cpu().numpy(), model.sr

    elif motor == "f5":
        from huggingface_hub import hf_hub_download, list_repo_files
        from f5_tts.api import F5TTS

        repo = "firstpixel/F5-TTS-pt-br"
        arquivos = list_repo_files(repo)
        ckpt = sorted(f for f in arquivos if f.endswith((".safetensors", ".pt")))[-1]
        vocab = next((f for f in arquivos if f.endswith("vocab.txt")), None)
        erro = None
        for arq_modelo in ("F5TTS_Base", "F5TTS_v1_Base"):  # o pt-br foi treinado sobre uma das duas bases
            try:
                model = F5TTS(model=arq_modelo, ckpt_file=hf_hub_download(repo, ckpt),
                              vocab_file=hf_hub_download(repo, vocab) if vocab else "")
                break
            except Exception as e:  # noqa: BLE001
                erro = e
        else:
            raise SystemExit(f"F5 não carregou: {erro}")
        tempos["checkpoint"] = f"{repo}/{ckpt} ({arq_modelo})"

        def gerar(texto):
            w, sr, _ = model.infer(ref_file=ref, ref_text=ref_txt, gen_text=texto, seed=7)
            return w, sr

    else:
        raise SystemExit(f"motor desconhecido: {motor}")

    tempos["carga_s"] = round(time.monotonic() - t0, 1)
    for i, texto in enumerate(FRASES, 1):
        t1 = time.monotonic()
        torch.manual_seed(7)
        wav, sr = gerar(texto)
        dur = salvar(pasta / f"frase{i}.wav", wav, sr)
        tempos["frases"].append({"n": i, "audio_s": dur, "gerar_s": round(time.monotonic() - t1, 1)})
        print(json.dumps(tempos["frases"][-1]), flush=True)
    (pasta / "tempos.json").write_text(json.dumps(tempos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
