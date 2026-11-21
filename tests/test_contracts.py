import pytest
from pydantic import ValidationError

from studio.contracts import ALL_CONTRACTS, Job, Segment, Transcript, Word


def test_job_requires_rights_and_valid_slug():
    with pytest.raises(ValidationError):
        Job(id="Bad Slug", mode="long-to-shorts", source="source/original.mp4", rights="test-only")
    with pytest.raises(ValidationError):
        Job(id="ok", mode="long-to-shorts", source="source/original.mp4")  # sem rights
    job = Job(id="enem-teste", mode="long-to-shorts", source="source/original.mp4", rights="test-only")
    assert job.status == "created"


def test_extra_fields_forbidden():
    with pytest.raises(ValidationError):
        Word(start_ms=0, end_ms=10, text="oi", extra=1)


def test_transcript_roundtrip_json():
    tr = Transcript(
        engine="faster-whisper", model="large-v3", language="pt", source_sha256="ab" * 32,
        duration_ms=1000, params={},
        segments=[Segment(id=0, start_ms=0, end_ms=900, text="Olá", words=[Word(start_ms=0, end_ms=500, text="Olá")])],
    )
    again = Transcript.model_validate_json(tr.model_dump_json())
    assert again == tr
    assert isinstance(again.segments[0].words[0].start_ms, int)


def test_all_contracts_export_schema():
    for name, model in ALL_CONTRACTS.items():
        schema = model.model_json_schema()
        assert schema["type"] == "object", name
