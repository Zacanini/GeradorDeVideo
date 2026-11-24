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

PERSONA_GAP_MS = 1300   # silêncio entre uma persona e outra no áudio comparativo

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


def persona_test(slug: str = "teste-vozes-personas", only: list[str] | None = None) -> dict:
    """`studio voices personas`: a amostra de cada canal (ficha `amostra`: [clima, frase]) na voz, velocidade, clima e
    pausa da persona, como o `narrate` faria. Saída: previews/vozes/persona_<canal>.m4a e personas.m4a (todas em
    sequência, na ordem de `ordem`)."""
    from studio import channels
    from studio.brief import brief_new, silence, tts_scene

    project = Project(slug)
    if not project.exists():
        brief_new(slug, "Teste de vozes das personas")
    out_dir = project.path("previews", "vozes")
    out_dir.mkdir(parents=True, exist_ok=True)
    work = project.scratch("vozes-personas")
    work.mkdir(parents=True, exist_ok=True)
    log = project.log_path("vozes")
    order, res = [], {}
    for key, c in channels.channels().items():
        if only and key not in only:
            continue
        lines = c.get("amostra") or []
        if not lines:
            continue
        v = c["voz"]
        hold = round(350 * float(v.get("pausa", 1.0)))
        parts = []
        for i, (mood, text) in enumerate(lines):
            wav = work / f"{key}_{i}.wav"
            tts_scene(text, v["voice"], float(v.get("speed", 1.05)), wav, mood, i == len(lines) - 1,
                      float(v.get("entonacao", 0.0)))
            gap = work / f"{key}_{i}_gap.wav"
            silence(gap, hold)
            parts += [wav, gap]
        out = out_dir / f"persona_{key}.m4a"
        inputs = [a for w in parts for a in ("-i", str(w))]
        graph = "".join(f"[{i}:a]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11[o]"
        run_ffmpeg([*inputs, "-filter_complex", graph, "-map", "[o]", "-ar", "48000", "-ac", "1", "-c:a", "aac", "-b:a", "128k", str(out)], log)
        res[key] = {"persona": c["persona"], "voz": v["voice"], "velocidade": v.get("speed"), "pausa": v.get("pausa", 1.0),
                    "audio_s": round(float(ffprobe_json(out)["format"]["duration"]), 1), "arquivo": project.rel(out)}
        order.append(out)
    if not order:
        raise StudioError("nenhum canal com `amostra` na ficha")
    gap = work / "persona_gap.wav"
    silence(gap, PERSONA_GAP_MS)
    seq = [x for o in order for x in (o, gap)][:-1]
    allp = out_dir / "personas.m4a"
    inputs = [a for w in seq for a in ("-i", str(w))]
    graph = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono[a{i}];" for i in range(len(seq))) + \
        "".join(f"[a{i}]" for i in range(len(seq))) + f"concat=n={len(seq)}:v=0:a=1[o]"
    run_ffmpeg([*inputs, "-filter_complex", graph, "-map", "[o]", "-c:a", "aac", "-b:a", "128k", str(allp)], log)
    return {"project": slug, "ordem": list(res), "personas": res, "todas": project.rel(allp)}
