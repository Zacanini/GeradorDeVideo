"""Efeitos sonoros do formato longo, sintetizados pelo próprio studio (FFmpeg), sem mídia de terceiros.

- whoosh: entrada de foto/mapa | swish: entrada de cena de texto | riser + boom: cartão de capítulo
- hit: número (stat) | tick: cada item de lista/linha do tempo/pino/barra
Gerados uma vez em `library/sfx/` com `.license.json` ("própria, gerada pelo studio"). Os eventos saem do roteiro
e dos tempos da narração; a mixagem soma os efeitos à narração antes da trilha e do loudnorm final.

Sons do boneco (canal próprio, mais baixo, com pan pela posição dele na tela): os instantes saem do próprio
template (`guide.sounds()` em guide.js, lido no Chrome por `guide_events`), então batem com o quadro.
- step / run_step: cada pé que toca o chão andando / correndo
- appear: objeto surge da mão ("apareceu!") | fly: ele voa até o lugar | poof: objeto na mão
- boing: susto | bubble: pensar / dar de ombros | sparkle + land: comemorar (brilho e cada pouso do pulo)
`merge` junta os dois canais sem um atrapalhar o outro: som do boneco colado (< 180 ms) num efeito forte do
vídeo é descartado (passos ficam), e sons do boneco não se empilham (mín. 250 ms entre eles, fora passos).
"""

from __future__ import annotations

import json
from pathlib import Path

from studio.media import run_ffmpeg
from studio.project import StudioError

SR = 48000
SOUNDS = {
    # nome: (filtro lavfi, duração s)
    "whoosh": ("anoisesrc=d=0.9:c=pink:a=0.9:r=48000:seed=11,highpass=f=350,lowpass=f=4500,"
               "afade=t=in:st=0:d=0.55:curve=exp,afade=t=out:st=0.55:d=0.35:curve=exp", 0.9),
    "swish": ("anoisesrc=d=0.45:c=white:a=0.6:r=48000:seed=5,highpass=f=1800,lowpass=f=9000,"
              "afade=t=in:st=0:d=0.22:curve=exp,afade=t=out:st=0.22:d=0.23:curve=exp", 0.45),
    "riser": ("aevalsrc='0.35*sin(2*PI*(140*t+260*t*t))+0.25*sin(2*PI*(280*t+520*t*t))':d=1.0:s=48000,"
              "afade=t=in:st=0:d=0.95:curve=exp,afade=t=out:st=0.95:d=0.05", 1.0),
    "boom": ("aevalsrc='0.9*sin(2*PI*(62-30*t)*t)*exp(-3.2*t)':d=1.6:s=48000,lowpass=f=180", 1.6),
    "hit": ("aevalsrc='0.8*sin(2*PI*95*t)*exp(-9*t)+0.25*sin(2*PI*1400*t)*exp(-60*t)':d=0.5:s=48000", 0.5),
    "tick": ("aevalsrc='0.5*sin(2*PI*2100*t)*exp(-90*t)':d=0.06:s=48000", 0.06),
    "pop": ("aevalsrc='0.8*sin(2*PI*(420*t+2600*t*t))*exp(-26*t)+0.2*sin(2*PI*1800*t)*exp(-70*t)':d=0.22:s=48000", 0.22),
    # ── boneco ──
    "step": ("aevalsrc='0.8*sin(2*PI*(125-55*t)*t)*exp(-40*t)+0.22*(2*random(0)-1)*exp(-110*t)':d=0.14:s=48000,"
             "lowpass=f=2600", 0.14),
    "run_step": ("aevalsrc='0.7*sin(2*PI*(160-60*t)*t)*exp(-60*t)+0.3*(2*random(0)-1)*exp(-150*t)':d=0.09:s=48000,"
                 "lowpass=f=4200", 0.09),
    "appear": ("aevalsrc='0.28*sin(2*PI*1320*t)*exp(-12*t)+0.25*sin(2*PI*1760*t)*exp(-12*(t-0.06))*gte(t,0.06)"
               "+0.22*sin(2*PI*2349*t)*exp(-12*(t-0.12))*gte(t,0.12)+0.2*sin(2*PI*3136*t)*exp(-10*(t-0.18))*gte(t,0.18)"
               "+0.35*sin(2*PI*(380*t+1400*t*t))*exp(-22*t)':d=0.8:s=48000", 0.8),
    "fly": ("anoisesrc=d=0.5:c=white:a=0.5:r=48000:seed=23,highpass=f=1400,lowpass=f=7500,"
            "afade=t=in:st=0:d=0.15:curve=exp,afade=t=out:st=0.15:d=0.35:curve=exp", 0.5),
    "poof": ("aevalsrc='0.6*sin(2*PI*(300*t+1800*t*t))*exp(-30*t)+0.3*(2*random(0)-1)*exp(-28*t)':d=0.25:s=48000,"
             "highpass=f=250", 0.25),
    "boing": ("aevalsrc='0.55*sin(2*PI*240*t+4*sin(2*PI*9*t)*exp(-4*t))*exp(-5*t)':d=0.6:s=48000", 0.6),
    "bubble": ("aevalsrc='0.45*sin(2*PI*(480*t+1700*t*t))*exp(-20*t)+0.35*sin(2*PI*(640*(t-0.12)+2000*(t-0.12)^2))"
               "*exp(-20*(t-0.12))*gte(t,0.12)':d=0.32:s=48000", 0.32),
    "sparkle": ("aevalsrc='0.22*sin(2*PI*2093*t)*exp(-9*t)+0.2*sin(2*PI*2637*t)*exp(-9*(t-0.07))*gte(t,0.07)"
                "+0.2*sin(2*PI*3136*t)*exp(-9*(t-0.14))*gte(t,0.14)+0.18*sin(2*PI*4186*t)*exp(-8*(t-0.21))*gte(t,0.21)"
                "':d=0.9:s=48000", 0.9),
    "land": ("aevalsrc='0.9*sin(2*PI*(95-35*t)*t)*exp(-28*t)+0.15*(2*random(0)-1)*exp(-90*t)':d=0.2:s=48000,"
             "lowpass=f=1800", 0.2),
    # ── cenários (ações do mundo desenhado) ──
    "thunder": ("anoisesrc=d=2.6:c=brown:a=1:r=48000:seed=7,lowpass=f=420,"
                "afade=t=in:st=0:d=0.03,afade=t=out:st=0.25:d=2.35:curve=exp,volume=2.2", 2.6),
    "rumble": ("anoisesrc=d=2.2:c=brown:a=1:r=48000:seed=19,lowpass=f=170,"
               "afade=t=in:st=0:d=0.5:curve=exp,afade=t=out:st=0.9:d=1.3:curve=exp,volume=2.5", 2.2),
    "applause": ("anoisesrc=d=2.4:c=white:a=0.5:r=48000:seed=3,tremolo=f=14:d=0.8,highpass=f=900,lowpass=f=6500,"
                 "afade=t=in:st=0:d=0.25,afade=t=out:st=1.2:d=1.2", 2.4),
    "zap": ("aevalsrc='0.35*sin(2*PI*(700+500*sin(2*PI*37*t))*t)*exp(-5*t)+0.2*(2*random(0)-1)*exp(-9*t)':d=0.55:s=48000,"
            "highpass=f=300", 0.55),
    "chime": ("aevalsrc='0.3*sin(2*PI*880*t)*exp(-3*t)+0.2*sin(2*PI*1320*t)*exp(-4*t)+0.12*sin(2*PI*2640*t)*exp(-6*t)"
              "':d=1.6:s=48000", 1.6),
}
SOUNDS["thud"] = ("aevalsrc='0.9*sin(2*PI*(78-28*t)*t)*exp(-14*t)+0.12*(2*random(0)-1)*exp(-60*t)':d=0.45:s=48000,"
                   "lowpass=f=900", 0.45)
# tema documentário (história, guerra): nada de som de desenho animado; None = some
THEMES = {"documentario": {"pop": "thud", "poof": "swish", "appear": "swish", "fly": "swish", "boing": None,
                           "bubble": None, "sparkle": None, "zap": None, "chime": None, "applause": None}}
GAIN = {"thud": -8, "whoosh": -4, "swish": -12, "riser": -8, "boom": -2, "hit": -6, "tick": -14, "pop": -9,  # dB, relativo à base
        "step": -5, "run_step": -6, "appear": -3, "fly": -9, "poof": -5, "boing": -5, "bubble": -6, "sparkle": -5,
        "land": -7, "thunder": -3, "rumble": -4, "applause": -8, "zap": -9, "chime": -8}
GUIDE_SOUNDS = {"step", "run_step", "appear", "fly", "poof", "boing", "bubble", "sparkle", "land"}
LOUD = {"whoosh", "boom", "hit", "riser", "pop", "swish", "thunder", "rumble"}


def library(log: Path) -> dict[str, Path]:
    """Gera (uma vez) os efeitos em library/sfx e devolve nome -> arquivo."""
    from studio.finish import WORKSPACE

    out = {}
    d = WORKSPACE / "library" / "sfx"
    d.mkdir(parents=True, exist_ok=True)
    for name, (graph, _) in SOUNDS.items():
        f = d / f"studio-{name}.wav"
        lic = Path(str(f) + ".license.json")
        if not f.exists():
            run_ffmpeg(["-f", "lavfi", "-i", graph, "-af", "alimiter=limit=0.89,aformat=channel_layouts=mono",
                        "-ar", str(SR), "-c:a", "pcm_s16le", str(f)], log)
        if not lic.exists():
            lic.write_text(json.dumps({"license": "própria (sintetizada pelo studio, FFmpeg)",
                                       "source": "src/studio/sfx.py"}, ensure_ascii=False), encoding="utf-8")
        out[name] = f
    return out


def speech_events(sc, t: dict, words: list[dict], guide: bool) -> list[tuple[int, str]]:
    """Efeitos das trocas de foto e das ênfases na palavra falada."""
    from studio.brief import say_times, shot_times

    ev = []
    v = sc.visual
    end = t["start_ms"] + t["dur_ms"]
    if v.kind == "image" and v.layout == "full" and v.shots:
        ev.extend((round(a * 1000) - 150, "swish") for a, _ in shot_times(v, t, words)[1:] if a * 1000 < end)
    for say, cue in zip(sc.say, say_times(sc, t, words)):
        if say.style == "cta":
            continue
        ms = round(cue * 1000) + (300 if guide and say.style == "date" else 0)
        if ms < end:
            ev.append((ms, "swish" if say.style == "name" else "hit"))
            if say.style == "date":
                ev.append((ms, "boom"))
    from studio.retention import scene_sfx

    return ev + scene_sfx(sc, t, words)   # papéis de retenção da cena (finta, regancho, pergunta, plantio...)


def events(script, timeline: list[dict], words: list[dict]) -> list[tuple[int, str]]:
    """(ms absoluto, efeito) a partir do roteiro e dos tempos reais da narração."""
    from studio.brief import item_cues

    ev: list[tuple[int, str]] = []
    for k, (sc, t) in enumerate(zip(script.scenes, timeline)):
        v, t0, dur = sc.visual, t["start_ms"], t["dur_ms"]
        bleed = (v.kind == "image" and v.layout == "full") or v.kind in ("map", "geo", "set")
        if v.kind == "chapter":
            ev += [(max(0, t0 - 550), "riser"), (t0 + 450, "boom")]
        elif bleed:
            ev.append((max(0, t0 - (500 if k else 0)), "whoosh"))
            if not v.shots:
                n = 1 + len(v.images) if v.kind == "image" else 1
                ev += [(round(t0 + j * dur / n - 350), "swish") for j in range(1, n)]
        elif k:
            ev.append((t0, "swish"))
        # passagens da etapa 3 (mesma escolha do template): chicote = whoosh, meio-tom = pop na entrada
        from studio.brief import shot_times, transitions

        vert = getattr(script, "format", "vertical") == "vertical"   # o template vertical (explainer-v1) desenha isso
        tr = transitions(script)[k] if vert else ""
        if tr == "whip" and not bleed:
            ev.append((max(0, t0 - 250), "whoosh"))
        elif tr == "halftone":
            ev.append((t0, "pop"))
        if vert and k == len(script.scenes) - 1 and getattr(script, "cta_box", ""):   # chamada encenada
            from studio.brief import cta_box

            cb = cta_box(script, timeline, words)
            if cb:
                tp = cb["t"] + 0.5 + min(0.09, 0.9 / max(1, len(cb["text"]))) * len(cb["text"]) + 0.25
                ev += ([(round((cb["t"] + 0.5) * 1000), "tick"), (round(tp * 1000), "pop")] if cb["kind"] == "comentario"
                       else [(round((cb["t"] + 0.9) * 1000), "pop")])
        if vert and v.kind == "image" and v.shots and v.layout == "full" and words:   # cada foto que cai na pilha
            ev += [(round(a * 1000 - 40), "pop") for a, _ in shot_times(v, t, words)[1:]]
        if v.kind == "set":   # ações do cenário (a maçã que cai, o canhão, o raio...)
            from studio.sets import sfx_events

            ev += sfx_events(sc, t, words)
        if k == 0 and v.kind == "title":
            ev.append((t0 + 150, "boom"))
        ev += speech_events(sc, t, words, script.guide)
        if v.kind == "stat":   # com o boneco, o número voa da mão e pousa ~0,95 s depois: o impacto vai junto
            ev.append((t0 + (950 if getattr(script, "guide", False) and not sc.guide else 200), "hit"))
        seq = {"bullets": v.items, "timeline": v.items, "chart": v.items,
               "map": [p.label for p in v.points]}.get(v.kind)
        if seq and words:
            ev += [(round(c * 1000), "tick") for c in item_cues(words, t0, t0 + dur, seq) if c is not None]
    from studio.retention import retention_data, sfx_events as retention_sfx

    ev += retention_sfx(retention_data(script, timeline, words), cues=False)   # cartão e lista (as cenas: speech_events)
    return sorted(ev)


GUIDE_JS = ('<pre id="__gs"></pre><script>document.getElementById("__gs").textContent = '
            'JSON.stringify(window.__guideSounds ? window.__guideSounds() : []);</script>')


def guide_events(comp: Path, log: Path, size: tuple[int, int]) -> list[tuple[int, str, float]]:
    """Sons do boneco calculados pelo próprio template (mesmos instantes do quadro): (ms, som, pan -1..1)."""
    import html
    import re
    import subprocess

    from studio.finish import _chrome

    probe = comp / "_sounds.html"
    probe.write_text((comp / "index.html").read_text(encoding="utf-8").replace("</body>", GUIDE_JS + "</body>"),
                     encoding="utf-8")
    cmd = [_chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", f"--window-size={size[0]},{size[1]}",
           "--virtual-time-budget=8000", "--dump-dom", probe.as_uri()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    probe.unlink(missing_ok=True)
    m = re.search(r'<pre id="__gs">(.*?)</pre>', proc.stdout, re.S)
    if not m:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(proc.stderr[-3000:])
        raise StudioError("sons do boneco: leitura do template falhou (ver log)")
    return [(round(e["t"] * 1000), e["kind"], max(-0.7, min(0.7, float(e.get("pan", 0)))))
            for e in json.loads(html.unescape(m.group(1))) if e.get("kind") in GUIDE_SOUNDS]


def merge(video: list[tuple[int, str]], guide: list[tuple[int, str, float]], video_db: float, guide_db: float,
          gap_ms: int = 180, space_ms: int = 250) -> list[tuple[int, str, float, float]]:
    """Junta efeitos do vídeo e do boneco (ms, som, pan, base dB) sem um cobrir o outro."""
    out = [(ms, n, 0.0, video_db) for ms, n in video]
    loud = [ms for ms, n in video if n in LOUD]
    last = -10 ** 9
    for ms, n, pan in sorted(guide):
        step = n in ("step", "run_step")
        if not step and (any(abs(ms - v) < gap_ms for v in loud) or ms - last < space_ms):
            continue
        if not step:
            last = ms
        out.append((ms, n, pan, guide_db))
    return sorted(out)


def themed(evs: list, theme: str) -> list:
    """Troca/remove sons conforme o tema (`sfx_theme` do roteiro); eventos (ms, som, ...) mantêm o resto."""
    table = THEMES.get(theme)
    if not table:
        return evs
    out = []
    for e in evs:
        new = table.get(e[1], e[1])
        if new:
            out.append((e[0], new, *e[2:]))
    return out


def mix(narration: Path, evs: list, base_db: float, out: Path, log: Path) -> dict:
    """Narração + efeitos (cada evento atrasado até o seu instante), sem normalizar: o loudnorm vem depois.

    Evento: (ms, som) no volume `base_db`, ou (ms, som, pan, base dB) vindo de `merge`."""
    if not evs:
        raise StudioError("sem eventos de efeito sonoro")
    evs = [e if len(e) == 4 else (e[0], e[1], 0.0, base_db) for e in evs]
    lib = library(log)
    names = sorted({e[1] for e in evs})
    args = ["-i", str(narration)]
    for n in names:
        args += ["-i", str(lib[n])]
    graph, labels = [], []
    counts = {n: sum(1 for e in evs if e[1] == n) for n in names}
    for j, n in enumerate(names):
        c = counts[n]
        graph.append(f"[{j + 1}:a]aresample={SR}" + (f",asplit={c}" + "".join(f"[{n}{i}]" for i in range(c)) if c > 1 else f"[{n}0]"))
    used = {n: 0 for n in names}
    for i, (ms, n, pan, base) in enumerate(evs):
        k = used[n]
        used[n] += 1
        gain = base + GAIN[n]
        lr = f"pan=stereo|c0={min(1.0, 1 - pan):.2f}*c0|c1={min(1.0, 1 + pan):.2f}*c0"
        graph.append(f"[{n}{k}]{lr},adelay={max(0, ms)}:all=1,volume={gain:.1f}dB[e{i}]")
        labels.append(f"[e{i}]")
    graph.append(f"[0:a]aresample={SR}[v]")
    graph.append("[v]" + "".join(labels) + f"amix=inputs={len(labels) + 1}:normalize=0:duration=first[o]")
    script = out.with_suffix(".ffgraph")
    script.write_text(";\n".join(graph), encoding="utf-8")
    run_ffmpeg([*args, "-/filter_complex", str(script), "-map", "[o]", "-ar", str(SR), "-c:a", "pcm_s16le",
                str(out)], log)
    return {"events": len(evs), "by_kind": counts, "guide_events": sum(1 for e in evs if e[1] in GUIDE_SOUNDS)}
