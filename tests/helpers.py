"""测试用日志构造器。"""
from __future__ import annotations

from datetime import datetime, timedelta

BASE = datetime(2026, 3, 1, 10, 0, 0)


def _fmt(ts: datetime) -> str:
    return ts.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def make_log(entries, header="DEV=CX310 SN=UWB123 FW=v1.2.3", start=BASE):
    """entries: [(dt, br, hr), ...]，dt 为相对上一条的秒数（首条忽略）。"""
    lines = [f"[{_fmt(start)}] {header}"] if header else []
    ts = start
    for i, (dt, br, hr) in enumerate(entries):
        if i > 0:
            ts = ts + timedelta(seconds=dt)
        lines.append(f"[{_fmt(ts)}] BR={br}Hz HR={hr}bpm")
    return "\n".join(lines) + "\n"


def steady(n=10, br=0.30, hr=72, dt=1.0):
    """全部相同的样本（用于触发卡值）。"""
    return [(dt, br, hr) for _ in range(n)]


def varying(n=10, base_br=0.30, base_hr=72):
    """小幅变化的正常样本（无超范围/跳变/卡值）。"""
    entries = []
    for i in range(n):
        br = round(base_br + 0.01 * ((i % 5) - 2), 3)
        hr = base_hr + (i % 4)
        entries.append((1.0, br, hr))
    return entries