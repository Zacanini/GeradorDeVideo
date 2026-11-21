"""Contratos de dados entre etapas (pydantic v2).

Os JSON Schemas exportados ficam em `contracts/` (gerados por `studio schemas`) e são a
referência para qualquer ferramenta/agente que leia ou escreva esses arquivos.
Tempos: sempre inteiros em ms. fps: string racional "num/den".
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SCHEMA_VERSION = 1

Mode = Literal["long-to-shorts", "short-polish", "brief-to-video"]
Rights = Literal["confirmed", "test-only"]
JobStatus = Literal["created", "ingested", "transcribed", "candidates", "planned", "rendered", "done"]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ── job.json ──────────────────────────────────────────────────────────────────
class Job(_Model):
    schema_version: int = SCHEMA_VERSION
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,62}$")
    mode: Mode
    language: str = "pt"
    source: str = Field(description="Caminho relativo ao projeto, ex.: source/video.mp4")
    references: list[str] = []
    output_profile: str = "vertical-1080"
    style_preset: str | None = None
    budget_usd: float = 0.0
    rights: Rights = Field(description="test-only: proibido publicar qualquer saída")
    status: JobStatus = "created"
    created_at: str = Field(default_factory=now_iso)
    notes: str = ""
    origin: dict | None = Field(None, description="de onde veio o original (studio fetch): url, canal, título, data")


# ── media.json ────────────────────────────────────────────────────────────────
class VideoStream(_Model):
    index: int
    codec: str
    width: int
    height: int
    fps: str = Field(description="nominal (r_frame_rate), racional, ex.: 30000/1001")
    avg_fps: str | None = Field(None, description="média real (avg_frame_rate)")
    vfr: bool = Field(False, description="taxa variável: média difere >0,5% da nominal")
    pix_fmt: str | None = None
    rotation: int = 0


class AudioStream(_Model):
    index: int
    codec: str
    sample_rate: int
    channels: int


class MediaInfo(_Model):
    schema_version: int = SCHEMA_VERSION
    path: str
    sha256: str
    size_bytes: int
    container: str
    duration_ms: int
    bit_rate: int | None = None
    video: list[VideoStream] = []
    audio: list[AudioStream] = []


# ── transcript.json ───────────────────────────────────────────────────────────
class Word(_Model):
    start_ms: int
    end_ms: int
    text: str
    prob: float | None = None


class Segment(_Model):
    id: int
    start_ms: int
    end_ms: int
    text: str
    avg_logprob: float | None = None
    no_speech_prob: float | None = None
    suspect: bool = Field(False, description="provável alucinação (silêncio/repetição)")
    words: list[Word] = []


class Transcript(_Model):
    schema_version: int = SCHEMA_VERSION
    engine: str
    model: str
    language: str
    language_probability: float | None = None
    source_sha256: str
    range_ms: tuple[int, int] | None = Field(None, description="trecho transcrito, se parcial")
    duration_ms: int
    params: dict
    segments: list[Segment]


# ── plan/edit_plan.json ───────────────────────────────────────────────────────
class Clip(_Model):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{0,40}$")
    source_in_ms: int = Field(ge=0)
    source_out_ms: int = Field(gt=0)
    title: str = Field(description="texto do título na tela (curto, sem clickbait enganoso)")
    rationale: str = Field(description="por que este trecho foi escolhido")
    context_risk: str = Field("", description="risco de descontextualização, se houver")
    candidate_id: str | None = None
    status: Literal["planned", "approved", "rejected", "rendered"] = "planned"
    caption_style: Literal["word-highlight", "karaoke", "minimal"] | None = Field(
        None, description="sobrescreve o estilo de legenda do plano só neste clip")


class EditPlan(_Model):
    schema_version: int = SCHEMA_VERSION
    project: str
    output_profile: Literal["vertical-1080"] = "vertical-1080"
    framing: Literal["blur-fill", "face-auto"] = Field(
        "blur-fill", description="blur-fill: 16:9 sobre fundo desfocado; face-auto: recorte no rosto por cena, blur-fill nas cenas sem rosto (decisão em plan/clips/<id>/framing.json)")
    caption_style: Literal["word-highlight", "karaoke", "minimal"] = Field(
        "karaoke", description="padrão karaoke (escolhido pelo usuário em 2026-11-21); word-highlight: 3 palavras, falada em destaque; karaoke: 2 palavras em caixa alta com pílula; minimal: frase curta discreta")
    brand: str | None = Field(None, description="nome de brands/<nome>.json (cores e fonte); None = padrão")
    loudness_target_lufs: float = -14.0
    true_peak_dbtp: float = -1.5
    pad_in_ms: int = 150
    pad_out_ms: int = 350
    clips: list[Clip]


# ── manifest.json ─────────────────────────────────────────────────────────────
class StepRecord(_Model):
    name: str
    cache_key: str
    inputs: dict[str, str] = Field(description="caminho -> sha256")
    params: dict
    outputs: list[str]
    tool_versions: dict[str, str] = {}
    started_at: str
    duration_s: float
    peak_rss_mb: float | None = None
    notes: str = ""


class Manifest(_Model):
    schema_version: int = SCHEMA_VERSION
    project: str
    steps: dict[str, StepRecord] = {}
    external_costs_usd: float = 0.0


ALL_CONTRACTS: dict[str, type[BaseModel]] = {
    "job": Job,
    "media": MediaInfo,
    "transcript": Transcript,
    "edit_plan": EditPlan,
    "manifest": Manifest,
}
