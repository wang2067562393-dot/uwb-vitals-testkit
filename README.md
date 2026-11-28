# uwb-vitals-testkit

UWB 生命体征串口日志的**自动化测试与报告工具**：解析测试日志 → 按规格校验 → 检测异常（超范围 / 跳变 / 丢帧 / 卡值 / 固件不符）→ 批量生成 JSON / Markdown / HTML 测试报告，并提供 CLI 与 CI 覆盖率门禁。

> 本项目为个人开源复现，基于 CX310 UWB 雷达生命体征测试中的真实串口日志处理场景整理而来，非公司交付物。

## 为什么做它

在 UWB 雷达生命体征（呼吸 / 心率）测试中，测试数据以串口日志形式产出，人工逐条核对「呼吸频率是否在 0.2~0.5Hz、心率是否异常、是否丢帧、是否卡值、固件版本是否匹配」既慢又易漏。本工具把这套判定自动化、可复算，并可接入 CI 做回归。

## 快速开始

```bash
# 安装（含测试依赖）
python -m pip install -e ".[dev]"

# 生成示例日志与规格
python examples/make_examples.py

# 分析示例日志并生成报告（reports/ 下）
uwb-vitals analyze examples/logs/*.log --spec examples/spec.json --out-dir reports

# 运行测试 + 覆盖率门禁
pytest --cov=uwb_vitals --cov-report=term-missing --cov-fail-under=85
```

CLI 退出码：默认 `--fail-on error`，任一 error 级问题返回 1（便于 CI 判失败）；`--fail-on never` 恒返回 0。

## 日志格式

```
[2026-03-01 10:00:00.000] DEV=CX310 SN=UWB123 FW=v1.2.3
[2026-03-01 10:00:00.000] BR=0.30Hz HR=72bpm
[2026-03-01 10:00:01.000] BR=0.31Hz HR=73bpm
```

## 检测项

| 代码 | 级别 | 含义 |
| --- | --- | --- |
| E_PARSE_ERROR | error | 样例行无法解析 |
| E_OUT_OF_RANGE_BR/HR | error | 呼吸频率 / 心率超范围 |
| W_SPIKE_BR/HR | warn | 相邻样本跳变过大 |
| E_DROPOUT | error | 相邻样本间隔超过阈值（丢帧） |
| W_STUCK_BR/HR | warn | 连续多次取值不变（卡值） |
| E_FW_MISMATCH | error | 固件版本与期望不符 |

阈值均可通过 `--spec` 传入的 JSON 覆盖，见 `examples/spec.json`。

## 项目结构

```
src/uwb_vitals/
  models.py     数据模型（元信息 / 样本 / 问题 / 报告）
  parser.py     日志解析
  spec.py       规格加载（默认值 + JSON 深合并）
  validator.py  规格校验与异常检测
  report.py     JSON / Markdown / HTML 报告
  cli.py        argparse CLI
tests/          pytest 用例（fixtures / 参数化 / marker）
examples/       示例日志与规格生成脚本
```

## 技能点（面向测试开发）

- 测试工具开发：日志解析 + 规则校验 + 报告生成 + CLI
- pytest：fixture、参数化、marker（smoke/regression/slow）、覆盖率门禁
- CI：GitHub Actions 多 Python 版本矩阵 + `--cov-fail-under`

## 许可

MIT