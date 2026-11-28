"""数据模型：日志元信息、生命体征样本、问题项与报告。"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class SessionMeta:
    """一次测试会话的元信息（来自日志头部 DEV/SN/FW 行）。"""

    device: Optional[str] = None
    serial: Optional[str] = None
    firmware: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


@dataclass
class VitalSample:
    """一条生命体征样本：呼吸频率(Hz) + 心率(bpm)。"""

    timestamp: datetime
    breathing_hz: float
    heart_bpm: float
    line_no: int


@dataclass
class Finding:
    """一个测试问题项。severity 取 "error"（不通过）或 "warn"（告警）。"""

    code: str
    severity: str
    message: str
    line_no: Optional[int] = None
    timestamp: Optional[datetime] = None


@dataclass
class ParseResult:
    meta: SessionMeta
    samples: list[VitalSample]
    findings: list[Finding] = field(default_factory=list)


@dataclass
class Report:
    meta: SessionMeta
    spec: dict
    sample_count: int
    duration_s: float
    findings: list[Finding]
    parse_findings: list[Finding]

    @property
    def all_findings(self) -> list[Finding]:
        return self.findings + self.parse_findings

    @property
    def passed(self) -> bool:
        """无 error 级问题即判定通过。"""
        return not any(f.severity == "error" for f in self.all_findings)