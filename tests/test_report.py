"""报告生成测试：JSON / Markdown / HTML。"""
import json

from helpers import make_log, varying

from uwb_vitals.parser import parse_text
from uwb_vitals.report import build_report, to_html, to_json, to_markdown
from uwb_vitals.validator import validate


def _report(spec, text):
    parsed = parse_text(text)
    return build_report(parsed, spec, validate(parsed, spec))


def test_pass_report_json(fw_spec):
    report = _report(fw_spec, make_log(varying(8)))
    data = json.loads(to_json(report))
    assert data["passed"] is True
    assert data["sample_count"] == 8
    assert data["findings"] == []


def test_fail_report_markdown_and_html(fw_spec):
    text = make_log(varying(8), header="DEV=CX310 SN=UWB123 FW=v0.9.0")
    report = _report(fw_spec, text)
    assert report.passed is False
    assert "FAIL" in to_markdown(report)
    assert "E_FW_MISMATCH" in to_markdown(report)
    assert "FAIL" in to_html(report)
    assert "E_FW_MISMATCH" in to_html(report)