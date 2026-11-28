"""测试规格（spec）：可从 JSON 覆盖的校验阈值。

默认值参考 CX310 生命体征测试场景：
- 呼吸频率 0.2~0.5 Hz
- 心率 60~100 bpm
- 采样间隔 1 s，超过 3 s 视为丢帧
- 相邻样本跳变：呼吸 >0.15 Hz 或心率 >25 bpm 视为跳变
- 连续 8 次不变视为卡值
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Optional

DEFAULT_SPEC = {
    "sampling_interval_s": 1.0,
    "max_gap_s": 3.0,
    "breathing_hz": {"min": 0.2, "max": 0.5, "max_delta": 0.15},
    "heart_bpm": {"min": 60, "max": 100, "max_delta": 25},
    "stuck": {"min_repeats": 8},
    "firmware": {"expected": None},
}


def _deep_update(base: dict, override: dict) -> dict:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_update(base[key], value)
        else:
            base[key] = value
    return base


def load_spec(path: Optional[str] = None) -> dict:
    """读取 spec：无路径返回默认值；有路径则深合并覆盖。"""
    spec = copy.deepcopy(DEFAULT_SPEC)
    if path:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        _deep_update(spec, data)
    return spec