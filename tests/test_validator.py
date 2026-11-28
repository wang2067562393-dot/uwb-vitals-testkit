"""校验器测试：各异常类型的检出。"""
import pytest
from helpers import make_log, steady, varying

from uwb_vitals.parser import parse_text
from uwb_vitals.validator import validate


def _codes(findings):
    return {f.code for f in findings}


@pytest.mark.regression
def test_normal_has_no_findings(fw_spec):
    parsed = parse_text(make_log(varying(10)))
    assert validate(parsed, fw_spec) == []


@pytest.mark.regression
def test_out_of_range_breathing(fw_spec):
    entries = varying(10)
    entries[5] = (1.0, 0.10, 72)
    codes = _codes(validate(parse_text(make_log(entries)), fw_spec))
    assert "E_OUT_OF_RANGE_BR" in codes


@pytest.mark.regression
def test_out_of_range_heart(fw_spec):
    entries = varying(10)
    entries[7] = (1.0, 0.30, 130)
    codes = _codes(validate(parse_text(make_log(entries)), fw_spec))
    assert "E_OUT_OF_RANGE_HR" in codes


@pytest.mark.regression
def test_spike(fw_spec):
    entries = varying(10)
    entries[5] = (1.0, 0.48, 72)  # 0.30 -> 0.48，跳变 0.18 > 0.15
    codes = _codes(validate(parse_text(make_log(entries)), fw_spec))
    assert "W_SPIKE_BR" in codes


@pytest.mark.regression
def test_dropout(fw_spec):
    entries = varying(10)
    entries[5] = (6.0, 0.30, 72)  # 相邻间隔 6s > 3s
    codes = _codes(validate(parse_text(make_log(entries)), fw_spec))
    assert "E_DROPOUT" in codes


@pytest.mark.regression
def test_stuck(fw_spec):
    codes = _codes(validate(parse_text(make_log(steady(12))), fw_spec))
    assert "W_STUCK_BR" in codes
    assert "W_STUCK_HR" in codes


@pytest.mark.regression
def test_firmware_mismatch(fw_spec):
    text = make_log(varying(6), header="DEV=CX310 SN=UWB123 FW=v0.9.0")
    codes = _codes(validate(parse_text(text), fw_spec))
    assert "E_FW_MISMATCH" in codes


def test_firmware_not_checked_when_unspecified(default_spec):
    text = make_log(varying(6), header="DEV=CX310 SN=UWB123 FW=v0.9.0")
    codes = _codes(validate(parse_text(text), default_spec))
    assert "E_FW_MISMATCH" not in codes