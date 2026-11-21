from studio import doctor
from studio.cli import main


def test_report_shape():
    report = doctor.run()
    assert set(report) == {"ok", "checks"}
    names = [c["name"] for c in report["checks"]]
    assert "ffmpeg" in names and "hyperframes" in names
    assert "whisper:analysis" in names and "whisper:captions" in names
    assert all(c["status"] in {doctor.OK, doctor.WARN, doctor.FAIL} for c in report["checks"])


def test_ok_is_false_only_with_fail():
    report = doctor.run()
    has_fail = any(c["status"] == doctor.FAIL for c in report["checks"])
    assert report["ok"] is (not has_fail)


def test_cli_json(capsys):
    code = main(["doctor", "--json"])
    out = capsys.readouterr().out
    assert out.lstrip().startswith("{")
    assert code in (0, 1)
