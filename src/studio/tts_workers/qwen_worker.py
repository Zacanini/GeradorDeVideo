"""Qwen3-TTS 0.6B CustomVoice (Alibaba, Apache-2.0). Roda em /opt/tts/qwen/bin/python.

Pesos em revisão fixada (ADR-040), baixados uma vez para /models/tts/qwen3-tts-0.6b-customvoice.
Vozes prontas (speaker): Ryan, Aiden (masc., inglês nativo), Serena, Vivian (fem., chinês nativo), etc.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from common import chunks, join  # noqa: E402

REPO, REV = "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", "85e237c12c027371202489a0ec509ded67b5e4b5"
DIR = Path(os.environ.get("STUDIO_MODELS_DIR", "/models")) / "tts" / "qwen3-tts-0.6b-customvoice"


def ensure_weights() -> Path:
    from huggingface_hub import snapshot_download

    if not (DIR / "model.safetensors").exists():
        snapshot_download(repo_id=REPO, revision=REV, local_dir=str(DIR))
    return DIR


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    import soundfile as sf
    import torch

    torch.set_num_threads(int(os.environ.get("STUDIO_THREADS", "8")))
    t0 = time.monotonic()
    from qwen_tts import Qwen3TTSModel

    model = Qwen3TTSModel.from_pretrained(str(ensure_weights()), device_map="cpu", dtype=torch.float32)
    print(json.dumps({"event": "loaded", "seconds": round(time.monotonic() - t0, 1)}), flush=True)
    for job in spec["jobs"]:
        t1 = time.monotonic()
        torch.manual_seed(spec.get("seed", 7))
        pieces, sr = [], 24000
        for part in chunks(job["text"]):
            wavs, sr = model.generate_custom_voice(text=part, language="Portuguese",
                                                   speaker=job.get("speaker", spec.get("speaker", "Ryan")),
                                                   instruct=job.get("instruct", spec.get("instruct", "")))
            pieces.append(wavs[0])
        audio = join(pieces, sr)
        Path(job["out"]).parent.mkdir(parents=True, exist_ok=True)
        sf.write(job["out"], audio, sr, subtype="PCM_16")
        print(json.dumps({"out": job["out"], "audio_s": round(len(audio) / sr, 2),
                          "seconds": round(time.monotonic() - t1, 1)}), flush=True)


if __name__ == "__main__":
    main()
