import pytest

from studio.fetch import format_selector, format_sort, origin_from_info, validate_url
from studio.project import StudioError


def test_validate_url_accepts_video_and_rejects_bad():
    assert validate_url(" https://www.youtube.com/watch?v=abc123 ") == "https://www.youtube.com/watch?v=abc123"
    with pytest.raises(StudioError):
        validate_url("file:///etc/passwd")
    with pytest.raises(StudioError):
        validate_url("https://www.youtube.com/playlist?list=PL123")


def test_resolution_cap_uses_short_side():
    # vertical 4K (2160x3840) não pode ser descartado por "altura > 2160"
    assert "height" not in format_selector(2160) and format_sort(2160).startswith("res:2160")


def test_origin_keeps_provenance():
    o = origin_from_info({"webpage_url": "https://y/v", "title": "T", "uploader": "U", "height": 1080,
                          "extra": "x"}, "https://fallback")
    assert o["url"] == "https://y/v" and o["title"] == "T" and o["height"] == 1080
    assert "extra" not in o and "fetched_at" in o
