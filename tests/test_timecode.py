from fractions import Fraction

import pytest

from studio.timecode import frame_to_ms, ms_to_clock, ms_to_frame, ms_to_srt, parse_fps, seconds_to_ms

NTSC = Fraction(30000, 1001)


def test_parse_fps_variants():
    assert parse_fps("30000/1001") == NTSC
    assert parse_fps("25") == Fraction(25)
    assert parse_fps(30) == Fraction(30)
    with pytest.raises(ValueError):
        parse_fps("0/0")
    with pytest.raises(ValueError):
        parse_fps("-30")


def test_ms_frame_exact_integer_fps():
    fps = Fraction(30)
    assert ms_to_frame(1000, fps) == 30
    assert frame_to_ms(30, fps) == 1000
    assert ms_to_frame(33, fps) == 0
    assert ms_to_frame(34, fps) == 1


def test_ntsc_no_drift_over_one_hour():
    # 1 hora em 29.97: 107892 frames (sem acumular erro de float)
    assert ms_to_frame(3_600_000, NTSC) == 107_892
    assert frame_to_ms(107_892, NTSC) == 3_599_996  # 107892 * 1001/30 = 3599996.4 ms (floor)


@pytest.mark.parametrize("frame", [0, 1, 29, 30, 1799, 107_891])
def test_roundtrip_frame_ms_frame(frame):
    assert ms_to_frame(frame_to_ms(frame, NTSC), NTSC) in (frame, frame - 1)
    # o início do frame (ceil) sempre volta ao mesmo frame
    start_ms_ceil = -((-frame * 1000 * NTSC.denominator) // NTSC.numerator)
    assert ms_to_frame(start_ms_ceil, NTSC) == frame


def test_formatting():
    assert ms_to_srt(3_723_045) == "01:02:03,045"
    assert ms_to_clock(65_000) == "01:05"
    assert ms_to_clock(3_723_000) == "1:02:03"
    assert seconds_to_ms(1.2345) == 1234 or seconds_to_ms(1.2345) == 1235


def test_negative_rejected():
    with pytest.raises(ValueError):
        ms_to_frame(-1, NTSC)
