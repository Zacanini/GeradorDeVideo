"""`studio voices test`: o mesmo texto em várias vozes, para escolher pelo ouvido (teste cego).

Motores:
- kokoro      (venv principal, ~82M parâmetros, rápido, PT-BR travado)
- chatterbox  (venv /opt/tts/chatterbox, Chatterbox Multilingual V3 pt-br, 0,5B)
- qwen        (venv /opt/tts/qwen, Qwen3-TTS 0.6B CustomVoice)

Saída: `previews/vozes/<letra>.m4a` com volume igualado (-16 LUFS) e `previews/vozes/gabarito.json`
(qual letra é qual voz, tempo de geração e fator de tempo real). As letras são embaralhadas.
"""

from __future__ import annotations

import json
import random
import string
import subprocess
import time
from pathlib import Path

from studio.media import run_ffmpeg
from studio.project import Project, StudioError

WORKERS = Path(__file__).parent / "tts_workers"
ENGINES = {
    "chatterbox": ("/opt/tts/chatterbox/bin/python", "chatterbox_worker.py"),
    "qwen": ("/opt/tts/qwen/bin/python", "qwen_worker.py"),
}
DEFAULT_TEXT = ("Por quase quinhentos anos, Roma dominou o mundo mediterrâneo. Mas, no ano de quatrocentos e setenta "
                "e seis, o último imperador do Ocidente perdeu o trono. Como um império tão poderoso chegou ao fim? "
                "Em quatrocentos e dez, os visigodos, liderados por Alarico, entraram em Roma.")
DEFAULT_VOICES = ["kokoro:pm_alex", "kokoro:pf_dora", "chatterbox:padrao", "qwen:Ryan", "qwen:Serena"]


def run_worker(engine: str, spec: dict, work: Path, log: Path) -> list[dict]:
    py, script = ENGINES[engine]
    if not Path(py).exists():
        raise StudioError(f"motor {engine} não instalado na imagem ({py})")
    job = work / f"{engine}_jobs.json"
    job.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    with log.open("a", encoding="utf-8") as lf:
        proc = subprocess.run([py, str(WORKERS / script), str(job)], stdout=subprocess.PIPE, stderr=lf,
                              text=True, check=False)
    lines = [json.loads(x) for x in proc.stdout.splitlines() if x.startswith("{")]
    if proc.returncode != 0:
        raise StudioError(f"{engine} falhou (exit {proc.returncode}); veja {log}")
    return lines


CLONE = {"clone": {"exaggeration": 0.5, "cfg_weight": 0.5}, "clone-exp": {"exaggeration": 0.7, "cfg_weight": 0.35}}


def prepare_ref(src: Path, start_ms: int, end_ms: int, out: Path, log: Path) -> Path:
    """Trecho de referência para clonar: mono 24 kHz, sem graves de música, ruído atenuado, volume padrão."""
    run_ffmpeg(["-ss", f"{start_ms / 1000:.3f}", "-to", f"{end_ms / 1000:.3f}", "-i", str(src),
                "-af", "highpass=f=80,afftdn=nr=10:nf=-40,loudnorm=I=-20:TP=-2,aresample=24000",
                "-ac", "1", "-c:a", "pcm_s16le", str(out)], log)
    return out


def voice_test(slug: str, text: str = DEFAULT_TEXT, voices: list[str] | None = None,
               ref: Path | None = None) -> dict:
    project = Project(slug).require()
    voices = voices or DEFAULT_VOICES
    out_dir = project.path("previews", "vozes")
    out_dir.mkdir(parents=True, exist_ok=True)
    work = project.scratch("vozes")
    work.mkdir(parents=True, exist_ok=True)
    log = project.log_path("vozes")
    raw: dict[str, dict] = {}

    by_engine: dict[str, list[str]] = {}
    for v in voices:
        eng, _, name = v.partition(":")
        if eng not in ("kokoro", *ENGINES):
            raise StudioError(f"motor desconhecido: {eng}")
        by_engine.setdefault(eng, []).append(name)

    for eng, names in by_engine.items():
        if eng == "kokoro":
            from studio.brief import tts_scene

            for n in names:
                t0 = time.monotonic()
                wav = work / f"kokoro_{n}.wav"
                tts_scene(text, n, 1.0, wav)
                raw[f"kokoro:{n}"] = {"wav": wav, "seconds": round(time.monotonic() - t0, 1), "load_s": 0}
            continue
        jobs = [{"text": text, "out": str(work / f"{eng}_{n}.wav"),
                 **({"speaker": n} if eng == "qwen" else {}), **CLONE.get(n, {})} for n in names]
        spec = {"jobs": jobs}
        if any(n in CLONE for n in names):
            if not ref:
                raise StudioError("vozes clone exigem --ref (trecho de referência)")
            spec["ref"] = str(ref)
        t0 = time.monotonic()
        lines = run_worker(eng, spec, work, log)
        load = next((x["seconds"] for x in lines if x.get("event") == "loaded"), None)
        for n, res in zip(names, [x for x in lines if "out" in x]):
            raw[f"{eng}:{n}"] = {"wav": Path(res["out"]), "seconds": res["seconds"], "load_s": load}
        if len([x for x in lines if "out" in x]) != len(names):
            raise StudioError(f"{eng}: gerou menos áudios que o pedido; veja {log}")
        raw.setdefault(f"_{eng}_total", {"seconds": round(time.monotonic() - t0, 1)})

    keys = [k for k in raw if not k.startswith("_")]
    letters = list(string.ascii_uppercase[:len(keys)])
    random.shuffle(letters)
    key = {}
    for letter, k in sorted(zip(letters, keys)):
        wav = raw[k]["wav"]
        dst = out_dir / f"{letter}.m4a"
        run_ffmpeg(["-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1",
                    "-c:a", "aac", "-b:a", "128k", str(dst)], log)
        from studio.media import ffprobe_json

        dur = float(ffprobe_json(wav)["format"]["duration"])
        key[letter] = {"voz": k, "audio_s": round(dur, 1), "gerado_em_s": raw[k]["seconds"],
                       "carregar_modelo_s": raw[k]["load_s"],
                       "x_tempo_real": round(raw[k]["seconds"] / dur, 2) if dur else None}
    (out_dir / "gabarito.json").write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"project": slug, "arquivos": [project.rel(out_dir / f"{l}.m4a") for l in sorted(key)],
            "gabarito": project.rel(out_dir / "gabarito.json"), "texto_chars": len(text)}
