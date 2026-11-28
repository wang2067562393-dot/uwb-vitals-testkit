"""测试公共夹具。"""
from __future__ import annotations

import pytest

from uwb_vitals.spec import load_spec


@pytest.fixture
def log_writer(tmp_path):
    def _write(name: str, text: str) -> str:
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    return _write


@pytest.fixture
def default_spec():
    return load_spec()


@pytest.fixture
def fw_spec():
    spec = load_spec()
    spec["firmware"]["expected"] = "v1.2.3"
    return spec