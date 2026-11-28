"""规格加载测试：默认值隔离与文件深合并。"""
import json

from uwb_vitals.spec import DEFAULT_SPEC, load_spec


def test_default_spec_is_isolated():
    first = load_spec()
    first["breathing_hz"]["min"] = 99.0
    second = load_spec()
    assert second["breathing_hz"]["min"] == 0.2
    assert DEFAULT_SPEC["breathing_hz"]["min"] == 0.2


def test_load_spec_file_deep_merge(tmp_path):
    path = tmp_path / "spec.json"
    path.write_text(
        json.dumps({"breathing_hz": {"max": 0.6}, "firmware": {"expected": "v1.2.3"}}),
        encoding="utf-8",
    )
    spec = load_spec(str(path))
    assert spec["breathing_hz"]["max"] == 0.6
    assert spec["breathing_hz"]["min"] == 0.2  # 未覆盖的键保留默认
    assert spec["firmware"]["expected"] == "v1.2.3"