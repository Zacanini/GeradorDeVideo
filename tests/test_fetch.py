import pytest

from studio.fetch import format_selector, origin_from_info, validate_url
from studio.project import StudioError


def test_validate_url_accepts_video_and_rejects_bad():
    assert validate_url(" https://www.youtube.com/watch?v=abc123 ") == "https://www.youtube.com/watch?v=abc123"
    with pytest.raises(StudioError):
        validate_url("file:///etc/passwd")
    with pytest.raises(StudioError):
        validate_url("https://www.youtube.com/playlist?list=PL123")


def test_format_selector_caps_height():
    assert "height<=1080" in format_selector(1080)


def test_origin_keeps_provenance():
    o = origin_from_info({"webpage_url": "https://y/v", "title": "T", "uploader": "U", "height": 1080,
                          "extra": "x"}, "https://fallback")
    assert o["url"] == "https://y/v" and o["title"] == "T" and o["height"] == 1080
    assert "extra" not in o and "fetched_at" in o
