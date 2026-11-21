"""Integração real com FFmpeg: vídeo sintético -> new -> ingest -> cache."""

import json
import subprocess
from pathlib import Path

import pytest

import studio.ingest as ingest_mod
import studio.project as project_mod
from studio.hashing import sha256_file
from studio.project import Project, StudioError


@pytest.fixture()
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(project_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(ingest_mod, "WORKSPACE", tmp_path)
    monkeypatch.setattr(project_mod, "SCRATCH", tmp_path / "_scratch")
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    video = inbox / "clip.mp4"
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30000/1001:duration=3",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=3:sample_rate=48000",
         "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest", str(video)],
        check=True,
    )
    return tmp_path


def test_new_and_ingest_with_cache(workspace: Path):
    res = ingest_mod.new_project("teste-sintetico", "inbox/clip.mp4", "long-to-shorts", "test-only", "pt", "")
    project = Project("teste-sintetico")
    src = project.source_path()
    original_hash = sha256_file(src)
    assert res["source"] == "source/original.mp4"

    first = ingest_mod.ingest("teste-sintetico")
    assert first["cached"] == {"probe": False, "audio": False, "loudness": False, "proxy": False}
    assert 2900 <= first["duration"] <= 3100
    assert "30000/1001" in first["video"]
    assert project.path("analysis", "audio_16k.wav").exists()
    assert project.path("previews", "proxy.mp4").exists()
    media = json.loads(project.path("analysis", "media.json").read_text())
    assert media["video"][0]["height"] == 360
    loud = json.loads(project.path("analysis", "loudness.json").read_text())
    assert -40 < loud["integrated_lufs"] < 0 and loud["true_peak_dbtp"] <= 0.5
    assert project.job().status == "ingested"

    second = ingest_mod.ingest("teste-sintetico")
    assert all(second["cached"].values()), second["cached"]

    assert sha256_file(src) == original_hash  # original intacto
    assert set(project.manifest().steps) == {"probe", "audio", "loudness", "proxy"}


def test_source_outside_workspace_rejected(workspace: Path):
    with pytest.raises(StudioError):
        ingest_mod.new_project("fora", "../etc/passwd", "long-to-shorts", "test-only", "pt", "")


def test_duplicate_project_rejected(workspace: Path):
    ingest_mod.new_project("dup", "inbox/clip.mp4", "long-to-shorts", "test-only", "pt", "")
    with pytest.raises(StudioError):
        ingest_mod.new_project("dup", "inbox/clip.mp4", "long-to-shorts", "test-only", "pt", "")
