"""报告生成：JSON / Markdown / HTML 三种格式。"""
from __future__ import annotations

import html as _html
import json

from .models import ParseResult, Report


def build_report(parsed: ParseResult, spec: dict, findings) -> Report:
    duration = 0.0
    if parsed.meta.start_time and parsed.meta.end_time:
        duration = (parsed.meta.end_time - parsed.meta.start_time).total_seconds()
    return Report(
        meta=parsed.meta,
        spec=spec,
        sample_count=len(parsed.samples),
        duration_s=duration,
        findings=list(findings),
        parse_findings=list(parsed.findings),
    )


def _summary_counts(report: Report) -> dict:
    counts: dict = {}
    for finding in report.all_findings:
        counts[finding.code] = counts.get(finding.code, 0) + 1
    return counts


def _status(report: Report) -> str:
    return "PASS" if report.passed else "FAIL"


def to_json(report: Report) -> str:
    meta = report.meta
    return json.dumps(
        {
            "passed": report.passed,
            "meta": {
                "device": meta.device,
                "serial": meta.serial,
                "firmware": meta.firmware,
                "start_time": meta.start_time.isoformat() if meta.start_time else None,
                "end_time": meta.end_time.isoformat() if meta.end_time else None,
            },
            "sample_count": report.sample_count,
            "duration_s": report.duration_s,
            "summary": _summary_counts(report),
            "findings": [
                {
                    "code": f.code,
                    "severity": f.severity,
                    "message": f.message,
                    "line_no": f.line_no,
                    "timestamp": f.timestamp.isoformat() if f.timestamp else None,
                }
                for f in report.all_findings
            ],
        },
        ensure_ascii=False,
        indent=2,
    )


def to_markdown(report: Report) -> str:
    status = _status(report)
    counts = _summary_counts(report)
    lines = [f"# UWB 生命体征测试报告 — {status}", ""]
    lines.append(
        f"- 设备: {report.meta.device or '-'}  序列号: {report.meta.serial or '-'}  固件: {report.meta.firmware or '-'}"
    )
    lines.append(f"- 样本数: {report.sample_count}  时长: {report.duration_s:.1f}s")
    lines.append("")
    lines.append("## 结论")
    lines.append(f"- 结果: **{status}**")
    if counts:
        lines.append("- 问题统计: " + ", ".join(f"{k}×{v}" for k, v in sorted(counts.items())))
    else:
        lines.append("- 问题统计: 无")
    if report.all_findings:
        lines.append("")
        lines.append("## 问题明细")
        lines.append("")
        lines.append("| 级别 | 代码 | 行号 | 描述 |")
        lines.append("| --- | --- | --- | --- |")
        for f in report.all_findings:
            lines.append(f"| {f.severity} | {f.code} | {f.line_no or '-'} | {f.message} |")
    return "\n".join(lines) + "\n"


def to_html(report: Report) -> str:
    status = _status(report)
    color = "#2a7ab9" if report.passed else "#c0392b"
    counts = _summary_counts(report)
    counts_text = ", ".join(f"{k}×{v}" for k, v in sorted(counts.items())) or "无"
    rows = []
    for f in report.all_findings:
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (_html.escape(f.severity), _html.escape(f.code), f.line_no or "-", _html.escape(f.message))
        )
    rows_html = "\n".join(rows) or "<tr><td colspan='4'>无问题</td></tr>"
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<title>UWB 生命体征测试报告</title>
<style>
body{{font-family:"Microsoft YaHei",sans-serif;color:#333;margin:24px;}}
.banner{{background:{color};color:#fff;padding:12px 16px;border-radius:6px;font-size:20px;font-weight:bold;}}
.meta{{margin-top:12px;font-size:13px;color:#555;line-height:1.6;}}
table{{border-collapse:collapse;width:100%;margin-top:12px;font-size:13px;}}
th,td{{border:1px solid #d9dee3;padding:6px 8px;text-align:left;}}
th{{background:#eef4fa;color:#2a7ab9;}}
</style></head><body>
<div class="banner">UWB 生命体征测试报告 — {status}</div>
<div class="meta">设备: {_html.escape(report.meta.device or '-')} · 序列号: {_html.escape(report.meta.serial or '-')} · 固件: {_html.escape(report.meta.firmware or '-')}<br>
样本数: {report.sample_count} · 时长: {report.duration_s:.1f}s · 问题统计: {_html.escape(counts_text)}</div>
<h3>问题明细</h3>
<table><thead><tr><th>级别</th><th>代码</th><th>行号</th><th>描述</th></tr></thead>
<tbody>
{rows_html}
</tbody></table>
</body></html>
"""