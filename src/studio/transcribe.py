"""`studio transcribe` (faster-whisper, CPU int8) e `studio models` (download explícito).

Transcrição roda com local_files_only=True: nunca baixa nada sozinha.
"""

from __future__ import annotations

import os
import shutil
import time
from pathlib import Path

from studio.contracts import Segment, Transcript, Word
from studio.hashing import sha256_json
from studio.media import run_ffmpeg, tool_version
from studio.project import Project, StudioError, cache_key, file_hash, record_step, step_is_fresh, write_json
from studio.timecode import ms_to_clock, ms_to_srt, seconds_to_ms

DEFAULT_PARAMS = {
    "beam_size": 5,
    "vad_filter": True,
    "vad_min_silence_ms": 500,
    "word_timestamps": True,
    "condition_on_previous_text": False,  # reduz loops de repetição em áudio longo
    "compute_type": "int8",
}


def _model_name(model: str | None) -> str:
    return model or os.environ.get("STUDIO_WHISPER_MODEL", "large-v3-turbo")


def _fw_version() -> str:
    from importlib.metadata import version

    return version("faster-whisper")


# ── modelos ───────────────────────────────────────────────────────────────────
def models_pull(name: str | None) -> dict:
    from faster_whisper import download_model

    model = _model_name(name)
    t0 = time.monotonic()
    path = Path(download_model(model))
    size = sum(f.stat().st_size for f in path.rglob("*") if f.is_file())
    return {"model": model, "path": str(path), "size_gb": round(size / 1024**3, 2),
            "seconds": round(time.monotonic() - t0, 1)}


def models_list() -> dict:
    hub = Path(os.environ.get("HF_HOME", "/models/hf")) / "hub"
    found = []
    if hub.exists():
        for d in sorted(hub.glob("models--*")):
            size = sum(f.stat().st_size for f in d.rglob("*") if f.is_file() and not f.is_symlink())
            found.append({"repo": d.name.removeprefix("models--").replace("--", "/"),
                          "size_gb": round(size / 1024**3, 2)})
    return {"models_dir": str(hub), "models": found}


# ── transcrição ───────────────────────────────────────────────────────────────
def is_suspect(text: str, no_speech_prob: float | None, avg_logprob: float | None,
               prev: tuple[str, int] | None, start_ms: int) -> bool:
    """Heurística conservadora de alucinação.

    Não usa compression_ratio: no faster-whisper ele é da janela de 30 s, não do segmento,
    e marcava falas curtas legítimas ("15%", "280").
    `prev` = (texto, end_ms) do segmento anterior.
    """
    text = text.strip()
    if not text:
        return True
    if (no_speech_prob or 0) > 0.6 and (avg_logprob or 0) < -0.8:
        return True
    # mesma frase repetida colada na anterior: loop típico do Whisper
    return prev is not None and text == prev[0] and start_ms - prev[1] < 1500


def mark_suspects(segments: list[Segment]) -> int:
    prev = None
    n = 0
    for seg in segments:
        seg.suspect = is_suspect(seg.text, seg.no_speech_prob, seg.avg_logprob, prev, seg.start_ms)
        prev = (seg.text.strip(), seg.end_ms)
        n += seg.suspect
    return n


def _write_derivatives(base: Path, tr: Transcript) -> list[Path]:
    """SRT, texto compacto para agentes e palavras no formato HyperFrames."""
    srt_lines, txt_lines, hf_words = [], [], []
    n = 0
    for seg in tr.segments:
        # texto do agente mantém tudo (suspeito marcado); legenda e palavras excluem suspeitos
        txt_lines.append(f"[{ms_to_clock(seg.start_ms)}] {'(?) ' if seg.suspect else ''}{seg.text}")
        if seg.suspect:
            continue
        n += 1
        srt_lines += [str(n), f"{ms_to_srt(seg.start_ms)} --> {ms_to_srt(seg.end_ms)}", seg.text, ""]
        for w in seg.words:
            hf_words.append({"id": f"w{len(hf_words)}", "text": w.text,
                             "start": w.start_ms / 1000, "end": w.end_ms / 1000})
    srt = base.with_suffix(".srt")
    txt = base.with_suffix(".txt")
    hfj = base.with_name(base.stem + ".hyperframes.json")
    srt.write_text("\n".join(srt_lines), encoding="utf-8")
    txt.write_text("\n".join(txt_lines) + "\n", encoding="utf-8")
    write_json(hfj, hf_words)
    return [srt, txt, hfj]


def transcribe(
    slug: str,
    model: str | None = None,
    start_ms: int | None = None,
    end_ms: int | None = None,
    force: bool = False,
    beam_size: int | None = None,
    batch_size: int | None = None,
    out_rel: str | None = None,
    step_name: str | None = None,
) -> dict:
    project = Project(slug).require()
    job = project.job()
    wav = project.path("analysis", "audio_16k.wav")
    if not wav.exists():
        raise StudioError("áudio não encontrado: rode `studio ingest` antes")

    model_name = _model_name(model)
    partial = start_ms is not None or end_ms is not None
    if partial:
        start_ms = start_ms or 0
        if end_ms is None or end_ms <= start_ms:
            raise StudioError("trecho inválido: informe --start e --end com end > start")
    params = dict(DEFAULT_PARAMS, model=model_name, language=job.language,
                  range_ms=[start_ms, end_ms] if partial else None)
    if beam_size:
        params["beam_size"] = beam_size
    if batch_size is None:
        batch_size = int(os.environ.get("STUDIO_WHISPER_BATCH", "0"))
    params["batch_size"] = batch_size  # 0 = sequencial; >0 = BatchedInferencePipeline

    if partial:
        tag = f"{model_name}_b{params['beam_size']}_x{batch_size}_{start_ms}-{end_ms}"
        out = project.path("analysis", "bench", f"transcript_{tag}.json")
        step = f"transcribe:{tag}"
    else:
        out = project.path("analysis", "transcript.json")
        step = "transcribe"
    if out_rel:
        out = project.path(out_rel)
    if step_name:
        step = step_name

    inputs = {project.rel(wav): file_hash(wav)}
    tools = {"faster-whisper": _fw_version(), "ffmpeg": tool_version("ffmpeg")}
    key = cache_key(inputs, params, tools)
    if not force and step_is_fresh(project, step, key):
        rec = project.manifest().steps[step]
        return {"project": slug, "cached": True, "output": project.rel(out), "notes": rec.notes}

    from faster_whisper import WhisperModel  # import tardio: só quem transcreve paga o custo

    threads = int(os.environ.get("STUDIO_THREADS", "8"))
    log = project.log_path("transcribe")
    with record_step(project, step, key, inputs, params, tools) as ctx:
        audio_in = wav
        if partial:
            audio_in = project.scratch(f"clip_{start_ms}-{end_ms}.wav")
            run_ffmpeg(["-ss", f"{start_ms / 1000:.3f}", "-t", f"{(end_ms - start_ms) / 1000:.3f}",
                        "-i", str(wav), "-c", "copy", str(audio_in)], log)
        offset = start_ms if partial else 0

        t_load = time.monotonic()
        try:
            wm = WhisperModel(model_name, device="cpu", compute_type=params["compute_type"],
                              cpu_threads=threads, local_files_only=True)
        except Exception as exc:  # noqa: BLE001
            raise StudioError(f"modelo '{model_name}' indisponível localmente. "
                              f"Rode `studio models pull {model_name}`. ({exc})") from exc
        load_s = time.monotonic() - t_load

        t0 = time.monotonic()
        kwargs = dict(
            language=job.language,
            beam_size=params["beam_size"],
            vad_filter=params["vad_filter"],
            vad_parameters={"min_silence_duration_ms": params["vad_min_silence_ms"]},
            word_timestamps=params["word_timestamps"],
            condition_on_previous_text=params["condition_on_previous_text"],
        )
        if batch_size > 0:
            from faster_whisper import BatchedInferencePipeline

            seg_iter, info = BatchedInferencePipeline(model=wm).transcribe(
                str(audio_in), batch_size=batch_size, **kwargs)
        else:
            seg_iter, info = wm.transcribe(str(audio_in), **kwargs)
        segments: list[Segment] = []
        with log.open("a", encoding="utf-8") as lf:
            lf.write(f"# {step} model={model_name} threads={threads} load={load_s:.1f}s\n")
            for i, s in enumerate(seg_iter):
                words = [Word(start_ms=seconds_to_ms(w.start) + offset, end_ms=seconds_to_ms(w.end) + offset,
                              text=w.word.strip(), prob=round(w.probability, 3)) for w in (s.words or [])]
                segments.append(Segment(
                    id=i, start_ms=seconds_to_ms(s.start) + offset, end_ms=seconds_to_ms(s.end) + offset,
                    text=s.text.strip(), avg_logprob=round(s.avg_logprob, 3),
                    no_speech_prob=round(s.no_speech_prob, 3), words=words))
                elapsed = time.monotonic() - t0
                lf.write(f"{ms_to_clock(seconds_to_ms(s.end) + offset)} seg={i} elapsed={elapsed:.0f}s\n")
                lf.flush()
        wall = time.monotonic() - t0
        mark_suspects(segments)

        audio_ms = seconds_to_ms(info.duration)
        tr = Transcript(
            engine=f"faster-whisper {tools['faster-whisper']}", model=model_name, language=info.language,
            language_probability=round(info.language_probability, 3), source_sha256=job_source_hash(project),
            range_ms=(start_ms, end_ms) if partial else None, duration_ms=audio_ms,
            params=params, segments=segments)
        write_json(out, tr)
        derived = _write_derivatives(out, tr)
        if partial:
            audio_in.unlink(missing_ok=True)

        rtf = wall / max(audio_ms / 1000, 0.001)
        n_words = sum(len(s.words) for s in segments)
        n_suspect = sum(s.suspect for s in segments)
        ctx["outputs"] = [project.rel(out)] + [project.rel(p) for p in derived]
        ctx["notes"] = (f"audio={audio_ms / 1000:.0f}s wall={wall:.0f}s load={load_s:.0f}s rtf={rtf:.2f} "
                        f"segments={len(segments)} words={n_words} suspect={n_suspect}")

    if not partial and job.status in ("created", "ingested"):
        job.status = "transcribed"
        project.save_job(job)
    return {"project": slug, "cached": False, "output": project.rel(out), "notes": ctx["notes"],
            "params_hash": sha256_json(params)[:12]}


def transcript_derive(slug: str) -> dict:
    """Reaplica a heurística de suspeitos e regenera srt/txt/hyperframes a partir dos JSON existentes.

    Barato (sem modelo). Use após mudar regras de derivação.
    """
    from studio.project import read_model

    project = Project(slug).require()
    files = [project.path("analysis", "transcript.json")]
    files += sorted(project.path("analysis", "bench").glob("transcript_*.json"))
    done = []
    for f in files:
        if not f.exists() or f.name.endswith(".hyperframes.json"):
            continue
        tr = read_model(f, Transcript)
        n = mark_suspects(tr.segments)
        write_json(f, tr)
        _write_derivatives(f, tr)
        done.append({"file": project.rel(f), "segments": len(tr.segments), "suspect": n})
    return {"project": slug, "rederived": done}


def _norm_words(tr: Transcript) -> list[str]:
    import re

    words = []
    for seg in tr.segments:
        if seg.suspect:
            continue
        for w in re.findall(r"\w+", seg.text.lower()):
            words.append(w)
    return words


def bench_compare(slug: str, reference: str | None = None) -> dict:
    """Compara transcrições de analysis/bench/ contra uma referência (concordância de palavras).

    Não é WER contra verdade humana: mede o quanto cada modelo concorda com o de referência.
    """
    from difflib import SequenceMatcher

    from studio.project import read_model

    project = Project(slug).require()
    bench = project.path("analysis", "bench")
    files = sorted(bench.glob("transcript_*.json"))
    files = [f for f in files if not f.name.endswith(".hyperframes.json")]
    if not files:
        raise StudioError("nenhum benchmark em analysis/bench/")
    ref_file = next((f for f in files if reference and reference in f.name), files[0])
    ref_words = _norm_words(read_model(ref_file, Transcript))
    steps = project.manifest().steps
    rows = []
    for f in files:
        tr = read_model(f, Transcript)
        words = _norm_words(tr)
        agree = SequenceMatcher(None, ref_words, words, autojunk=False).ratio()
        step = steps.get("transcribe:" + f.stem.removeprefix("transcript_"))
        rows.append({
            "file": f.name,
            "model": tr.model,
            "beam": tr.params.get("beam_size"),
            "batch": tr.params.get("batch_size", 0),
            "words": len(words),
            "agreement_vs_ref": round(agree, 3),
            "notes": step.notes if step else None,
            "peak_rss_mb": step.peak_rss_mb if step else None,
        })
    return {"reference": ref_file.name, "results": rows}


def job_source_hash(project: Project) -> str:
    from studio.ingest import source_hash

    if not project.job().source:  # brief-to-video: a "fonte" é a narração gerada
        return file_hash(project.path("analysis", "audio_16k.wav"))
    return source_hash(project, project.source_path())
