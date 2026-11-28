"""串口日志解析：把文本日志解析为会话元信息 + 生命体征样本。

日志格式约定（每行可带时间戳前缀）：

    [2026-03-01 10:00:00.000] DEV=CX310 SN=UWB123 FW=v1.2.3
    [2026-03-01 10:00:00.000] BR=0.30Hz HR=72bpm
    [2026-03-01 10:00:01.000] BR=0.31Hz HR=73bpm

- 含 DEV= 的行视为头部，解析，设备/序列号/固件。
- 含 BR=/HR= 的行视为样本；无法解析时记录 E_PARSE_ERROR。
- 其他行忽略。
"""
from __future__ import annotations

import re
from datetime import datetime
from typing import Iterable

from .models import Finding, ParseResult, SessionMeta, VitalSample

_TS_RE = re.compile(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3})\]")
_SAMPLE_RE = re.compile(r"BR=([0-9]*\.?[0-9]+)\s*Hz\s+HR=([0-9]+)\s*bpm", re.IGNORECASE)
_HEADER_KV_RE = re.compile(r"(\w+)=(\S+)")


def _parse_ts(match: re.Match) -> datetime:
    return datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S.%f")


def parse_lines(lines: Iterable[str]) -> ParseResult:
    meta = SessionMeta()
    samples: list[VitalSample] = []
    findings: list[Finding] = []

    for line_no, raw in enumerate(lines, start=1):
        line = raw.rstrip("\n")
        if not line.strip():
            continue

        ts_match = _TS_RE.search(line)
        ts = _parse_ts(ts_match) if ts_match else None
        body = line[ts_match.end():].strip() if ts_match else line.strip()

        if body.upper().startswith("DEV="):
            for key, value in _HEADER_KV_RE.findall(body):
                upper = key.upper()
                if upper == "DEV":
                    meta.device = value
                elif upper == "SN":
                    meta.serial = value
                elif upper == "FW":
                    meta.firmware = value
            if ts is not None and meta.start_time is None:
                meta.start_time = ts
            continue

        if "BR=" in body.upper() or "HR=" in body.upper():
            match = _SAMPLE_RE.search(body)
            if match is None or ts is None:
                findings.append(
                    Finding(
                        "E_PARSE_ERROR",
                        "error",
                        f"无法解析的样例行: {body!r}",
                        line_no=line_no,
                        timestamp=ts,
                    )
                )
                continue
            try:
                breathing = float(match.group(1))
                heart = float(match.group(2))
            except ValueError:
                findings.append(
                    Finding(
                        "E_PARSE_ERROR",
                        "error",
                        f"数值解析失败: {body!r}",
                        line_no=line_no,
                        timestamp=ts,
                    )
                )
                continue
            samples.append(
                VitalSample(
                    timestamp=ts,
                    breathing_hz=breathing,
                    heart_bpm=heart,
                    line_no=line_no,
                )
            )
            if meta.start_time is None:
                meta.start_time = ts
            meta.end_time = ts

    if samples:
        meta.start_time = meta.start_time or samples[0].timestamp
        meta.end_time = samples[-1].timestamp

    return ParseResult(meta=meta, samples=samples, findings=findings)


def parse_text(text: str) -> ParseResult:
    return parse_lines(text.splitlines())


def parse_file(path: str) -> ParseResult:
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return parse_lines(handle.readlines())