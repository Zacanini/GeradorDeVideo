"""Receitas executáveis sobre o motor Sets; parâmetros tipados e galeria técnica local."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, StrictInt, ValidationError, model_validator

from studio.project import StudioError


class Common(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)
    titulo: str = Field("", max_length=44)


class Archive(Common):
    roi: tuple[float, float, float, float] = (0.25, 0.25, 0.5, 0.5)
    rotulo: str = Field("Detalhe em evidência", max_length=38)

    @model_validator(mode="after")
    def rect(self):
        x, y, w, h = self.roi
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 or y + h > 1:
            raise ValueError("roi deve caber na mídia: [x,y,largura,altura] em 0..1")
        return self


class Flow(Common):
    particulas: StrictInt = Field(32, ge=8, le=96)
    seed: StrictInt = Field(11, ge=1, le=100000)
    nome_a: str = Field("Corrente A", max_length=20)
    nome_b: str = Field("Corrente B", max_length=20)


class Compare(Common):
    amortecimento_a: float = Field(0.7, ge=0.2, le=8)
    amortecimento_b: float = Field(3.0, ge=0.2, le=8)
    rotulo_a: str = Field("Menos amortecimento", max_length=25)
    rotulo_b: str = Field("Mais amortecimento", max_length=25)


class Scale(Common):
    detalhe: str = Field("Dentes em contato", max_length=32)


class Experiment(Common):
    quantidade: float = Field(0.65, ge=0.1, le=1)


class Transition(Common):
    origem: str = Field("Visão do percurso", max_length=30)
    destino: str = Field("Modelo da confluência", max_length=30)


PARAMS = {"motion-acervo": Archive, "motion-fluxo": Flow, "motion-comparacao": Compare,
          "motion-escala": Scale, "motion-experimento": Experiment, "motion-transicao": Transition}


def validate_params(name: str, params: dict, media: str | None = None) -> dict:
    try:
        out = PARAMS[name].model_validate(params).model_dump()
        if name == "motion-acervo" and not media:
            raise ValueError("motion-acervo exige visual.file com mídia local e origem registrada")
        return out
    except (KeyError, ValueError, ValidationError) as exc:
        raise StudioError(f"parâmetros de {name} inválidos: {exc}") from exc


def validate_events(name: str, events: list) -> None:
    actions = [e.do for e in events]
    if len(actions) != len(set(actions)):
        raise StudioError(f"{name}: ações repetidas não são suportadas na versão 1; divida em cenas")
    if name == "motion-experimento":
        required = ["preparar", "pegar", "transportar", "verter", "concluir"]
        if actions != required:
            raise StudioError("motion-experimento exige preparar → pegar → transportar → verter → concluir, nessa ordem")


def examples(media: str) -> list[dict]:
    """Exemplos reconstruíveis, sem narração nova ou alegações factuais."""
    actions = {
        "motion-acervo": [("selecionar", 700), ("aproximar", 1600)],
        "motion-fluxo": [("avancar", 400), ("trocar", 1800)],
        "motion-comparacao": [("testar", 700)],
        "motion-escala": [("girar", 300), ("destacar", 1300)],
        "motion-experimento": [("preparar", 200), ("pegar", 1400), ("transportar", 2200), ("verter", 4300), ("concluir", 6200)],
        "motion-transicao": [("transformar", 1600)],
    }
    out = []
    for name, acts in actions.items():
        spec = {"name": name, "camera": "static", "params": {},
                "events": [{"do": act, "offset_ms": ms} for act, ms in acts]}
        if name == "motion-escala":
            spec["camera_moves"] = [{"offset_ms": 1900, "duration_ms": 1000, "focus": [998, 480], "zoom": 1.35}]
        out.append({"id": name, "narration": "", "visual": {"kind": "set", "set": spec,
                    **({"file": media} if name == "motion-acervo" else {})}, "mood": "curious"})
    return out


def _key(payload: dict) -> str:
    from pathlib import Path
    from studio.hashing import sha256_file, sha256_json
    from studio.render import TEMPLATES

    files = [*sorted((TEMPLATES / "shared").rglob("*")), TEMPLATES / "explainer-v1/index.html",
             TEMPLATES / "documentary-v1/index.html", Path(__file__), Path(__file__).with_name("sets.py"),
             Path(__file__).with_name("contracts.py"), Path(__file__).with_name("brief.py"),
             Path(__file__).with_name("sfx.py")]
    return sha256_json({"data": payload, "code": {str(p): sha256_file(p) for p in files if p.is_file()}})[:20]


def _sheet(paths, dest, labels, wide=False):
    import cv2
    import numpy as np

    width, height, cols = (384, 216, 3) if wide else (270, 480, 3)
    tiles = []
    for p, label in zip(paths, labels):
        src = cv2.imread(str(p))
        if src is None:
            raise StudioError(f"quadro indisponível: {p}")
        img = np.vstack([np.full((24, width, 3), (20, 25, 30), np.uint8), cv2.resize(src, (width, height))])
        cv2.putText(img, label, (8, 17), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 240, 170), 1, cv2.LINE_AA)
        tiles.append(img)
    while len(tiles) % cols:
        tiles.append(np.zeros((height+24, width, 3), np.uint8))
    cv2.imwrite(str(dest), np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0, len(tiles), cols)]))


def _capture(comp, at_ms, dest, fmt):
    import subprocess
    from studio.brief import SEEK_JS
    from studio.finish import _chrome

    probe = comp / "_probes" / "snapshot.html"
    probe.parent.mkdir(exist_ok=True)
    if not probe.exists():
        html = (comp / "index.html").read_text("utf-8").replace("<head>", '<head><base href="../">')
        probe.write_text(html.replace("</body>", SEEK_JS + "</body>"), "utf-8")
    w, h = (1920, 1080) if fmt == "wide" else (1080, 1920)
    subprocess.run([_chrome(), "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
                    f"--window-size={w},{h}", "--virtual-time-budget=1200", f"--screenshot={dest}",
                    probe.as_uri() + f"#t={at_ms/1000:.3f}"], capture_output=True, check=True, timeout=45)
    if not dest.exists():
        raise StudioError("captura da receita não produziu imagem")


def _export_evidence(video, out, samples, fmt, log) -> dict:
    """Evidência extraída do arquivo codificado, não apenas da composição HTML."""
    from studio.media import ffprobe_json, run_ffmpeg
    from studio.project import SCRATCH

    shots = SCRATCH / "motion" / out.name / "export" / video.stem
    shots.mkdir(parents=True, exist_ok=True)
    paths, labels = [], []
    for label, at_ms in samples:
        snap = shots / f"{at_ms}.png"
        run_ffmpeg(["-ss", f"{at_ms//1000}.{at_ms%1000:03d}", "-i", str(video), "-frames:v", "1", str(snap)], log)
        paths.append(snap); labels.append(f"{label} {at_ms}ms")
    sheet = out / f"{video.stem}-export.png"
    _sheet(paths, sheet, labels, fmt == "wide")
    info = ffprobe_json(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if audio is None:
        raise StudioError(f"demonstração sem áudio: {video}")
    return {"sheet": str(sheet), "samples_ms": [t for _, t in samples],
            "width": v["width"], "height": v["height"], "fps": v["r_frame_rate"],
            "duration_ms": round(float(info["format"]["duration"])*1000), "audio": audio["codec_name"]}


def _phrase_window(narration: str, transcript: dict, timing: dict) -> tuple[int, int, list[dict]]:
    """Alinha a frase completa; bordas estimadas da cena podem cortar fonemas/palavras."""
    from studio.sets import _norm

    nearby = [w for s in transcript["segments"] for w in s["words"]
              if timing["start_ms"]-3000 <= w["start_ms"] <= timing["start_ms"]+timing["dur_ms"]+3000]
    target = _norm(narration).split()
    tokens = [_norm(w["text"]) for w in nearby]
    matches = [i for i in range(len(tokens)-len(target)+1) if tokens[i:i+len(target)] == target]
    if len(matches) != 1:
        raise StudioError("comparação: frase não alinhada unicamente; confira marcas antes de cortar a voz")
    selected = nearby[matches[0]:matches[0]+len(target)]
    start = max(0, selected[0]["start_ms"]-80)
    end = selected[-1]["end_ms"]+120
    return start, end-start, [{**w, "start_ms": w["start_ms"]-start, "end_ms": w["end_ms"]-start} for w in selected]


def gallery(render: bool = False, fmt: str = "vertical", fps: int = 15, workers: int = 2) -> dict:
    """Galeria técnica isolada. Cache por código, parâmetros e mídia; sem tocar nos projetos existentes."""
    import json
    import time
    from pathlib import Path
    from studio import brief, sets, sfx
    from studio.contracts import Script
    from studio.hashing import sha256_file
    from studio.media import run_ffmpeg
    from studio.project import Project, SCRATCH, WORKSPACE, write_json
    from studio.render import prepare_composition, hyperframes_render

    started = time.monotonic()
    root = WORKSPACE / ".data/auditorias/motion-parte2"
    root.mkdir(parents=True, exist_ok=True)
    image = WORKSPACE / "projects/curiosidades-encontro-aguas/assets/media/encontro.jpg"
    if not image.exists():
        import cv2
        import numpy as np
        image = root / "fixture.png"
        if not image.exists():
            img = np.full((600, 900, 3), (210, 225, 228), np.uint8)
            cv2.rectangle(img, (300, 100), (600, 500), (170, 100, 50), -1)
            cv2.imwrite(str(image), img)
            write_json(Path(str(image) + ".license.json"), {"license": "original", "source": "fixture técnica gerada pelo estúdio"})
    script = Script.model_validate({"project": "motion-gallery", "title": "Receitas de motion — demonstração técnica",
        "format": fmt, "channel": "ciencia", "guide": True, "caption_style": "none", "scenes": examples(image.relative_to(WORKSPACE).as_posix())})
    sets.check(script)
    key = _key({"script": script.model_dump(), "media": sha256_file(image),
                "license": sha256_file(Path(str(image)+".license.json")), "fps": fps, "workers": workers})
    out = root / key
    out.mkdir(exist_ok=True)
    manifest = out / f"{fmt}.json"
    previous = json.loads(manifest.read_text("utf-8")) if manifest.exists() else None
    valid_image = (out / f"{fmt}-quadros.png").exists()
    valid_video = (previous and previous.get("video_sha256") and (out / f"{fmt}.mp4").exists()
                   and sha256_file(out / f"{fmt}.mp4") == previous["video_sha256"]
                   and (out / f"{fmt}-remoto.mp4").exists() and (out / f"{fmt}-export.png").exists())
    if previous and valid_image and (not render or valid_video):
        return {**previous, "cache": True, "consulta_s": round(time.monotonic()-started, 3)}
    comp = SCRATCH / "motion" / key / fmt
    if not (comp / "video-data.js").exists():
        comp = prepare_composition("documentary-v1" if fmt == "wide" else brief.TEMPLATE, comp)
        project = Project("motion-gallery")
        timeline = [{"id": s.id, "start_ms": i*7000, "dur_ms": 7000} for i, s in enumerate(script.scenes)]
        data = brief.video_data(project, script, timeline, [], comp, {})
        data.update(finale=[], last_word=None, selo=None, offset=0)
        brief.write_comp(comp, data)
        if fmt == "wide":
            # O pipeline wide normal faz mux por segmento; a galeria é um harness isolado.
            html = comp / "index.html"
            html.write_text(html.read_text("utf-8").replace('<div id="backs"',
                '<audio id="motion-effects" src="assets/audio.m4a" data-start="0" data-duration="42" data-track-index="20" data-volume="1"></audio><div id="backs"'), "utf-8")
        log = out / f"{fmt}.log"
        silence = comp / "assets/silence.wav"
        run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "42", str(silence)], log)
        events = [event for sc, t in zip(script.scenes, timeline) for event in sets.sfx_events(sc, t, [])]
        mixed = comp / "assets/effects.wav"
        sfx.mix(silence, events, -20, mixed, log)
        run_ffmpeg(["-i", str(mixed), "-af", "alimiter=limit=0.89", "-c:a", "aac", str(comp / "assets/audio.m4a")], log)
        write_json(out / "script.json", script)
        write_json(out / "edit_plan.json", {"kind": "technical-gallery", "rebuild": "studio motion demo", "key": key,
                                           "scenes": timeline, "audio_events_ms": events})
    shots = SCRATCH / "motion" / key / "shots"
    shots.mkdir(exist_ok=True)
    paths, labels = [], []
    for i, sc in enumerate(script.scenes):
        path = shots / f"{fmt}-{i}.png"
        if not path.exists():
            _capture(comp, i*7000+4200, path, fmt)
        paths.append(path)
        labels.append(sc.id.removeprefix("motion-"))
    _sheet(paths, out / f"{fmt}-quadros.png", labels, fmt == "wide")
    report = {"key": key, "format": fmt, "fps": fps, "workers": workers, "cache": False,
              "quadros": str((out / f"{fmt}-quadros.png").relative_to(WORKSPACE)),
              "composition": str(comp), "sem_narracao": True, "receitas": len(script.scenes), "duration_ms": 42000}
    if render:
        video = out / f"{fmt}.mp4"
        report["render_s"] = round(hyperframes_render(comp, video, out / f"{fmt}.log", "draft", workers, str(fps)), 3)
        small = out / f"{fmt}-remoto.mp4"
        scale = "854:480" if fmt == "wide" else "480:854"
        run_ffmpeg(["-i", str(video), "-vf", f"scale={scale}", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "25", "-c:a", "aac", "-movflags", "+faststart", str(small)], out / f"{fmt}.log")
        report["video"] = str(small.relative_to(WORKSPACE))
        report["video_sha256"] = sha256_file(video)
        samples = [(sc.id.removeprefix("motion-"), i*7000+t) for i, sc in enumerate(script.scenes)
                   for t in (1000, 2800, 5400)]
        report["export"] = _export_evidence(video, out, samples, fmt, out / f"{fmt}.log")
        peak = Path("/sys/fs/cgroup/memory.peak")
        report["pico_container_sessao_mb"] = round(int(peak.read_text())/1048576, 1) if peak.exists() else None
    report["elapsed_s"] = round(time.monotonic()-started, 3)
    write_json(manifest, report)
    return report


def comparison(slug: str = "curiosidades-encontro-aguas", scene_id: str = "correntes", fps: int = 15,
               workers: int = 2, render: bool = False) -> dict:
    """Reconstrói o componente anterior e o novo com a MESMA voz já existente."""
    import json
    import shutil
    import time
    from studio import brief
    from studio.hashing import sha256_file
    from studio.media import run_ffmpeg
    from studio.project import Project, SCRATCH, WORKSPACE, write_json
    from studio.render import prepare_composition, hyperframes_render

    source = Project(slug).require()
    original = brief.load_script(source)
    scene = next((s for s in original.scenes if s.id == scene_id), None)
    if not scene:
        raise StudioError(f"cena inexistente: {scene_id}")
    if scene.visual.kind != "set" or scene.visual.set.name != "confluencia-rio":
        raise StudioError("a comparação v1 exige cena confluencia-rio; não adapta outros assuntos automaticamente")
    narration = brief._narration(source)
    if not narration:
        raise StudioError("comparação exige narração existente; não gera voz nova")
    timing = next((t for t in narration["scenes"] if t["id"] == scene_id), None)
    if not timing:
        raise StudioError("cena não encontrada na narração existente")
    voice = source.path("analysis", "narration.wav")
    tr = json.loads(source.path("analysis", "transcript.json").read_text("utf-8"))
    start, duration, words = _phrase_window(scene.narration, tr, timing)
    changed = scene.model_copy(deep=True)
    from studio.contracts import Visual
    changed.visual = Visual.model_validate({"kind": "set", "set": {
        "name": "motion-fluxo", "camera": "static", "params": {"nome_a": "Negro", "nome_b": "Solimões"},
        "events": [{"do": "avancar", "at": "correntes"}, {"do": "trocar", "at": "turbulência"}]}})
    key = _key({"source": original.model_dump(), "changed": changed.model_dump(), "scene": scene_id,
                "voice": sha256_file(voice), "words": words, "timing": timing,
                "start_ms": start, "duration_ms": duration, "fps": fps, "workers": workers})
    out = WORKSPACE / ".data/auditorias/motion-parte2" / key
    out.mkdir(parents=True, exist_ok=True)
    manifest = out / "comparacao.json"
    if manifest.exists():
        prev = json.loads(manifest.read_text("utf-8"))
        if (out / "comparacao-quadros.png").exists() and (not render or (prev.get("renderizado") and
                (out / "antes-depois-remoto.mp4").exists() and all((out / f"{v}.mp4").exists() and
                (out / f"{v}-export.png").exists() and sha256_file(out / f"{v}.mp4") == prev["sha256"][v]
                for v in ("antes", "depois")))):
            return {**prev, "cache": True}
    work = SCRATCH / "motion" / key
    project = Project("motion-comparison")
    project.root = work / "project"
    project.path("analysis").mkdir(parents=True, exist_ok=True)
    log = out / "comparacao.log"
    # Voz por hash independente do código visual: reaproveitar em sucessivas correções de imagem.
    cached_voice = SCRATCH / "motion/audio" / f"{sha256_file(voice)[:16]}-{start}-{duration}.wav"
    cached_voice.parent.mkdir(parents=True, exist_ok=True)
    if not cached_voice.exists():
        ms = lambda value: f"{value//1000}.{value%1000:03d}"
        run_ffmpeg(["-ss", ms(start), "-i", str(voice), "-t", ms(duration), str(cached_voice)], log)
    cached_audio = cached_voice.with_suffix(".m4a")
    if not cached_audio.exists():
        run_ffmpeg(["-i", str(cached_voice), "-c:a", "aac", str(cached_audio)], log)
    if not project.path("analysis", "narration.wav").exists():
        shutil.copy2(cached_voice, project.path("analysis", "narration.wav"))
    rows, frames, labels = [], [], []
    for label, sc in [("antes", scene), ("depois", changed)]:
        script = original.model_copy(deep=True)
        script.project, script.scenes, script.format = "motion-comparison", [sc], "vertical"
        comp = prepare_composition(brief.TEMPLATE, work / label) if not (work / label / "video-data.js").exists() else work / label
        (comp / "assets").mkdir(exist_ok=True)
        if not (comp / "assets/audio.m4a").exists():
            shutil.copy2(cached_audio, comp / "assets/audio.m4a")
        tl = [{"id": sc.id, "start_ms": 0, "dur_ms": duration}]
        if not (comp / "video-data.js").exists():
            data = brief.video_data(project, script, tl, words, comp, {})
            data.update(finale=[], last_word=None, selo=None)
            brief.write_comp(comp, data)
            write_json(out / f"{label}-script.json", script)
        for at in (min(1800, duration-300), duration//2, duration-600):
            snap = work / f"{label}-{at}.png"
            if not snap.exists():
                _capture(comp, at, snap, "vertical")
            frames.append(snap); labels.append(f"{label} {at}ms")
        if render:
            elapsed = hyperframes_render(comp, out / f"{label}.mp4", log, "draft", workers, str(fps))
            rows.append({"versao": label, "render_s": round(elapsed, 3)})
    _sheet(frames, out / "comparacao-quadros.png", labels)
    report = {"key": key, "source": slug, "scene": scene_id, "duration_ms": duration, "fps": fps,
              "workers": workers, "mesma_voz": True, "voz_sha256": sha256_file(cached_voice),
              "renderizado": render, "cache": False, "tempos": rows,
              "nota": "Reconstrução dos componentes anterior/novo; não sobrescreve o final nem gera narração.",
              "quadros": str((out / "comparacao-quadros.png").relative_to(WORKSPACE))}
    if render:
        report["export"] = {v: _export_evidence(out / f"{v}.mp4", out,
            [(v, t) for t in (1000, duration//2, duration-600)], "vertical", log) for v in ("antes", "depois")}
        report["sha256"] = {v: sha256_file(out / f"{v}.mp4") for v in ("antes", "depois")}
        dest = out / "antes-depois-remoto.mp4"
        run_ffmpeg(["-i", str(out / "antes.mp4"), "-i", str(out / "depois.mp4"), "-filter_complex",
                    "[0:v]scale=480:854[a];[1:v]scale=480:854[b];[a][b]hstack=inputs=2[v]",
                    "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "25", "-c:a", "aac",
                    "-movflags", "+faststart", str(dest)], log)
        report["video"] = str(dest.relative_to(WORKSPACE))
    write_json(out / "edit_plan.json", {"kind": "motion-comparison", "source": slug, "scene": scene_id,
                                        "start_ms": start, "duration_ms": duration, "key": key, "words": words})
    write_json(manifest, report)
    return report
