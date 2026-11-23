"""Chatterbox Multilingual V3, pacote pt-br (Resemble AI, MIT). Roda em /opt/tts/chatterbox/bin/python.

Pesos em revisões fixadas (ADR-040), baixados uma vez para /models/tts/chatterbox-ptbr.
Toda saída leva a marca d'água inaudível PerTh (padrão do modelo aberto).
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, "/opt/tts/chatterbox-src")
sys.path.insert(0, str(Path(__file__).parent))

from common import chunks, join  # noqa: E402

BASE = ("ResembleAI/chatterbox", "5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18", ["ve.pt", "conds.pt"])
PTBR = ("ResembleAI/Chatterbox-Multilingual-pt-br", "b3952f18bc2eaa72b9bd7c17d2c4653bcad4770d",
        ["t3_pt_br.safetensors", "s3gen_v3.pt", "grapheme_mtl_merged_expanded_v1.json"])
DIR = Path(os.environ.get("STUDIO_MODELS_DIR", "/models")) / "tts" / "chatterbox-ptbr"


def ensure_weights() -> Path:
    from huggingface_hub import hf_hub_download

    DIR.mkdir(parents=True, exist_ok=True)
    for repo, rev, files in (BASE, PTBR):
        for f in files:
            if not (DIR / f).exists():
                hf_hub_download(repo_id=repo, filename=f, revision=rev, local_dir=str(DIR))
    return DIR


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    import soundfile as sf
    import torch

    torch.set_num_threads(int(os.environ.get("STUDIO_THREADS", "8")))
    t0 = time.monotonic()
    from chatterbox.src.chatterbox.tts import ChatterboxTTS

    model = ChatterboxTTS.from_local(ensure_weights(), "cpu")
    if spec.get("ref"):
        model.prepare_conditionals(spec["ref"], exaggeration=spec.get("exaggeration", 0.5))
    print(json.dumps({"event": "loaded", "seconds": round(time.monotonic() - t0, 1)}), flush=True)
    for job in spec["jobs"]:
        t1 = time.monotonic()
        torch.manual_seed(spec.get("seed", 7))
        pieces = []
        for part in chunks(job["text"]):
            wav = model.generate(part, language_id="pt", exaggeration=job.get("exaggeration", spec.get("exaggeration", 0.5)),
                                 cfg_weight=job.get("cfg_weight", spec.get("cfg_weight", 0.5)),
                                 temperature=spec.get("temperature", 0.8))
            pieces.append(wav.squeeze(0).cpu().numpy())
        audio = join(pieces, model.sr)
        Path(job["out"]).parent.mkdir(parents=True, exist_ok=True)
        sf.write(job["out"], audio, model.sr, subtype="PCM_16")
        print(json.dumps({"out": job["out"], "audio_s": round(len(audio) / model.sr, 2),
                          "seconds": round(time.monotonic() - t1, 1)}), flush=True)


if __name__ == "__main__":
    main()
