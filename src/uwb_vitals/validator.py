"""规格校验与异常检测。

检测项：
- E_FW_MISMATCH       固件版本与期望不符（error）
- E_OUT_OF_RANGE_BR   呼吸频率超范围（error）
- E_OUT_OF_RANGE_HR   心率超范围（error）
- W_SPIKE_BR/HR       相邻样本跳变过大（warn）
- E_DROPOUT           相邻样本间隔超过 max_gap（error）
- W_STUCK_BR/HR       连续多次取值不变，疑似卡值（warn）
"""
from __future__ import annotations

from .models import Finding, ParseResult


def validate(parsed: ParseResult, spec: dict) -> list[Finding]:
    findings: list[Finding] = []
    samples = parsed.samples
    br_cfg = spec.get("breathing_hz", {})
    hr_cfg = spec.get("heart_bpm", {})

    expected_fw = (spec.get("firmware") or {}).get("expected")
    if expected_fw and parsed.meta.firmware and parsed.meta.firmware != expected_fw:
        findings.append(
            Finding(
                "E_FW_MISMATCH",
                "error",
                f"固件版本不符: 期望 {expected_fw}, 实际 {parsed.meta.firmware}",
            )
        )

    for sample in samples:
        _check_range(sample, sample.breathing_hz, br_cfg, "E_OUT_OF_RANGE_BR", "呼吸频率 Hz", findings)
        _check_range(sample, sample.heart_bpm, hr_cfg, "E_OUT_OF_RANGE_HR", "心率 bpm", findings)

    for prev, cur in zip(samples, samples[1:]):
        _check_spike(cur, cur.breathing_hz - prev.breathing_hz, br_cfg.get("max_delta"), "W_SPIKE_BR", "呼吸频率", findings)
        _check_spike(cur, cur.heart_bpm - prev.heart_bpm, hr_cfg.get("max_delta"), "W_SPIKE_HR", "心率", findings)

    max_gap = spec.get("max_gap_s", 3.0)
    for prev, cur in zip(samples, samples[1:]):
        gap = (cur.timestamp - prev.timestamp).total_seconds()
        if gap > max_gap:
            findings.append(
                Finding(
                    "E_DROPOUT",
                    "error",
                    f"数据丢帧: 相邻样本间隔 {gap:.2f}s 超过阈值 {max_gap}s",
                    line_no=cur.line_no,
                    timestamp=cur.timestamp,
                )
            )

    min_repeats = (spec.get("stuck") or {}).get("min_repeats", 8)
    _check_stuck(samples, "breathing_hz", min_repeats, "W_STUCK_BR", "呼吸频率", findings)
    _check_stuck(samples, "heart_bpm", min_repeats, "W_STUCK_HR", "心率", findings)

    return findings


def _check_range(sample, value: float, cfg: dict, code: str, label: str, findings: list[Finding]) -> None:
    low, high = cfg.get("min"), cfg.get("max")
    if (low is not None and value < low) or (high is not None and value > high):
        findings.append(
            Finding(
                code,
                "error",
                f"{label} 超范围: {value} (允许 {low}~{high})",
                line_no=sample.line_no,
                timestamp=sample.timestamp,
            )
        )


def _check_spike(sample, delta: float, max_delta, code: str, label: str, findings: list[Finding]) -> None:
    if max_delta is not None and abs(delta) > max_delta:
        findings.append(
            Finding(
                code,
                "warn",
                f"{label} 跳变过大: Δ={delta:+.3f} (阈值 {max_delta})",
                line_no=sample.line_no,
                timestamp=sample.timestamp,
            )
        )


def _check_stuck(samples, attr: str, min_repeats: int, code: str, label: str, findings: list[Finding]) -> None:
    run = 1
    for prev, cur in zip(samples, samples[1:]):
        if getattr(cur, attr) == getattr(prev, attr):
            run += 1
            if run == min_repeats:
                findings.append(
                    Finding(
                        code,
                        "warn",
                        f"{label} 连续 {run} 次不变 (卡值): {getattr(cur, attr)}",
                        line_no=cur.line_no,
                        timestamp=cur.timestamp,
                    )
                )
        else:
            run = 1