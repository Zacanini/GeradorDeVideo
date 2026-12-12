"""Formato longo 16:9 (`"format": "wide"` no script.json), template documentary-v1.

Um vídeo de 10 min tem ~100 cenas; renderizar tudo numa composição só deixa o Chrome lento e qualquer ajuste
obriga a refazer o vídeo inteiro. Aqui o vídeo é dividido em SEGMENTOS (um por capítulo, mais a abertura antes
do 1º capítulo), cada um renderizado sem áudio e guardado em cache pelo hash do que ele mostra. Mudou um capítulo:
só ele é refeito. No fim os segmentos são emendados (cópia, sem reencode) e a narração mixada entra por cima.

Fronteiras de segmento caem em quadros inteiros (30 fps), então a soma dos segmentos bate com o áudio sem deriva.
"""

from __future__ import annotations

import html as _html
import json
import re
import shutil
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

from studio.captions import WIDE_GROUPING, group_words
from studio.contracts import Script
from studio.hashing import sha256_file, sha256_json
from studio.media import ffprobe_json, run_ffmpeg, tool_version
from studio.project import Project, StudioError, cache_key, file_hash, record_step, step_is_fresh, write_json
from studio.render import TEMPLATES, hyperframes_render, prepare_composition

TEMPLATE = "documentary-v1"
W, H, FPS = 1920, 1080, 30


# ── segmentos ─────────────────────────────────────────────────────────────────
def _seg_idx(script: Script, seg: dict) -> list[int]:
    ids = set(seg["ids"])
    return [i for i, sc in enumerate(script.scenes) if sc.id in ids]


def music_bed(project, script: Script, timeline: list[dict], total_ms: int, log) -> str | None:
    """`music_cues`: monta UMA trilha contínua com a música de cada trecho (cada faixa igualada a −20 LUFS,
    entra em fusão de 2 s na cena do cue). Devolve o caminho relativo (com .license.json) ou None."""
    if not script.music_cues:
        return script.music
    from studio.finish import WORKSPACE, integrated_lufs, licensed_file
    from studio.media import run_ffmpeg

    start = {sc.id: t["start_ms"] for sc, t in zip(script.scenes, timeline)}
    parts = ([(0, script.music)] if script.music and start[script.music_cues[0].scene] > 0 else [])
    parts += [(start[c.scene], c.file) for c in script.music_cues]
    args, graph, labels, lic = [], [], [], []
    for i, (t0, rel) in enumerate(parts):
        path = licensed_file(rel)
        t1 = parts[i + 1][0] if i + 1 < len(parts) else total_ms
        dur = (t1 - t0) / 1000
        gain = -20.0 - integrated_lufs(path, min(dur, 120.0), log)
        args += ["-stream_loop", "-1", "-i", str(path)]
        fin = 0.6 if i == 0 else 2.0
        graph.append(f"[{i}:a]atrim=0:{dur + 2:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
                     f"aformat=channel_layouts=stereo,volume={gain:.2f}dB,afade=t=in:d={fin},"
                     f"afade=t=out:st={dur:.3f}:d=2,adelay={max(0, t0 - (1000 if i else 0))}:all=1[m{i}]")
        labels.append(f"[m{i}]")
        meta = json.loads((WORKSPACE / (rel + ".license.json")).read_text(encoding="utf-8"))
        lic.append(f"{meta.get('title') or Path(rel).stem} — {meta.get('author', '')} ({meta.get('license')})")
    graph.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
                                   f"atrim=0:{total_ms / 1000 + 2:.3f}[o]")
    out = project.path("assets", "audio", "trilha-trechos.wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([*args, "-filter_complex", ";".join(graph), "-map", "[o]", "-c:a", "pcm_s16le", str(out)], log)
    Path(str(out) + ".license.json").write_text(json.dumps(
        {"license": "trilhas combinadas: " + "; ".join(lic), "source": "music_cues do roteiro (studio)",
         "author": "Kevin MacLeod (incompetech.com)"}, ensure_ascii=False), encoding="utf-8")
    return out.resolve().relative_to(WORKSPACE.resolve()).as_posix()   # relativo ao repositório (licensed_file)


def segments(script: Script, timeline: list[dict]) -> list[dict]:
    """Abertura (cenas antes do 1º capítulo) + um segmento por capítulo, com limites em quadros inteiros."""
    segs: list[dict] = []
    n = 0
    for sc, t in zip(script.scenes, timeline):
        if sc.visual.kind == "chapter" or not segs:
            chap = None
            if sc.visual.kind == "chapter":
                n += 1
                chap = {"n": n, "title": sc.visual.heading}
            segs.append({"chapter": chap, "ids": [], "start_ms": t["start_ms"]})
        segs[-1]["ids"].append(sc.id)
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    for i, s in enumerate(segs):
        s["end_ms"] = segs[i + 1]["start_ms"] if i + 1 < len(segs) else total
        s["f0"] = round(s["start_ms"] * FPS / 1000)
        s["frames"] = round(s["end_ms"] * FPS / 1000) - s["f0"]
        s["index"] = i
    return segs


def segment_data(project: Project, script: Script, seg: dict, timeline: list[dict], words: list[dict],
                 comp: Path, brand: dict, total_ms: int, speech: dict | None = None) -> dict:
    from studio.brief import scene_item

    shift = seg["f0"] / FPS                      # s absolutos -> s locais do segmento
    ids = set(seg["ids"])
    idx = [i for i, sc in enumerate(script.scenes) if sc.id in ids]
    by_id = {t["id"]: t for t in timeline}
    before = script.scenes[:idx[0]]
    counters = {"chapter": (seg["chapter"]["n"] - 1) if seg["chapter"] else 0,
                "image": sum(1 for sc in before if sc.visual.kind == "image"),
                "bleed": sum(1 for sc in before if _bleed(sc.visual))}
    scenes = [scene_item(project, script, i, by_id[script.scenes[i].id], words, comp, counters, shift) for i in idx]
    for a, b in zip(scenes, scenes[1:]):
        a["next_bleed"] = (b["kind"] == "image" and b["layout"] != "card") or b["kind"] == "map"
    backs = backdrops(project, script, idx, scenes, comp) if script.backdrops == "auto" else []
    shift_ms = seg["f0"] * 1000 / FPS
    groups = []
    if words and script.caption_style != "none":
        from studio.mapform import script_spelling

        shown = script_spelling(script, timeline, words)   # legenda com a grafia do roteiro (não a do Whisper)
        for g in group_words(shown, *WIDE_GROUPING[script.caption_style]):
            if seg["start_ms"] <= g["start_ms"] < seg["end_ms"]:
                groups.append({"start_ms": round(g["start_ms"] - shift_ms),
                               "end_ms": round(min(g["end_ms"], seg["end_ms"]) - shift_ms),
                               "words": [{"text": w["text"], "start_ms": round(w["start_ms"] - shift_ms),
                                          "end_ms": round(w["end_ms"] - shift_ms)} for w in g["words"]]})
    data = {"duration": round(seg["frames"] / FPS, 6), "offset": round(shift, 6), "total": total_ms / 1000,
            "style": script.caption_style, "brand": brand, "chapter": seg["chapter"], "scenes": scenes, "backs": backs,
            "groups": groups, "title": script.title, "guide": script.guide, "look": script.look}
    sp = speech or {}
    fin = (sp.get("finale") or []) if seg["index"] == sp.get("last_seg") else []   # fechamento: só no último segmento
    data["finale"] = [{**w, "s": round(w["s"] - shift, 3), "e": round(w["e"] - shift, 3)} for w in fin]
    data["outro"] = script.outro
    from studio.retention import retention_data

    data["retention"] = retention_data(script, timeline, words)   # ms absolutos; o template soma `offset`
    if script.guide:  # apresentador: beats, boca e clima em tempo ABSOLUTO (o boneco anda no tempo do vídeo inteiro)
        from studio.mapform import speech_data
        from studio.stageform import resolve_beats

        from studio.mapform import geo_guide_beats

        for item, i in zip(scenes, idx):
            item["beats"] = resolve_beats(script.scenes[i], by_id[script.scenes[i].id], words)
            # cena geo (mapa embutido): guide_action/guide_at viram ação do boneco DESTE vídeo (ADR 046)
            item["beats"] += geo_guide_beats(script.scenes[i], by_id[script.scenes[i].id], words)
        f0, f1 = seg["f0"], seg["f0"] + seg["frames"] + 30
        # boca: só a janela do segmento (+1 s), com zeros antes, para o índice continuar absoluto
        data.update({"mouth": [0] * f0 + sp.get("mouth", [])[f0:f1], "mouth_w": [0.5] * f0 + sp.get("mouth_w", [])[f0:f1],
                     "moods": sp.get("moods", []), "persona": sp.get("persona")})
        last = round(words[-1]["start_ms"] / 1000, 3) if words else None
        data["last_word"] = last if last is not None and seg["start_ms"] <= last * 1000 < seg["end_ms"] else None
    return data


def _speech(project: Project, script: Script, timeline: list[dict], words: list[dict], segs: list[dict]) -> dict | None:
    """Boca/clima do boneco e o fechamento sincronizado (última frase), com o índice do último segmento."""
    if not words:
        return None
    from studio.mapform import finale_words, script_spelling, speech_data

    sp = speech_data(project, script, timeline, words) if script.guide else {}
    sp["finale"] = finale_words(script, timeline, script_spelling(script, timeline, words))
    sp["last_seg"] = segs[-1]["index"]
    return sp


def pacing(script: Script, timeline: list[dict], max_hold_s: float = 6.5, words: list[dict] | None = None) -> dict:
    """Ritmo visual: quantos visuais novos por minuto (cena ou foto extra) e quais ficam parados tempo demais.
    Referência estudada (documentário histórico de canal grande): ~18 cortes/min, plano mediano de 2,6 s."""
    total = sum(t["dur_ms"] for t in timeline) / 1000
    visuals, holds = 0, []
    for sc, t in zip(script.scenes, timeline):
        v, dur = sc.visual, t["dur_ms"] / 1000
        if v.kind == "image" and v.shots:   # fotos na palavra: mede cada uma de verdade
            from studio.brief import shot_times

            spans = [d for _, d in shot_times(v, t, words or [])]
            n, each = len(spans), max(spans)
        else:
            n = 1 + (len(v.images) if v.kind == "image" else 0)
            each = dur / n
        visuals += n + len(sc.say)   # ênfase grande também é troca de visual
        if v.kind == "set":   # cenário: cada ação é um acontecimento novo na tela
            evs = len(v.set.events)
            visuals += evs
            each = dur / (evs + 1)
        if v.kind not in ("chapter", "geo") and each > max_hold_s:   # mapa tem câmera viva: não é plano parado
            holds.append({"scene": sc.id, "kind": v.kind, "hold_s": round(each, 1),
                          "fix": "mais fotos em `images`" if v.kind == "image" else
                          "mais ações no cenário (`set.events`)" if v.kind == "set" else "quebre a fala ou troque por imagem"})
    return {"visuals_per_min": round(visuals / (total / 60), 1) if total else 0, "long_holds": holds}


def _bleed(v) -> bool:
    return (v.kind == "image" and v.layout == "full") or v.kind in ("map", "geo", "set")


def backdrops(project: Project, script: Script, idx: list[int], scenes: list[dict], comp: Path) -> list[dict]:
    """Foto escurecida atrás das cenas de texto: a última foto vista no capítulo (ou a próxima, no início).
    Cenas seguidas com a mesma foto viram uma camada só (sem piscar entre elas)."""
    from studio.brief import MOTIONS, _media

    photos = []  # (posição no segmento, arquivo)
    for j, i in enumerate(idx):
        v = script.scenes[i].visual
        if v.kind == "image":
            photos.append((j, (v.images or [v.file])[-1] if v.layout == "full" else v.file))
    runs: list[dict] = []
    for j, i in enumerate(idx):
        v = script.scenes[i].visual
        if _bleed(v):
            continue
        if v.backdrop == "none":
            f = None
        elif v.backdrop:
            f = v.backdrop
        else:
            prev = [p for p in photos if p[0] < j]
            nxt = [p for p in photos if p[0] > j]
            f = prev[-1][1] if prev else (nxt[0][1] if nxt else None)
        if not f:
            continue
        sc = scenes[j]
        last = runs[-1] if runs else None
        if last and last["file"] == f and abs(last["start"] + last["dur"] - sc["start"]) < 0.05:
            last["dur"] = round(sc["start"] + sc["dur"] - last["start"], 4)
        else:
            runs.append({"file": f, "start": sc["start"], "dur": sc["dur"]})
    for k, r in enumerate(runs):
        r["image"] = _media(project, r.pop("file"), comp)
        r["motion"] = MOTIONS[(k + 1) % len(MOTIONS)]
        r["focus"] = None
    return runs


def _write(comp: Path, data: dict) -> None:
    index = comp / "index.html"
    index.write_text(index.read_text(encoding="utf-8").replace("__DURATION__", f"{data['duration']:.6f}"),
                     encoding="utf-8")
    (comp / "video-data.js").write_text("window.__VIDEO__ = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                        encoding="utf-8")


# ── checagem de layout (texto cabe no quadro e não invade a legenda) ─────────
FIT_JS = r"""
<script>
(function () {
  const out = [];
  const tl = window.__timelines.main, V = window.__VIDEO__;
  const els = document.querySelectorAll("#stage > .scene");
  const r4 = (r) => [r.left, r.top, r.right, r.bottom].map(Math.round);
  V.scenes.forEach((s, i) => {
    const sc = els[i];
    if (!sc) return;
    tl.seek(Math.max(s.start, s.start + s.dur - 0.45), false);
    const bleed = sc.classList.contains("bleed");
    const lim = bleed ? [20, 20, 1900, 895] : [40, 100, 1880, 890];
    const pick = bleed ? sc.querySelectorAll(".lower, .pl, .credit") : sc.querySelectorAll("*");
    for (const el of pick) {
      if (el.classList.contains("wipe") || el.classList.contains("flash") || el.closest(".photo") || el.closest(".card")) continue;
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      if (r.left < lim[0] || r.top < lim[1] || r.right > lim[2] || r.bottom > lim[3]) {
        out.push({ id: s.id, el: String(el.className || el.tagName), box: r4(r), text: (el.textContent || "").slice(0, 40) });
        break;
      }
    }
  });
  const pre = document.createElement("pre");
  pre.id = "__fit"; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>
"""


def fit_check(comp: Path, log: Path) -> list[dict]:
    from studio.finish import _chrome

    probe = comp / "_fit.html"
    probe.write_text((comp / "index.html").read_text(encoding="utf-8").replace("</body>", FIT_JS + "</body>"),
                     encoding="utf-8")
    cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           f"--window-size={W},{H}", "--virtual-time-budget=5000", "--dump-dom", probe.as_uri()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    probe.unlink(missing_ok=True)
    m = re.search(r'<pre id="__fit">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(proc.stderr[-3000:])
        raise StudioError("checagem de layout falhou (ver log)")
    return json.loads(_html.unescape(m.group(1)))


# ── storyboard ────────────────────────────────────────────────────────────────
def _geo_alerts(project: Project, script: Script, rep: dict) -> dict:
    """Alertas das cenas geo (map-v2 embutido) no storyboard do wide: mapa parado > 2,5 s, direção do mapa
    (território em foco sem pintar), bandeiras faltando ou parecidas."""
    from studio.mapform import map_opportunities

    if not any(sc.visual.kind == "geo" for sc in script.scenes) or script.map_engine != "v2":
        return {}
    out: dict = {"mapa_parado": rep.get("mapa_parado", []), "mapa_direcao": map_opportunities(script)}
    if rep.get("bandeiras_parecidas"):
        out["bandeiras_parecidas"] = rep["bandeiras_parecidas"]
    if rep.get("bandeiras_faltando"):
        out["bandeiras_faltando"] = {"itens": rep["bandeiras_faltando"][:12], "corrigir":
            f"$env:STUDIO_NETWORK_MODE='bridge'; .\\studio geo flags {project.slug}  (depois refaça o storyboard)"}
    return out


def storyboard_wide(project: Project, script: Script, timeline: list[dict], words: list[dict], brand: dict,
                    timing: str, chapter: int | None) -> dict:
    from studio.brief import SEEK_JS
    from studio.finish import _chrome

    segs = segments(script, timeline)
    from studio.mapform import speech_data

    speech = _speech(project, script, timeline, words, segs)
    total = timeline[-1]["start_ms"] + timeline[-1]["dur_ms"]
    if chapter is not None:
        segs = [s for s in segs if (s["chapter"] or {}).get("n", 0) == chapter]
        if not segs:
            raise StudioError(f"capítulo {chapter} não existe")
    log = project.log_path("storyboard")
    boards, problems, rshots, efeitos = [], [], [], []
    from studio.retention import cue_moments, cue_shots, retention_data

    todos = cue_moments(retention_data(script, timeline, words))
    geo_rep: dict = {}   # alertas dos mapas embutidos (mesmas regras do formato map)
    for seg in segs:
        comp = prepare_composition(TEMPLATE, project.scratch("storyboard", f"seg{seg['index']:02d}"))
        data = segment_data(project, script, seg, timeline, words, comp, brand, total, speech)
        _write(comp, data)
        from studio.mapform import embed_geo

        embed_geo(project, script, _seg_idx(script, seg), timeline, words, comp, seg["f0"] / FPS, (W, H), 6,
                  log, still=True, report=geo_rep)
        problems += fit_check(comp, log)
        index = comp / "index.html"
        index.write_text(index.read_text(encoding="utf-8").replace("</body>", SEEK_JS + "</body>"), encoding="utf-8")
        sdir = project.scratch("storyboard", f"shots{seg['index']:02d}")
        shutil.rmtree(sdir, ignore_errors=True)
        sdir.mkdir(parents=True)
        shots = []
        for j, s in enumerate(data["scenes"]):
            at = s["start"] + max(0.3, min(s["dur"] * 0.85, s["dur"] - 0.6))  # antes da fusão com a próxima
            out = sdir / f"s{j:02d}.png"
            subprocess.run([_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                            f"--window-size={W},{H}", "--virtual-time-budget=3000", f"--screenshot={out}",
                            index.as_uri() + f"#t={at:.2f}"], capture_output=True, timeout=120, check=False)
            if not out.exists():
                raise StudioError(f"storyboard: falhou o quadro da cena {s['id']}")
            shots.append(out)
        meus = [(lab, ms) for lab, ms in todos if seg["start_ms"] <= ms < seg["end_ms"]]   # efeitos de retenção
        rshots += cue_shots(index, [(lab, ms / 1000 - seg["f0"] / FPS) for lab, ms in meus], sdir, (W, H))
        efeitos += [f"{lab} {ms / 1000:.1f}s" for lab, ms in meus]
        name = f"storyboard_c{(seg['chapter'] or {}).get('n', 0):02d}.png"
        board = project.path("previews", name)
        grid(shots, board, log, tile=(480, 270), per_row=4)
        boards.append({"chapter": seg["chapter"], "file": project.rel(board), "scenes": seg["ids"]})
    extra = {}
    if rshots:
        rb = project.path("previews", "storyboard_retencao.png")
        grid(rshots, rb, log, tile=(480, 270), per_row=4)
        extra["storyboard_retencao"] = {"folha": project.rel(rb), "efeitos": efeitos}
    extra.update(_geo_alerts(project, script, geo_rep))
    problems += geo_rep.get("layout", [])
    return {"project": project.slug, "format": "wide", "timing": timing, "storyboards": boards, **extra,
            "layout_problems": problems, "pacing": pacing(script, timeline, words=words), "duration_s": round(total / 1000, 1),
            "chapters": [{"n": (s["chapter"] or {}).get("n", 0), "start_s": round(s["start_ms"] / 1000, 1),
                          "dur_s": round((s["end_ms"] - s["start_ms"]) / 1000, 1), "scenes": len(s["ids"])}
                         for s in segments(script, timeline)]}


def grid(images: list[Path], out: Path, log: Path, tile: tuple[int, int], per_row: int) -> None:
    tw, th = tile
    args, labels = [], []
    for i, s in enumerate(images):
        args += ["-i", str(s)]
        labels.append(f"[{i}:v]scale={tw}:{th},setsar=1,pad={tw + 6}:{th + 6}:3:3:color=0x0c0c0c[s{i}]")
    pad = (-len(images)) % per_row
    for j in range(pad):
        args += ["-f", "lavfi", "-i", f"color=c=0x0c0c0c:s={tw + 6}x{th + 6}:d=1"]
        labels.append(f"[{len(images) + j}:v]setsar=1[s{len(images) + j}]")
    n = len(images) + pad
    rows = ["".join(f"[s{r * per_row + c}]" for c in range(per_row)) + f"hstack=inputs={per_row}[r{r}]"
            for r in range(n // per_row)]
    final = (";".join(rows) + ";" + "".join(f"[r{r}]" for r in range(len(rows))) + f"vstack=inputs={len(rows)}[o]"
             if len(rows) > 1 else rows[0].replace("[r0]", "[o]"))
    run_ffmpeg([*args, "-filter_complex", ";".join(labels) + ";" + final, "-map", "[o]", "-frames:v", "1", str(out)], log)


# ── produção ──────────────────────────────────────────────────────────────────
def _hms(ms: int) -> str:
    s = ms // 1000
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def chapters_text(segs: list[dict]) -> str:
    """Capítulos no formato da descrição do YouTube (1º em 00:00)."""
    lines = []
    for i, s in enumerate(segs):
        title = s["chapter"]["title"] if s["chapter"] else "Abertura"
        ms = 0 if i == 0 else s["start_ms"]
        title = re.sub(r"\*", "", title)
        if i == 1 and not segs[0]["chapter"] and segs[1]["start_ms"] < 10_000:
            lines[0] = f"00:00 {title}"  # abertura curta demais para virar capítulo
            continue
        lines.append(f"{_hms(ms)} {title}")
    return "\n".join(lines) + "\n"


def _frames(path: Path) -> int:
    probe = ffprobe_json(path)
    v = next(s for s in probe["streams"] if s.get("codec_type") == "video")
    if v.get("nb_frames"):
        return int(v["nb_frames"])
    return round(float(probe["format"]["duration"]) * FPS)


def produce_wide(project: Project, script: Script, nar: dict, quality: str, workers: int, force: bool,
                 preview: bool = False) -> dict:
    """Render final, ou prévia rápida (`preview`: draft a 15 fps em previews/<slug>_previa.mp4, ~2x mais rápido)."""
    from studio.brief import _brand, credits_text, script_media
    from studio.draft import _loudness, build_audio
    from studio.finish import WORKSPACE

    slug = project.slug
    narration = project.path("analysis", "narration.wav")
    template_hash = sha256_json({str(p.relative_to(TEMPLATES)): sha256_file(p) for d in (TEMPLATE, "shared")
                                 for p in sorted((TEMPLATES / d).rglob("*")) if p.is_file()})
    media = script_media(script)
    media_hash = {rel: (sha256_file(WORKSPACE / rel) if (WORKSPACE / rel).is_file() else "missing")
                  for path in media for rel in (path, path + ".license.json")}
    inputs = {project.rel(narration): file_hash(narration),
              "plan/script.json": file_hash(project.path("plan", "script.json")), **media_hash}
    brand = _brand(script.brand)
    if preview:
        quality = "draft"
    step, rfps = ("preview", 15) if preview else ("produce", FPS)
    params = {"template": TEMPLATE, "template_hash": template_hash, "quality": quality, "v": 2, "brand": brand, "fps": rfps,
              "sfx": sha256_file(Path(__file__).with_name("sfx.py")) if script.sfx or script.guide else None,
              "guide": script.guide, "guide_sfx": script.guide_sfx}
    tools = {"ffmpeg": tool_version("ffmpeg"), "hyperframes": __import__("os").environ.get("HYPERFRAMES_VERSION", "?")}
    key = cache_key(inputs, params, tools)
    out = project.path("previews", f"{slug}_previa.mp4") if preview else project.path("output", f"{slug}.mp4")
    qc_path = project.path("qc_preview.json" if preview else "qc.json")
    if not force and step_is_fresh(project, step, key):
        qc = json.loads(qc_path.read_text(encoding="utf-8"))
        return {"project": slug, "cached": True, "output": project.rel(out), "qc_ok": qc["ok"]}

    log = project.log_path(step)
    log.unlink(missing_ok=True)
    with record_step(project, step, key, inputs, params, tools) as ctx:
        t0 = time.monotonic()
        timeline, words, total = nar["scenes"], nar["words"], nar["duration_ms"]
        segs = segments(script, timeline)
        work = project.scratch("produce")
        work.mkdir(parents=True, exist_ok=True)
        audio = work / "audio.m4a"
        mix = SimpleNamespace(audio_cleanup="off", music_duck="leve", music=music_bed(project, script, timeline, total, log),
                              music_db=script.music_db,
                              loudness_target_lufs=script.loudness_target_lufs, true_peak_dbtp=script.true_peak_dbtp)
        from studio import sfx
        from studio.mapform import speech_data

        speech = _speech(project, script, timeline, words, segs)
        guide_evs: list = []
        geo_evs: list = []
        geo_rep: dict = {}   # mapas embutidos: tempo de render por clipe novo, mapa parado, bandeiras

        cache_dir = project.scratch("segments_preview" if preview else "segments")
        cache_dir.mkdir(parents=True, exist_ok=True)
        rendered, reused, render_s, problems, seg_files, frame_errors = 0, 0, 0.0, [], [], []
        for seg in segs:
            comp = prepare_composition(TEMPLATE, work / f"seg{seg['index']:02d}")
            data = segment_data(project, script, seg, timeline, words, comp, brand, total, speech)
            _write(comp, data)
            from studio.mapform import embed_geo

            clips, gev = embed_geo(project, script, _seg_idx(script, seg), timeline, words, comp, seg["f0"] / FPS,
                                   (W, H), workers, log, report=geo_rep)
            geo_evs += gev
            if script.guide and script.guide_sfx:   # sons do boneco deste segmento (tempo absoluto)
                try:
                    guide_evs += sfx.guide_events(comp, log, (W, H))
                except StudioError:
                    pass
            used = sorted(p.name for p in (comp / "assets" / "media").glob("*")) if (comp / "assets" / "media").exists() else []
            skey = sha256_json({"data": data, "template": template_hash, "quality": quality, "fps": rfps, "clips": clips,
                                "media": {n: sha256_file(comp / "assets" / "media" / n) for n in used},
                                "hf": tools["hyperframes"]})[:16]
            dst = cache_dir / f"seg{seg['index']:02d}_{skey}.mp4"
            problems += fit_check(comp, log)
            if force or not dst.exists():
                tmp = work / f"seg{seg['index']:02d}.mp4"
                tmp.unlink(missing_ok=True)
                render_s += hyperframes_render(comp, tmp, log, quality, workers, fps=str(rfps))
                shutil.move(tmp, dst)
                rendered += 1
            else:
                reused += 1
            got = _frames(dst)
            if not preview and got != seg["frames"]:
                frame_errors.append({"segment": seg["index"], "expected": seg["frames"], "got": got})
            seg_files.append(dst)
        keep = {p.name for p in seg_files}
        for old in cache_dir.glob("seg*.mp4"):
            if old.name not in keep:
                old.unlink()

        # áudio: narração + efeitos do vídeo + sons do boneco (convivência em sfx.merge) + trilha
        voice_src, sfx_info = narration, None
        evs = sfx.themed(sfx.merge((sfx.events(script, timeline, words) + geo_evs) if script.sfx else [], guide_evs,
                                   script.sfx_db, script.guide_sfx_db), script.sfx_theme)
        if evs:
            voice_src = work / "narration_sfx.wav"
            sfx_info = sfx.mix(narration, evs, script.sfx_db, voice_src, log)
        mix.music_swell_at = speech["finale"][0]["s"] if speech and speech.get("finale") else None
        audio_info = build_audio(mix, voice_src, 0, total, audio, log)
        audio_info["sfx"] = sfx_info

        # emenda sem reencode + narração mixada
        lst = work / "concat.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_files), encoding="utf-8")
        tmp = work / "final.mp4"
        tmp.unlink(missing_ok=True)
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                    "-c", "copy", "-movflags", "+faststart", "-t", f"{total / 1000:.3f}", str(tmp)], log)
        shutil.move(tmp, out)

        credits = project.path("output", "creditos.txt")
        credits.write_text(credits_text(script), encoding="utf-8")
        chapters = project.path("output", "capitulos.txt")
        chapters.write_text(chapters_text(segs), encoding="utf-8")
        from studio.captions import write_srt

        from studio.mapform import script_spelling

        all_groups = (group_words(script_spelling(script, timeline, words), *WIDE_GROUPING[script.caption_style])
                      if words else [])
        write_srt(out.with_suffix(".srt"), all_groups)

        probe = ffprobe_json(out)
        v = next((s for s in probe["streams"] if s.get("codec_type") == "video"), {})
        got_ms = round(float(probe["format"]["duration"]) * 1000)
        loud = _loudness(out, log)
        unsourced = [sc.id for sc in script.scenes
                     if sc.visual.kind in ("stat", "quote", "chart", "timeline") and not sc.sources]
        checks = {
            "resolution_1920x1080": (int(v.get("width", 0)), int(v.get("height", 0))) == (W, H),
            "duration_matches_narration": abs(got_ms - total) <= 200,
            "segments_frame_exact": not frame_errors,
            "video_h264_yuv420p": v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
            "loudness_near_target": abs(loud["integrated_lufs"] - script.loudness_target_lufs) <= 1.5,
            "true_peak_ok": loud["true_peak_dbtp"] <= script.true_peak_dbtp + 0.5,
            "text_fits_frame": not problems,
            "facts_have_sources": not unsourced,
        }
        contact = project.path("output", f"{slug}_contact.png")
        snaps = []
        for i in range(12):
            f = work / f"snap_{i:02d}.png"
            run_ffmpeg(["-ss", f"{total * (i + 0.5) / 12 / 1000:.3f}", "-i", str(out), "-frames:v", "1", str(f)], log)
            snaps.append(f)
        grid(snaps, contact, log, tile=(480, 270), per_row=4)
        qc = {"project": slug, "ok": all(checks.values()), "checks": checks, "duration_ms": got_ms,
              "loudness": loud, "audio": audio_info, "layout_problems": problems, "frame_errors": frame_errors,
              "unsourced_scenes": unsourced, "segments": len(segs), "segments_rendered": rendered,
              "segments_cached": reused, "render_seconds": round(render_s, 1),
              "total_seconds": round(time.monotonic() - t0, 1), "contact_sheet": project.rel(contact),
              "credits": project.rel(credits), "chapters": project.rel(chapters),
              "size_mb": round(out.stat().st_size / 1024**2, 2)}
        if geo_rep:   # cenas geo: clipes renderizados nesta rodada (s de render por s de mapa) e alertas do mapa
            qc["geo"] = {k: geo_rep[k] for k in ("render", "mapa_parado", "bandeiras_faltando", "bandeiras_parecidas")
                         if geo_rep.get(k)}
        write_json(qc_path, qc)
        ctx["outputs"] = [project.rel(out), project.rel(credits), project.rel(contact), project.rel(chapters)]
        ctx["notes"] = (f"dur={got_ms / 1000:.1f}s segs={len(segs)} (render {rendered}, cache {reused}) "
                        f"render={render_s:.0f}s qc={'OK' if qc['ok'] else 'FALHOU'}")
    return {"project": slug, "cached": False, "output": project.rel(out), "qc_ok": qc["ok"],
            "failed_checks": [k for k, ok in checks.items() if not ok], "notes": ctx["notes"],
            "layout_problems": problems[:8], "chapters": project.rel(chapters), "credits": project.rel(credits)}
