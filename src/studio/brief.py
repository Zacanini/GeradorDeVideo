"""brief-to-video (Fase 3): roteiro por cenas -> storyboard -> narração local -> vídeo animado.

O agente pesquisa e escreve `plan/script.json` (contrato `Script`), com fontes rastreáveis.
Os comandos aqui são determinísticos:

- `studio brief <slug> --title ...`  cria o projeto (sem vídeo de origem).
- `studio storyboard <slug>`          um quadro por cena (tempos estimados ou da narração) -> aprovação.
- `studio narrate <slug>`             Kokoro-82M (pt-br) por cena, com cache; tempos das palavras pelo Whisper.
- `studio produce <slug>`             mixa, compõe (template explainer-v1), renderiza, QC e créditos.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import unicodedata
import wave
from pathlib import Path
from types import SimpleNamespace

from studio.captions import STYLE_GROUPING, group_words
from studio.contracts import Job, Retention, Script, Transcript
from studio.hashing import sha256_file, sha256_json
from studio.media import ffprobe_json, run_ffmpeg, tool_version
from studio.project import (SUBDIRS, Project, StudioError, cache_key, file_hash, read_model, record_step,
                            step_is_fresh, write_json)
from studio.render import TEMPLATES, hyperframes_render, prepare_composition

TEMPLATE = "explainer-v1"
W, H, FPS = 1080, 1920, 30
KOKORO_DIR = Path(os.environ.get("STUDIO_KOKORO_DIR", "/opt/models/kokoro"))
LEAD_MS = 300      # silêncio antes da 1ª fala
TAIL_MS = 700      # respiro no fim do vídeo
WORDS_PER_S = 2.6  # estimativa de fala para o storyboard antes da narração


# ── projeto ───────────────────────────────────────────────────────────────────
EMBALAGEM_AVISO = ("embalagem antes do roteiro: defina título-contraste, cartão e grande pergunta "
                   "(--cartao \"3 PAÍSES|CONTRA 1\" --pergunta \"...\", ou `retention` no plan/script.json)")


def packaging(cartao: str = "", pergunta: str = "") -> Retention:
    """Cartão de conflito (linhas separadas por `|`, até 2) e grande pergunta -> `retention` do roteiro."""
    lines = [x.strip() for x in cartao.split("|") if x.strip()]
    if len(lines) > 2:
        raise StudioError("--cartao: no máximo 2 linhas (separe com |), ex.: \"3 PAÍSES|CONTRA 1\"")
    from studio.channels import CARD_WORDS

    if sum(len(x.split()) for x in lines) > CARD_WORDS:
        raise StudioError(f"--cartao: até {CARD_WORDS} palavras no total (o conflito tem que caber no quadro 0)")
    return Retention(hook_card=lines, big_question=pergunta.strip())


def brief_new(slug: str, title: str, language: str = "pt", notes: str = "", canal: str = "", cartao: str = "",
              pergunta: str = "") -> dict:
    project = Project(slug)
    if project.exists():
        raise StudioError(f"projeto '{slug}' já existe")
    ret = packaging(cartao, pergunta)
    if canal:
        from studio import channels

        channels.get(canal)   # canal precisa existir
        notes = (notes + " | " if notes else "") + f"canal: {canal}"
    for d in SUBDIRS:
        project.path(d).mkdir(parents=True, exist_ok=True)
    project.path("assets", "media").mkdir(parents=True, exist_ok=True)
    job = Job(id=slug, mode="brief-to-video", language=language, source="", rights="confirmed",
              notes=(notes + " | " if notes else "") + f"brief: {title}")
    project.save_job(job)
    has_pack = bool(ret.hook_card or ret.big_question)
    if has_pack:   # esqueleto do roteiro com a embalagem: o agente completa (cenas etc.) sem apagar `retention`
        skel = {"project": slug, "title": title, **({"channel": canal} if canal else {}),
                "retention": ret.model_dump(exclude_defaults=True), "scenes": []}
        write_json(project.path("plan", "script.json"), skel)
    nxt = "escreva plan/script.json (schema contracts/script.schema.json) e rode `studio storyboard`"
    if canal:
        nxt = (f"leia a persona com `studio canais show {canal}` (moldes de gancho e cta_recompensa); escreva "
               f"plan/script.json com \"channel\": \"{canal}\" (schema contracts/script.schema.json), declare os papéis "
               "de retenção nas cenas (skill engajamento-shorts) e rode `studio storyboard`")
    else:
        nxt += "; vídeo do zero precisa de canal (`studio canais list`, campo \"channel\")"
    if has_pack:
        nxt = "plan/script.json já tem o esqueleto com `retention`: complete as cenas sem apagar esse bloco; " + nxt
    out = {"project": slug, "path": f"projects/{slug}", "canal": canal or None,
           "retention": ret.model_dump(include={"hook_card", "big_question"}), "next": nxt}
    avisos = []
    if not ret.hook_card or not ret.big_question:
        avisos.append(EMBALAGEM_AVISO + (f"; moldes do canal em `studio canais show {canal}`" if canal else ""))
    if avisos:
        out["avisos"] = avisos
    return out


def load_script(project: Project) -> Script:
    path = project.path("plan", "script.json")
    if not path.exists():
        raise StudioError("plan/script.json ausente: o agente escreve o roteiro por cenas")
    script = read_model(path, Script)
    if script.channel:   # Universo Palito: padrões da persona onde o roteiro não definiu
        from studio import channels

        channels.apply(script)
    ids = [s.id for s in script.scenes]
    if len(ids) != len(set(ids)):
        raise StudioError("ids de cena duplicados")
    known = {s.id for s in script.sources}
    missing = sorted({sid for sc in script.scenes for sid in sc.sources if sid not in known})
    if missing:
        raise StudioError(f"fontes citadas sem cadastro em `sources`: {', '.join(missing)}")
    if script.format == "vertical":
        bad = sorted({sc.visual.kind for sc in script.scenes if sc.visual.kind in WIDE_KINDS})
        if bad:
            raise StudioError(f"tipos só disponíveis no formato wide: {', '.join(bad)} (use \"format\": \"wide\")")
    if any(sc.visual.kind == "set" for sc in script.scenes):   # cenários desenhados
        from studio import sets

        sets.check(script)
    if script.format == "map":
        from studio.mapform import check

        check(script)
    elif any(sc.visual.kind == "geo" for sc in script.scenes):   # mapa como módulo dentro de wide/vertical
        if script.format == "stage":
            raise StudioError("cenas geo não cabem no formato stage")
        for sc in script.scenes:
            g = sc.visual.geo
            if sc.visual.kind != "geo" or g is None:
                continue
            for ref in [*g.look, *g.pins, *g.route, *g.link, *([g.card_at] if g.card_at else [])]:
                if not ref.startswith("@") and ref not in script.places:
                    raise StudioError(f"cena {sc.id}: lugar '{ref}' não está em `places`")
    return script


# ── narração ──────────────────────────────────────────────────────────────────
def _voice_key(text: str, voice: str, speed: float, mood: str = "neutral", last: bool = False,
               tone: float = 0.0) -> str:
    from studio.prosody import VERSION
    k = {"t": text, "v": voice, "s": speed, "m": "kokoro-v1.0", "mood": mood, "last": last, "pv": VERSION}
    if tone:
        k["tone"] = tone
    from studio.prosody import falado
    if falado(text) != text:   # só cenas com palavra do dicionário de pronúncia regravam
        k["fala"] = falado(text)
    return sha256_json(k)[:12]


def _wav_ms(path: Path) -> int:
    with wave.open(str(path), "rb") as w:
        return round(w.getnframes() * 1000 / w.getframerate())


def tts_scene(text: str, voice: str, speed: float, out: Path, mood: str = "neutral", last: bool = False,
              tone: float = 0.0) -> None:
    import soundfile as sf
    from kokoro_onnx import Kokoro

    model, voices = KOKORO_DIR / "kokoro-v1.0.onnx", KOKORO_DIR / "voices-v1.0.bin"
    if not model.exists() or not voices.exists():
        raise StudioError(f"Kokoro ausente em {KOKORO_DIR} (reconstrua a imagem)")
    kokoro = _KOKORO.get("k")
    if kokoro is None:
        kokoro = _KOKORO["k"] = Kokoro(str(model), str(voices))
    from studio.prosody import synth
    samples, sr = synth(kokoro, text, voice, speed, mood, last, tone)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), samples, sr, subtype="PCM_16")


_KOKORO: dict = {}
SILENT_MS = 1200  # cena sem fala (ex.: cartão de capítulo): silêncio + hold_ms


def silence(out: Path, ms: int, sr: int = 24000) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(bytes(2 * (sr * ms // 1000)))


def _norm(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def item_cues(words: list[dict], start_ms: int, end_ms: int, items: list[str]) -> list[float | None]:
    """Instante (s) em que cada item começa a ser falado: 1ª palavra significativa do item, em ordem."""
    scene = [w for w in words if start_ms <= w["start_ms"] < end_ms]
    cues, pos = [], 0
    for it in items:
        keys = [_norm(x) for x in it.split() if len(_norm(x)) >= 4][:3]
        hit = None
        for i in range(pos, len(scene)):
            if keys and _norm(scene[i]["text"]) in keys:
                hit = i
                break
        if hit is None:
            cues.append(None)
        else:
            cues.append(scene[hit]["start_ms"] / 1000)
            pos = hit + 1
    return cues


def word_cue(words: list[dict], start_ms: int, end_ms: int, word: str, after_ms: int | None = None) -> float | None:
    """Instante (s) em que `word` (1ª palavra do trecho, qualquer tamanho) é falada na cena, a partir de `after_ms`."""
    keys = [_norm(x) for x in word.split() if _norm(x)]
    if not keys or not words:
        return None
    # o Whisper às vezes marca a 1ª palavra da cena um pouco antes do início do áudio dela
    lo = max(start_ms - 300, after_ms or start_ms - 300)
    for i, w in enumerate(words):
        if lo <= w["start_ms"] < end_ms and _norm(w["text"]) == keys[0]:
            if all(i + j < len(words) and _norm(words[i + j]["text"]) == k for j, k in enumerate(keys)):
                return w["start_ms"] / 1000
    for w in words:   # tolerância: prefixo ("Newton," / "Newtons")
        if lo <= w["start_ms"] < end_ms and _norm(w["text"]).startswith(keys[0]) and len(keys[0]) >= 3:
            return w["start_ms"] / 1000
    return None


def shot_times(v, t: dict, words: list[dict]) -> list[tuple[float, float]]:
    """(início, duração) em s absolutos de cada foto de uma cena image com `shots`: a foto entra ~0,25 s antes da
    palavra `at` (o corte antecipa a fala, como na edição de documentário); sem `at`, divide o tempo que sobra."""
    t0, t1 = t["start_ms"] / 1000, (t["start_ms"] + t["dur_ms"]) / 1000
    n = len(v.shots)
    starts: list[float | None] = [t0] + [None] * (n - 1)
    after = t["start_ms"]
    for j in range(1, n):
        c = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], v.shots[j].at, after) if v.shots[j].at else None
        if c is not None:
            starts[j] = max(t0 + 0.6, c - 0.25)
            after = round(c * 1000) + 1
    for j in range(1, n):   # sem palavra: interpola entre os vizinhos conhecidos
        if starts[j] is None:
            k = next((m for m in range(j + 1, n) if starts[m] is not None), None)
            nxt = starts[k] if k is not None else t1
            gaps = (k if k is not None else n) - (j - 1)
            starts[j] = starts[j - 1] + (nxt - starts[j - 1]) / gaps
    for j in range(1, n):
        starts[j] = max(starts[j], starts[j - 1] + 0.7)
    ends = starts[1:] + [t1]
    return [(round(a, 4), round(max(0.4, b - a), 4)) for a, b in zip(starts, ends)]


def say_times(sc, t: dict, words: list[dict]) -> list[float]:
    """Instante (s absolutos) de cada `say` da cena: quando a palavra é falada (sem palavra: início + 0,3 s)."""
    out, after = [], t["start_ms"]
    for s in sc.say:
        c = word_cue(words, t["start_ms"], t["start_ms"] + t["dur_ms"], s.at, after)
        if c is None:
            c = t["start_ms"] / 1000 + 0.3 + 0.9 * len(out)
        else:
            after = round(c * 1000) + 1
        out.append(round(c, 4))
    return out


def narrate(slug: str, force: bool = False) -> dict:
    project = Project(slug).require()
    script = load_script(project)
    t0 = time.monotonic()
    log = project.log_path("narrate")
    vdir = project.path("assets", "voice")
    parts, made, reused = [], 0, 0
    spoken = [sc for sc in script.scenes if sc.narration.strip()]
    for sc in script.scenes:
        last = bool(spoken) and sc is spoken[-1]
        out = vdir / f"{sc.id}_{_voice_key(sc.narration, script.voice, script.speed, sc.mood, last, script.intonation)}.wav"
        if force or not out.exists():
            if sc.narration.strip():
                tts_scene(sc.narration, script.voice, script.speed, out, sc.mood, last, script.intonation)
            else:
                silence(out, SILENT_MS)
            made += 1
        else:
            reused += 1
        parts.append((sc, out))
    for old in vdir.glob("*.wav"):  # versões antigas de cenas reescritas
        if old not in {p for _, p in parts}:
            old.unlink()

    # emenda: silêncio inicial + (fala + respiro) por cena + cauda; tempos de cena em ms inteiros
    timeline, cur = [], 0
    inputs, graph = [], []
    for i, (sc, wav) in enumerate(parts):
        lead = LEAD_MS if i == 0 else 0
        voice_ms = _wav_ms(wav)
        tail = sc.hold_ms + (TAIL_MS if i == len(parts) - 1 else 0)
        dur = lead + voice_ms + tail
        timeline.append({"id": sc.id, "start_ms": cur, "dur_ms": dur, "voice_ms": voice_ms, "voice_at_ms": cur + lead})
        inputs += ["-i", str(wav)]
        graph.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={lead}:all=1,"
                     f"apad=pad_dur={tail / 1000:.3f}[a{i}]")
        cur += dur
    full = project.path("analysis", "narration.wav")
    run_ffmpeg([*inputs, "-filter_complex", ";".join(graph) + ";" + "".join(f"[a{i}]" for i in range(len(parts)))
                + f"concat=n={len(parts)}:v=0:a=1[o]", "-map", "[o]", "-ar", "48000", "-ac", "2", str(full)], log)
    run_ffmpeg(["-i", str(full), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
                str(project.path("analysis", "audio_16k.wav"))], log)

    # tempos das palavras: Whisper na narração limpa (rápido e preciso em voz sintética)
    from studio.transcribe import transcribe

    tr_res = transcribe(slug)
    tr = read_model(project.path("analysis", "transcript.json"), Transcript)
    words = [{"text": w.text, "start_ms": w.start_ms, "end_ms": w.end_ms}
             for s in tr.segments for w in s.words if w.text.strip()]
    data = {"voice": script.voice, "speed": script.speed, "duration_ms": cur, "scenes": timeline, "words": words}
    write_json(project.path("plan", "narration.json"), data)
    return {"project": slug, "scenes": len(parts), "tts_new": made, "tts_cached": reused,
            "duration_s": round(cur / 1000, 1), "words": len(words), "transcribe_cached": tr_res.get("cached"),
            "seconds": round(time.monotonic() - t0, 1),
            "per_scene_s": {t["id"]: round(t["dur_ms"] / 1000, 1) for t in timeline}}


# ── composição ────────────────────────────────────────────────────────────────
def estimate_timeline(script: Script) -> list[dict]:
    out, cur = [], 0
    for i, sc in enumerate(script.scenes):
        voice = round(len(sc.narration.split()) / WORDS_PER_S / script.speed * 1000)
        dur = (LEAD_MS if i == 0 else 0) + max(voice, 1500) + sc.hold_ms
        out.append({"id": sc.id, "start_ms": cur, "dur_ms": dur})
        cur += dur
    return out


def _media(project: Project, rel: str, comp: Path) -> str:
    from studio.finish import licensed_file

    path = licensed_file(rel)
    name = f"{path.stem}-{sha256_file(path)[:16]}{path.suffix}"
    dst = comp / "assets" / "media" / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dst)
    return f"assets/media/{name}"


def _ambient(comp: Path, rel: str) -> str:
    """Fundo da cena de foto: a própria foto reduzida a 36x64 (9:16, recorte central). Ampliada na tela ela fica
    naturalmente desfocada, sem `filter: blur` (caro no render por software). Devolve o caminho na composição."""
    import cv2

    src = comp / rel
    out = src.with_name(src.stem + "-amb.jpg")
    if not out.exists():
        img = cv2.imread(str(src), cv2.IMREAD_COLOR)
        if img is None:
            return rel
        h, w = img.shape[:2]
        tw = min(w, int(h * 9 / 16))
        th = min(h, int(w * 16 / 9))
        x0, y0 = (w - tw) // 2, (h - th) // 2
        small = cv2.resize(img[y0:y0 + th, x0:x0 + tw], (36, 64), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out), cv2.GaussianBlur(small, (5, 5), 0), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return str(Path(rel).with_name(out.name)).replace("\\", "/")


def cta_box(script, timeline: list[dict], words: list[dict]) -> dict | None:
    """Chamada para ação encenada no fechamento (`Script.cta_box`): tipo, texto e instante (s) em que a caixa entra."""
    if not script.cta_box or not timeline:
        return None
    if script.cta_box == "comentario" and not script.cta_text.strip():
        raise StudioError("cta_box 'comentario' precisa de `cta_text` (a palavra-chave que o espectador comenta)")
    last = timeline[-1]
    a, b = last["start_ms"], last["start_ms"] + last["dur_ms"]
    t = word_cue(words, a, b, script.cta_at) if script.cta_at and words else None
    return {"kind": script.cta_box, "text": script.cta_text.strip().upper(),
            "t": round(t if t is not None else a / 1000 + 0.8, 3), "end": round(b / 1000, 3)}


def _transition_base(prev, sc) -> str:
    if prev is None:
        return ""
    a, b = prev.visual.kind, sc.visual.kind
    if (a == "set") != (b == "set") and "geo" not in (a, b):
        return "whip"
    if b == "stat" or any(x.style in ("big", "date") for x in sc.say):
        return "halftone"
    return "slide"


def transitions(script) -> list[str]:
    """Passagem de cada cena no vertical (etapa 3, a partir das referências de edição): chicote quando muda de
    mundo (cenário desenhado <-> foto/texto), meio-tom na cor de destaque quando a cena revela (número grande,
    ênfase), deslize no resto. O meio-tom não se repete nas duas passagens seguintes (vira deslize): efeito
    repetido deixa de ser efeito. O som segue a mesma lista (`sfx.events`)."""
    out: list[str] = []
    for i, sc in enumerate(script.scenes):
        k = _transition_base(script.scenes[i - 1] if i else None, sc)
        if k == "halftone" and "halftone" in out[-2:]:
            k = "slide"
        out.append(k)
    return out


MOTIONS = ("in", "left", "out", "right")
TRANSITIONS = ("fade", "zoom", "fade", "zoom", "flash")  # entrada das cenas de imagem/mapa, em rodízio
WIDE_KINDS = {"chapter", "timeline", "chart", "map"}


def _license(rel: str) -> dict:
    from studio.finish import WORKSPACE

    p = WORKSPACE / (rel + ".license.json")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _auto_credit(rel: str) -> str:
    lic = _license(rel)
    from studio.images import tidy_author

    author = tidy_author(str(lic.get("author", "")))
    if not author:
        return ""
    return (author[:60] + ("…" if len(author) > 60 else "")) + (f" · {lic['license']}" if lic.get("license") else "")


def _aspect(path: Path) -> float:
    import cv2

    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise StudioError(f"imagem ilegível: {path.name}")
    return round(img.shape[1] / img.shape[0], 4)


def map_points(v) -> list[dict]:
    """Pontos em fração da imagem; lat/lon -> x/y por projeção equirretangular sobre `bbox`."""
    out = []
    for p in v.points:
        if p.lat is not None and p.lon is not None:
            lon0, lat0, lon1, lat1 = v.bbox
            x, y = (p.lon - lon0) / (lon1 - lon0), (lat1 - p.lat) / (lat1 - lat0)
        else:
            x, y = p.x, p.y
        out.append({"label": p.label, "x": round(min(1, max(0, x)), 4), "y": round(min(1, max(0, y)), 4)})
    return out


def scene_item(project: Project, script: Script, i: int, t: dict, words: list[dict], comp: Path,
               counters: dict, t_shift: float = 0.0) -> dict:
    """Uma cena para o template. `t_shift` (s) converte tempos absolutos em locais (render por segmento)."""
    sc = script.scenes[i]
    v = sc.visual
    start = t["start_ms"] / 1000 - t_shift
    item = {"id": sc.id, "kind": v.kind, "start": round(start, 4), "dur": t["dur_ms"] / 1000,
            "heading": v.heading, "text": v.text, "items": v.items, "items_right": v.items_right,
            "left": v.left, "right": v.right, "value": v.value, "decimals": v.decimals, "prefix": v.prefix,
            "suffix": v.suffix, "author": v.author, "credit": v.credit, "dates": v.dates, "values": v.values,
            "layout": v.layout, "focus": list(v.focus) if v.focus else None, "route": v.route,
            "tr": transitions(script)[i]}
    if i == 0 and script.hook and v.kind == "title":
        item["kicker"] = script.hook
    if v.kind == "chapter":
        counters["chapter"] = counters.get("chapter", 0) + 1
        item["chapter_n"] = counters["chapter"]
    if v.kind in ("image", "map"):
        rel = v.shots[0].file if v.kind == "image" and v.layout == "full" and v.shots else v.file
        if not rel:
            raise StudioError(f"cena {sc.id}: visual {v.kind} sem `file`")
        item["image"] = _media(project, rel, comp)
        if not v.credit:
            item["credit"] = _auto_credit(rel)
    if sc.say:
        item["say"] = [{"text": s.text, "style": s.style, "hold": s.hold, "t": round(c - t_shift, 4)}
                       for s, c in zip(sc.say, say_times(sc, t, words))]
    if v.kind == "image":
        item["amb"] = _ambient(comp, item["image"])
        n = counters.get("image", 0)
        counters["image"] = n + 1
        item["motion"] = MOTIONS[n % len(MOTIONS)] if v.motion == "auto" else v.motion
        if v.shots and v.layout == "full":   # fotos sincronizadas com a palavra falada
            item["shots"] = []
            for j, (sh, (a, d)) in enumerate(zip(v.shots, shot_times(v, t, words))):
                m = sh.motion if sh.motion != "auto" else (item["motion"] if j == 0 else MOTIONS[(n + j) % len(MOTIONS)])
                img = item["image"] if j == 0 else _media(project, sh.file, comp)
                item["shots"].append({"image": img, "amb": _ambient(comp, img),
                                      "start": round(a - t_shift, 4), "dur": d, "motion": m,
                                      "focus": list(sh.focus) if sh.focus else (item["focus"] if j == 0 else None),
                                      "credit": (v.credit or _auto_credit(sh.file)) if j == 0 else _auto_credit(sh.file),
                                      "heading": sh.heading or (v.heading if j == 0 else ""),
                                      "points": [{"label": p.label, "x": p.x if p.x is not None else 0.5,
                                                  "y": p.y if p.y is not None else 0.2} for p in sh.points]})
            item["heading"] = ""   # cada foto tem o seu título
        elif v.images and v.layout == "full":
            files = [v.file, *v.images]
            k = len(files)
            step = t["dur_ms"] / k
            item["shots"] = []
            for j, f in enumerate(files):
                m = item["motion"] if j == 0 else MOTIONS[(n + j) % len(MOTIONS)]
                img = item["image"] if j == 0 else _media(project, f, comp)
                item["shots"].append({"image": img, "amb": _ambient(comp, img),
                                      "start": round(start + j * step / 1000, 4), "dur": round(step / 1000, 4),
                                      "motion": m, "focus": item["focus"] if j == 0 else None,
                                      "credit": (v.credit or _auto_credit(f)) if j == 0 else _auto_credit(f)})
    if v.kind == "set":
        from studio.sets import scene_set

        item["set"] = scene_set(sc, t, words, t_shift)
        if v.file:
            item["set"]["media"] = _media(project, v.file, comp)
            item["set"]["credit"] = v.credit or _auto_credit(v.file)
            from studio.finish import licensed_file

            item["set"]["media_aspect"] = _aspect(licensed_file(v.file))
    if (v.kind == "image" and v.layout == "full") or v.kind in ("map", "geo", "set"):
        b = counters.get("bleed", 0)
        counters["bleed"] = b + 1
        item["trans"] = TRANSITIONS[b % len(TRANSITIONS)]
    if v.kind == "map":
        from studio.finish import licensed_file

        item["aspect"] = _aspect(licensed_file(v.file))
        item["points"] = map_points(v)
    if v.kind == "image" and v.points:   # rótulos de nome (x/y na tela)
        item["points"] = [{"label": p.label, "x": p.x if p.x is not None else 0.5, "y": p.y if p.y is not None else 0.3}
                          for p in v.points]
    seq = {"bullets": v.items, "compare": v.items + v.items_right, "timeline": v.items, "chart": v.items,
           "map": [p.label for p in v.points], "image": [p.label for p in v.points]}.get(v.kind)
    if words and seq:
        cues = item_cues(words, t["start_ms"], t["start_ms"] + t["dur_ms"], seq)
        item["cues"] = [None if c is None else round(c - t_shift, 4) for c in cues]
    return item


def video_data(project: Project, script: Script, timeline: list[dict], words: list[dict], comp: Path,
               brand: dict) -> dict:
    by_id = {t["id"]: t for t in timeline}
    counters: dict = {}
    scenes = [scene_item(project, script, i, by_id[sc.id], words, comp, counters) for i, sc in enumerate(script.scenes)]
    from studio.mapform import script_spelling

    shown = script_spelling(script, timeline, words) if words else []   # legenda com a grafia do roteiro
    groups = group_words(shown, *STYLE_GROUPING[script.caption_style]) if shown else []
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    from studio.mapform import finale_words

    data = {"duration": total / 1000, "style": script.caption_style, "brand": brand, "scenes": scenes,
            "groups": groups, "title": script.title, "guide": script.guide, "outro": script.outro, "look": script.look,
            "finale": finale_words(script, timeline, shown) if shown else [],
            "cta_box": cta_box(script, timeline, words)}
    from studio.mapform import selo_data

    data["selo"] = selo_data(script, timeline, shown)
    if script.guide:  # apresentador: ações por cena, boca, clima e a última palavra (despedida)
        from studio.mapform import speech_data
        from studio.stageform import resolve_beats

        for item, sc in zip(scenes, script.scenes):
            item["beats"] = resolve_beats(sc, by_id[sc.id], words)
        data.update(speech_data(project, script, timeline, words))
        data["last_word"] = round(words[-1]["start_ms"] / 1000, 3) if words else None
    return data


def write_comp(comp: Path, data: dict) -> None:
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("__DURATION__", f"{data['duration']:.3f}"),
                     encoding="utf-8")
    (comp / "video-data.js").write_text("window.__VIDEO__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                        encoding="utf-8")


def _brand(name: str | None) -> dict:
    from studio.draft import load_brand_full

    return {k: v for k, v in load_brand_full(name).items() if isinstance(v, str)}


def _narration(project: Project) -> dict | None:
    p = project.path("plan", "narration.json")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def stale_narration(project: Project, script: Script) -> list[str]:
    """Cenas cuja fala atual não foi narrada. O `narrate` grava um wav por texto/voz/clima
    (`assets/voice/<id>_<chave>.wav`) e apaga os antigos: se a frase mudou depois, o wav esperado não existe.
    Sem isso, mudar só o texto de uma cena (mesmos ids) deixava o vídeo com o áudio velho, sem aviso."""
    if not _narration(project):
        return []
    vdir = project.path("assets", "voice")
    spoken = [sc for sc in script.scenes if sc.narration.strip()]
    stale = []
    for sc in script.scenes:
        if not sc.narration.strip():
            continue
        last = sc is spoken[-1]
        key = _voice_key(sc.narration, script.voice, script.speed, sc.mood, last, script.intonation)
        if not (vdir / f"{sc.id}_{key}.wav").exists():
            stale.append(sc.id)
    return stale


# ── storyboard ────────────────────────────────────────────────────────────────
SEEK_JS = """
<script>
(function () {
  var t = parseFloat((location.hash.match(/t=([\\d.]+)/) || [0, 0])[1]);
  var go = function () { var tl = window.__timelines && window.__timelines.main; if (tl) { tl.seek(0, false); tl.seek(t, false); } };
  go();
  // imagens/texturas que decodificam depois (bandeiras, globo): busca de novo quando todas estiverem prontas
  var br = window.__hf && window.__hf.buildReady;
  if (br) Promise.all(Object.keys(br).map(function (k) { return br[k]; })).then(go, go);
})();
</script>
"""


def storyboard(slug: str, chapter: int | None = None) -> dict:
    """Storyboard + conferência da sincronia fala × visual (quando já há narração)."""
    res = _storyboard(slug, chapter)
    sc_ = load_script(Project(slug).require())
    res["canal"] = sc_.channel or "ALERTA: vídeo do zero sem canal (campo \"channel\"; `studio canais list`)"
    if sc_.channel:
        from studio.channels import check as persona_check

        res["persona_alertas"] = persona_check(sc_)
    try:
        from studio.sync import sync

        sy = sync(slug)
        res["sync"] = {"report": sy["report"], "alertas": sy["alertas"]}
    except StudioError:
        pass
    return res


def _storyboard(slug: str, chapter: int | None = None) -> dict:
    """Um quadro por cena (no ponto em que tudo já entrou), lado a lado em `previews/storyboard*.png`."""
    from studio.finish import _chrome, probe_layout, safe_zone_report

    project = Project(slug).require()
    script = load_script(project)
    nar = _narration(project)
    current = nar and [s["id"] for s in nar["scenes"]] == [s.id for s in script.scenes]
    timeline = nar["scenes"] if current else estimate_timeline(script)
    words = nar["words"] if current else []
    if script.format == "stage":
        from studio.stageform import storyboard_stage

        return storyboard_stage(project, script, timeline, words, "narração" if current else "estimado")
    if script.format == "map":
        from studio.mapform import storyboard_map

        return storyboard_map(project, script, timeline, words, "narração" if current else "estimado")
    if script.format == "wide":
        from studio.longform import storyboard_wide

        return storyboard_wide(project, script, timeline, words, _brand(script.brand),
                               "narração" if current else "estimado", chapter)
    comp = prepare_composition(TEMPLATE, project.scratch("storyboard", "composition"))
    data = video_data(project, script, timeline, words, comp, _brand(script.brand))
    write_comp(comp, data)
    from studio.longform import pacing
    from studio.mapform import embed_geo, layout_check

    log = project.log_path("storyboard")
    embed_geo(project, script, list(range(len(script.scenes))), timeline, words, comp, 0.0, (W, H), 6,
              log, still=True)
    problems = layout_check(comp, log)
    try:
        safe_zones = safe_zone_report(probe_layout(comp, log))
    except StudioError as exc:
        safe_zones = {"ok": False, "error": str(exc)}
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("</body>", SEEK_JS + "</body>"), encoding="utf-8")
    shots = []
    sdir = project.scratch("storyboard", "shots")
    shutil.rmtree(sdir, ignore_errors=True)
    sdir.mkdir(parents=True)
    for i, t in enumerate(timeline):
        at = (t["start_ms"] + max(t["dur_ms"] * 0.8, t["dur_ms"] - 450)) / 1000
        out = sdir / f"s{i:02d}.png"
        cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
               "--window-size=1080,1920", "--virtual-time-budget=3000", f"--screenshot={out}",
               index.as_uri() + f"#t={at:.2f}"]
        subprocess.run(cmd, capture_output=True, timeout=120, check=False)
        if not out.exists():
            raise StudioError(f"storyboard: falhou o quadro da cena {t['id']}")
        shots.append(out)
    per_row = 4
    args, labels = [], []
    for i, s in enumerate(shots):
        args += ["-i", str(s)]
        labels.append(f"[{i}:v]scale=270:480,setsar=1[s{i}]")
    pad = (-len(shots)) % per_row
    for j in range(pad):
        args += ["-f", "lavfi", "-i", "color=c=black:s=270x480:d=1"]
        labels.append(f"[{len(shots) + j}:v]setsar=1[s{len(shots) + j}]")
    n = len(shots) + pad
    rows = []
    for r in range(n // per_row):
        rows.append("".join(f"[s{r * per_row + c}]" for c in range(per_row)) + f"hstack=inputs={per_row}[r{r}]")
    final = (";".join(rows) + ";" + "".join(f"[r{r}]" for r in range(len(rows))) + f"vstack=inputs={len(rows)}[o]"
             if len(rows) > 1 else rows[0].replace("[r0]", "[o]"))
    out = project.path("previews", "storyboard.png")
    run_ffmpeg([*args, "-filter_complex", ";".join(labels) + ";" + final, "-map", "[o]", "-frames:v", "1", str(out)], log)
    return {"project": slug, "storyboard": project.rel(out), "timing": "narração" if current else "estimado",
            "layout_problems": problems, "safe_zones": safe_zones, "pacing": pacing(script, timeline, words=words),
            "duration_s": round((timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]) / 1000, 1),
            "scenes": [{"id": t["id"], "s": round(t["dur_ms"] / 1000, 1)} for t in timeline]}


# ── produção ──────────────────────────────────────────────────────────────────
def script_media(script: Script) -> list[str]:
    """Arquivos de mídia usados pelas cenas e pela trilha, sem repetição."""
    files = []
    for sc in script.scenes:
        visual = sc.visual
        if visual.kind == "image" and visual.layout == "full" and visual.shots:
            files.extend(shot.file for shot in visual.shots)
        elif visual.file:
            files.append(visual.file)
            if visual.kind == "image" and visual.layout == "full":
                files.extend(visual.images)
        if visual.kind == "geo" and visual.geo.card:
            files.append(visual.geo.card)
    if script.music:
        files.append(script.music)
    files.extend(c.file for c in getattr(script, "music_cues", []))
    return list(dict.fromkeys(files))


def credits_text(script: Script) -> str:
    from studio.finish import WORKSPACE

    lines = [f"{script.title}", "", "Narração: voz sintética (Kokoro-82M, Apache-2.0), "
             f"voz {script.voice}. Conteúdo com voz gerada por IA.", ""]
    if script.sources:
        lines.append("Fontes:")
        for s in script.sources:
            lines.append(f"- [{s.id}] {s.title}" + (f" — {s.publisher}" if s.publisher else "")
                         + (f" — {s.url}" if s.url else "") + (f" (acesso {s.accessed})" if s.accessed else ""))
        lines.append("")
    media = script_media(script)
    if media:
        lines.append("Mídia:")
        for rel in media:
            lic = json.loads((WORKSPACE / (rel + ".license.json")).read_text(encoding="utf-8"))
            lines.append(f"- {Path(rel).name}: " + (f"{lic['author']} — " if lic.get("author") else "")
                         + f"{lic.get('license')}" + (f" — {lic['source']}" if lic.get("source") else ""))
    return "\n".join(lines) + "\n"


def produce(slug: str, quality: str = "standard", workers: int = 4, force: bool = False, preview: bool = False) -> dict:
    from studio.draft import _loudness, build_audio
    from studio.finish import probe_layout, safe_zone_report

    project = Project(slug).require()
    script = load_script(project)
    nar = _narration(project)
    if not nar or [s["id"] for s in nar["scenes"]] != [s.id for s in script.scenes]:
        raise StudioError("narração ausente ou desatualizada: rode `studio narrate` depois de mudar cenas")
    stale = stale_narration(project, script)
    if stale:
        raise StudioError(f"narração desatualizada nas cenas {', '.join(stale)}: o texto mudou depois do último "
                          "`studio narrate`; rode-o antes (só as cenas mudadas são refeitas)")
    if script.format == "stage":
        from studio.stageform import produce_stage

        return produce_stage(project, script, nar, quality, workers, force)
    if script.format == "map":
        from studio.mapform import produce_map

        return produce_map(project, script, nar, quality, workers, force, preview)
    if script.format == "wide":
        from studio.longform import produce_wide

        return produce_wide(project, script, nar, quality, workers, force, preview)
    from studio.mapform import embed_geo, layout_check

    step, fps = ("preview", 15) if preview else ("produce", FPS)
    if preview:
        quality = "draft"
    folder = "previews" if preview else "output"
    stem = f"{slug}_previa" if preview else slug
    out = project.path(folder, f"{stem}.mp4")
    qc_path = project.path("qc_preview.json" if preview else "qc.json")
    narration = project.path("analysis", "narration.wav")
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (TEMPLATE, "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    inputs = {project.rel(narration): file_hash(narration),
              "plan/script.json": file_hash(project.path("plan", "script.json")),
              "plan/narration.json": file_hash(project.path("plan", "narration.json"))}
    from studio.finish import WORKSPACE
    for media in script_media(script):
        for rel in (media, media + ".license.json"):
            p = WORKSPACE / rel
            inputs[rel] = sha256_file(p) if p.is_file() else "missing"
    from studio import sfx

    brand = _brand(script.brand)
    params = {"template": TEMPLATE, "template_hash": template_hash, "quality": quality, "fps": fps, "v": 2,
              "brand": brand, "guide": script.guide,
              "sfx": sha256_file(Path(sfx.__file__)) if script.sfx or (script.guide and script.guide_sfx) else None}
    tools = {"ffmpeg": tool_version("ffmpeg"), "hyperframes": os.environ.get("HYPERFRAMES_VERSION", "?")}
    key = cache_key(inputs, params, tools)
    if not force and step_is_fresh(project, step, key):
        qc = json.loads(qc_path.read_text(encoding="utf-8"))
        return {"project": slug, "cached": True, "output": project.rel(out), "qc_ok": qc["ok"]}

    log = project.log_path(step)
    log.unlink(missing_ok=True)
    with record_step(project, step, key, inputs, params, tools) as ctx:
        t0 = time.monotonic()
        work = project.scratch(step)
        comp = prepare_composition(TEMPLATE, work / "composition")
        (comp / "assets").mkdir(exist_ok=True)
        mix = SimpleNamespace(audio_cleanup="off", music_duck="leve", music=script.music, music_db=script.music_db,
                              loudness_target_lufs=script.loudness_target_lufs, true_peak_dbtp=script.true_peak_dbtp)
        data = video_data(project, script, nar["scenes"], nar["words"], comp, brand)
        write_comp(comp, data)

        _, geo_evs = embed_geo(project, script, list(range(len(script.scenes))), nar["scenes"], nar["words"], comp,
                               0.0, (W, H), workers, log)   # mapas dinâmicos como módulo
        mix.music_swell_at = data["finale"][0]["s"] if data["finale"] else None   # trilha sobe no fechamento
        voice, sfx_info = narration, None
        if (script.guide and script.guide_sfx) or script.sfx:
            try:
                gevs = sfx.guide_events(comp, log, (W, H)) if script.guide and script.guide_sfx else []
            except StudioError:
                gevs = []
            video_evs = []
            if script.sfx:
                video_evs = geo_evs + [event for sc, t in zip(script.scenes, nar["scenes"])
                                       for event in sfx.speech_events(sc, t, nar["words"], script.guide)]
            evs = sfx.merge(video_evs, gevs, script.sfx_db, script.guide_sfx_db)
            if evs:
                voice = work / "voice_sfx.wav"
                sfx_info = sfx.mix(narration, evs, script.sfx_db, voice, log)
        audio_info = build_audio(mix, voice, 0, nar["duration_ms"], comp / "assets" / "audio.m4a", log)
        layout = {}
        try:
            layout = safe_zone_report(probe_layout(comp, log))
        except StudioError as exc:
            layout = {"ok": False, "error": str(exc)}
        problems = layout_check(comp, log)
        tmp = work / "render.mp4"
        tmp.unlink(missing_ok=True)
        t_render = hyperframes_render(comp, tmp, log, quality, workers, fps=str(fps))
        shutil.move(tmp, out)
        credits = project.path(folder, "creditos_previa.txt" if preview else "creditos.txt")
        credits.write_text(credits_text(script), encoding="utf-8")
        from studio.captions import write_srt

        write_srt(out.with_suffix(".srt"), data["groups"])

        probe = ffprobe_json(out)
        v = next((s for s in probe["streams"] if s.get("codec_type") == "video"), {})
        got_ms = round(float(probe["format"]["duration"]) * 1000)
        loud = _loudness(out, log)
        unsourced = [sc.id for sc in script.scenes if sc.visual.kind in ("stat", "quote") and not sc.sources]
        checks = {
            "resolution_1080x1920": (int(v.get("width", 0)), int(v.get("height", 0))) == (W, H),
            "duration_matches_narration": abs(got_ms - nar["duration_ms"]) <= 200,
            "video_h264_yuv420p": v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
            "loudness_near_target": abs(loud["integrated_lufs"] - script.loudness_target_lufs) <= 1.5,
            "true_peak_ok": loud["true_peak_dbtp"] <= script.true_peak_dbtp + 0.5,
            "text_in_safe_zones": layout.get("ok", False),
            "layout_ok": not problems,
            "facts_have_sources": not unsourced,
        }
        from studio.draft import _contact_sheet

        contact = project.path(folder, f"{stem}_contact.png")
        _contact_sheet(out, contact, got_ms, log, work)
        qc = {"project": slug, "ok": all(checks.values()), "checks": checks, "duration_ms": got_ms,
              "loudness": loud, "audio": audio_info, "sfx": sfx_info, "layout": layout, "layout_problems": problems,
              "unsourced_scenes": unsourced,
              "render_seconds": round(t_render, 1), "total_seconds": round(time.monotonic() - t0, 1),
              "contact_sheet": project.rel(contact), "credits": project.rel(credits),
              "size_mb": round(out.stat().st_size / 1024**2, 2)}
        write_json(qc_path, qc)
        ctx["outputs"] = [project.rel(p) for p in (out, out.with_suffix(".srt"), qc_path, credits, contact)]
        ctx["notes"] = f"dur={got_ms / 1000:.1f}s render={t_render:.0f}s qc={'OK' if qc['ok'] else 'FALHOU'}"
    return {"project": slug, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
            "failed_checks": [k for k, ok in checks.items() if not ok], "notes": ctx["notes"],
            "layout_problems": problems[:8], "credits": project.rel(credits)}
