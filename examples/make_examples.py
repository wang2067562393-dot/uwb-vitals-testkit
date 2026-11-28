"""生成示例日志与规格文件，便于快速演示工具效果。

运行：python examples/make_examples.py
会在 examples/logs/ 下生成若干日志，在 examples/ 下生成 spec.json。
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
LOGS = ROOT / "logs"
BASE = datetime(2026, 3, 1, 10, 0, 0)


def fmt(ts: datetime) -> str:
    return ts.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def build(entries, header="DEV=CX310 SN=UWB123 FW=v1.2.3", start=BASE, interval=1.0):
    """entries: [(br, hr), ...]；interval 为相邻样本秒数。"""
    lines = [f"[{fmt(start)}] {header}"]
    ts = start
    for i, (br, hr) in enumerate(entries):
        if i > 0:
            ts = ts + timedelta(seconds=interval)
        lines.append(f"[{fmt(ts)}] BR={br}Hz HR={hr}bpm")
    return "\n".join(lines) + "\n"


def normal(n=12):
    entries = []
    for i in range(n):
        br = round(0.30 + 0.02 * ((i % 5) - 2) / 2, 3)
        hr = 72 + (i % 4)
        entries.append((br, hr))
    return build(entries)


def out_of_range(n=12):
    entries = [(0.30, 72)] * n
    entries[5] = (0.10, 72)   # 呼吸频率低于 0.2
    entries[8] = (0.30, 135)  # 心率高于 100
    return build(entries)


def dropout(n=12):
    # 在第 5 条与第 6 条之间插入 6 秒空档（> max_gap 3s）
    lines = [f"[{fmt(BASE)}] DEV=CX310 SN=UWB123 FW=v1.2.3"]
    ts = BASE
    for i in range(n):
        if i > 0:
            ts = ts + timedelta(seconds=6.0 if i == 6 else 1.0)
        lines.append(f"[{fmt(ts)}] BR={round(0.30 + 0.01 * (i % 3), 3)}Hz HR={72 + i % 3}bpm")
    return "\n".join(lines) + "\n"


def stuck(n=14):
    entries = [(0.30, 72)] * n
    return build(entries)


def firmware_mismatch(n=8):
    lines = [f"[{fmt(BASE)}] DEV=CX310 SN=UWB123 FW=v0.9.0"]
    ts = BASE
    for i in range(n):
        if i > 0:
            ts = ts + timedelta(seconds=1.0)
        lines.append(f"[{fmt(ts)}] BR={round(0.30 + 0.01 * (i % 3), 3)}Hz HR={72 + i % 3}bpm")
    return "\n".join(lines) + "\n"


def main() -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    outputs = {
        "normal.log": normal(),
        "out_of_range.log": out_of_range(),
        "dropout.log": dropout(),
        "stuck.log": stuck(),
        "firmware_mismatch.log": firmware_mismatch(),
    }
    for name, text in outputs.items():
        (LOGS / name).write_text(text, encoding="utf-8")
    spec = {
        "sampling_interval_s": 1.0,
        "max_gap_s": 3.0,
        "breathing_hz": {"min": 0.2, "max": 0.5, "max_delta": 0.15},
        "heart_bpm": {"min": 60, "max": 100, "max_delta": 25},
        "stuck": {"min_repeats": 8},
        "firmware": {"expected": "v1.2.3"},
    }
    (ROOT / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已生成 {len(outputs)} 个日志 -> {LOGS}")
    print(f"已生成 spec.json -> {ROOT / 'spec.json'}")


if __name__ == "__main__":
    main()