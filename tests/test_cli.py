"""命令行测试：退出码与报告文件。"""
from helpers import make_log, varying

from uwb_vitals.cli import main


def test_cli_pass_exit_zero_and_writes_reports(log_writer, tmp_path):
    log = log_writer("normal.log", make_log(varying(8)))
    out = tmp_path / "rep"
    code = main(["analyze", log, "--out-dir", str(out), "--formats", "json,md,html"])
    assert code == 0
    assert (out / "normal.json").exists()
    assert (out / "normal.md").exists()
    assert (out / "normal.html").exists()


def test_cli_fail_exit_one_on_error(log_writer, tmp_path):
    entries = varying(8)
    entries[4] = (1.0, 0.10, 72)  # 呼吸频率超范围 -> error
    log = log_writer("bad.log", make_log(entries))
    code = main(["analyze", log, "--out-dir", str(tmp_path / "r"), "--formats", "json"])
    assert code == 1


def test_cli_fail_on_never_forces_zero(log_writer, tmp_path):
    entries = varying(8)
    entries[4] = (1.0, 0.10, 72)
    log = log_writer("bad.log", make_log(entries))
    code = main(
        ["analyze", log, "--out-dir", str(tmp_path / "r"), "--formats", "json", "--fail-on", "never"]
    )
    assert code == 0