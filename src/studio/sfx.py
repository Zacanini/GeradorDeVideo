"""Efeitos sonoros do formato longo, sintetizados pelo próprio studio (FFmpeg), sem mídia de terceiros.

- whoosh: entrada de foto/mapa | swish: entrada de cena de texto | riser + boom: cartão de capítulo
- hit: número (stat) | tick: cada item de lista/linha do tempo/pino/barra
Gerados uma vez em `library/sfx/` com `.license.json` ("própria, gerada pelo studio"). Os eventos saem do roteiro
e dos tempos da narração; a mixagem soma os efeitos à narração antes da trilha e do loudnorm final.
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
}
GAIN = {"whoosh": -4, "swish": -12, "riser": -8, "boom": -2, "hit": -6, "tick": -14, "pop": -9}  # dB, relativo a sfx_db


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


def events(script, timeline: list[dict], words: list[dict]) -> list[tuple[int, str]]:
    """(ms absoluto, efeito) a partir do roteiro e dos tempos reais da narração."""
    from studio.brief import item_cues

    ev: list[tuple[int, str]] = []
    for k, (sc, t) in enumerate(zip(script.scenes, timeline)):
        v, t0, dur = sc.visual, t["start_ms"], t["dur_ms"]
        bleed = (v.kind == "image" and v.layout == "full") or v.kind == "map"
        if v.kind == "chapter":
            ev += [(max(0, t0 - 550), "riser"), (t0 + 450, "boom")]
        elif bleed:
            ev.append((max(0, t0 - (500 if k else 0)), "whoosh"))
            n = 1 + len(v.images) if v.kind == "image" else 1
            ev += [(round(t0 + j * dur / n - 350), "swish") for j in range(1, n)]
        elif k:
            ev.append((t0, "swish"))
        if k == 0 and v.kind == "title":
            ev.append((t0 + 150, "boom"))
        if v.kind == "stat":
            ev.append((t0 + 200, "hit"))
        seq = {"bullets": v.items, "timeline": v.items, "chart": v.items,
               "map": [p.label for p in v.points]}.get(v.kind)
        if seq and words:
            ev += [(round(c * 1000), "tick") for c in item_cues(words, t0, t0 + dur, seq) if c is not None]
    return sorted(ev)


def mix(narration: Path, evs: list[tuple[int, str]], base_db: float, out: Path, log: Path) -> dict:
    """Narração + efeitos (cada evento atrasado até o seu instante), sem normalizar: o loudnorm vem depois."""
    if not evs:
        raise StudioError("sem eventos de efeito sonoro")
    lib = library(log)
    names = sorted({n for _, n in evs})
    args = ["-i", str(narration)]
    for n in names:
        args += ["-i", str(lib[n])]
    graph, labels = [], []
    counts = {n: sum(1 for _, m in evs if m == n) for n in names}
    for j, n in enumerate(names):
        c = counts[n]
        graph.append(f"[{j + 1}:a]aresample={SR}" + (f",asplit={c}" + "".join(f"[{n}{i}]" for i in range(c)) if c > 1 else f"[{n}0]"))
    used = {n: 0 for n in names}
    for i, (ms, n) in enumerate(evs):
        k = used[n]
        used[n] += 1
        gain = base_db + GAIN[n]
        graph.append(f"[{n}{k}]adelay={max(0, ms)}:all=1,volume={gain:.1f}dB[e{i}]")
        labels.append(f"[e{i}]")
    graph.append(f"[0:a]aresample={SR}[v]")
    graph.append("[v]" + "".join(labels) + f"amix=inputs={len(labels) + 1}:normalize=0:duration=first[o]")
    script = out.with_suffix(".ffgraph")
    script.write_text(";\n".join(graph), encoding="utf-8")
    run_ffmpeg([*args, "-/filter_complex", str(script), "-map", "[o]", "-ar", str(SR), "-c:a", "pcm_s16le",
                str(out)], log)
    return {"events": len(evs), "by_kind": counts}
