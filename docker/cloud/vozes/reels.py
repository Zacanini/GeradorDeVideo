"""Vozes dos reels (uso autorizado pelos donos, registrado em projects/ref-vozes-reels/plan/consentimento.json).

    /opt/v/qwen/bin/python reels.py <projeto>     # depois de separar a voz com o Demucs (reels.sh)

Para cada reel: trecho de 10–14 s da voz limpa (sem música) → duas variações leves do timbre (condição dos donos:
"variar um pouco") → o Qwen3-TTS Base clona cada variação nas mesmas 3 frases.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

FRASES = [
    "Para tudo! Em mil novecentos e dez, quatro navios de guerra apontaram os canhões para o Rio de Janeiro.",
    "Ninguém na cidade sabia o que ia acontecer. Os marinheiros tinham uma exigência. Só uma.",
    "E o que aconteceu depois? Ninguém esperava.",
]
# rubberband com formantes deslocados: muda um pouco o timbre (não só a nota)
VARIACOES = {"grave": "rubberband=pitch=0.955:formant=shifted", "aguda": "rubberband=pitch=1.045:formant=shifted"}


def main() -> None:
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    proj = Path(sys.argv[1])
    trechos = json.loads((proj / "plan" / "trechos.json").read_text(encoding="utf-8"))
    saida = proj / "elenco"
    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
    for reel, t in trechos.items():
        voz = proj / "voz" / reel / "vocals.wav"
        if not voz.exists():
            print(json.dumps({"reel": reel, "erro": "sem voz separada"}), flush=True)
            continue
        for nome, filtro in VARIACOES.items():
            d = saida / f"{reel}-{nome}"
            d.mkdir(parents=True, exist_ok=True)
            ref = d / "ref.wav"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(t["ini"]), "-to",
                            str(t["fim"] + 0.2), "-i", str(voz), "-ac", "1", "-ar", "24000",
                            "-af", f"{filtro},highpass=f=60,loudnorm=I=-18:TP=-2", str(ref)], check=True)
            (d / "ref.txt").write_text(t["texto"], encoding="utf-8")
            durs = []
            for i, texto in enumerate(FRASES, 1):
                torch.manual_seed(7)
                w, sr = model.generate_voice_clone(text=texto, language="Portuguese", ref_audio=str(ref),
                                                   ref_text=t["texto"])
                a = np.asarray(w[0], dtype="float32").reshape(-1)
                sf.write(str(d / f"frase{i}.wav"), a, sr, subtype="PCM_16")
                durs.append(round(len(a) / sr, 2))
            print(json.dumps({"voz": d.name, "frases_s": durs}), flush=True)


if __name__ == "__main__":
    main()
