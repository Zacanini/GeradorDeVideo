"""`studio voices test`: o mesmo texto em várias vozes Kokoro, para escolher pelo ouvido (teste cego).

Saída: `previews/vozes/<letra>.m4a` com volume igualado (-16 LUFS) e `previews/vozes/gabarito.json`
(qual letra é qual voz, tempo de geração e fator de tempo real). As letras são embaralhadas.
Chatterbox e Qwen3-TTS foram testados e removidos (ADR-040): o Kokoro soou melhor em PT-BR.
"""

from __future__ import annotations

import json
import random
import string
import time

from studio.media import ffprobe_json, run_ffmpeg
from studio.project import Project, StudioError

DEFAULT_TEXT = ("Por quase quinhentos anos, Roma dominou o mundo mediterrâneo. Mas, no ano de quatrocentos e setenta "
                "e seis, o último imperador do Ocidente perdeu o trono. Como um império tão poderoso chegou ao fim? "
                "Em quatrocentos e dez, os visigodos, liderados por Alarico, entraram em Roma.")
DEFAULT_VOICES = ["kokoro:pm_alex", "kokoro:pf_dora", "kokoro:pm_santa"]


def voice_test(slug: str, text: str = DEFAULT_TEXT, voices: list[str] | None = None, speed: float = 1.0) -> dict:
    from studio.brief import tts_scene

    project = Project(slug).require()
    voices = voices or DEFAULT_VOICES
    out_dir = project.path("previews", "vozes")
    out_dir.mkdir(parents=True, exist_ok=True)
    work = project.scratch("vozes")
    work.mkdir(parents=True, exist_ok=True)
    log = project.log_path("vozes")
    raw: dict[str, dict] = {}
    for v in voices:
        eng, _, name = v.partition(":")
        if eng != "kokoro" or not name:
            raise StudioError(f"voz inválida: {v} (use kokoro:<voz>)")
        t0 = time.monotonic()
        wav = work / f"kokoro_{name}.wav"
        tts_scene(text, name, speed, wav)
        raw[v] = {"wav": wav, "seconds": round(time.monotonic() - t0, 1)}
    letters = list(string.ascii_uppercase[:len(raw)])
    random.shuffle(letters)
    key = {}
    for letter, k in sorted(zip(letters, raw)):
        wav = raw[k]["wav"]
        run_ffmpeg(["-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1",
                    "-c:a", "aac", "-b:a", "128k", str(out_dir / f"{letter}.m4a")], log)
        dur = float(ffprobe_json(wav)["format"]["duration"])
        key[letter] = {"voz": k, "audio_s": round(dur, 1), "gerado_em_s": raw[k]["seconds"],
                       "x_tempo_real": round(raw[k]["seconds"] / dur, 2) if dur else None}
    (out_dir / "gabarito.json").write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"project": slug, "arquivos": [project.rel(out_dir / f"{l}.m4a") for l in sorted(key)],
            "gabarito": project.rel(out_dir / "gabarito.json"), "texto_chars": len(text)}
