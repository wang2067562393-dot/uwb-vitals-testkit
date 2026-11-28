"""解析器测试。"""
from helpers import make_log, steady

from uwb_vitals.parser import parse_file, parse_text


def test_parse_header_and_samples():
    parsed = parse_text(make_log(steady(3)))
    assert parsed.meta.device == "CX310"
    assert parsed.meta.serial == "UWB123"
    assert parsed.meta.firmware == "v1.2.3"
    assert len(parsed.samples) == 3
    assert parsed.meta.start_time <= parsed.meta.end_time
    assert parsed.samples[0].breathing_hz == 0.30
    assert parsed.samples[0].heart_bpm == 72


def test_parse_ignores_irrelevant_lines():
    text = make_log(steady(2)) + "some random debug line\n"
    parsed = parse_text(text)
    assert len(parsed.samples) == 2
    assert parsed.findings == []


def test_malformed_sample_records_error():
    text = (
        "[2026-03-01 10:00:00.000] DEV=CX310 SN=UWB123 FW=v1.2.3\n"
        "[2026-03-01 10:00:00.000] BR=abc Hz HR=x bpm\n"
        "[2026-03-01 10:00:01.000] BR=0.31Hz HR=73bpm\n"
    )
    parsed = parse_text(text)
    assert len(parsed.samples) == 1
    assert any(f.code == "E_PARSE_ERROR" for f in parsed.findings)


def test_sample_without_timestamp_is_error():
    parsed = parse_text("DEV=CX310 SN=UWB123 FW=v1.2.3\nBR=0.31Hz HR=73bpm\n")
    assert len(parsed.samples) == 0
    assert any(f.code == "E_PARSE_ERROR" for f in parsed.findings)


def test_parse_file(log_writer):
    path = log_writer("a.log", make_log(steady(2)))
    parsed = parse_file(path)
    assert len(parsed.samples) == 2