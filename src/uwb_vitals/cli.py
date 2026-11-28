"""命令行入口：uwb-vitals analyze <logs...>。"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .parser import parse_file
from .report import build_report, to_html, to_json, to_markdown
from .spec import load_spec
from .validator import validate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uwb-vitals", description="UWB 生命体征串口日志自动化测试与报告工具"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    analyze = sub.add_parser("analyze", help="分析一个或多个日志并生成报告")
    analyze.add_argument("logs", nargs="+", help="日志文件路径")
    analyze.add_argument("--spec", default=None, help="规格 JSON 路径（覆盖默认阈值）")
    analyze.add_argument("--out-dir", default="reports", help="报告输出目录")
    analyze.add_argument("--formats", default="json,md,html", help="逗号分隔: json,md,html")
    analyze.add_argument(
        "--fail-on",
        choices=["error", "warn", "never"],
        default="error",
        help="何种级别导致非零退出码（默认 error）",
    )
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "analyze":
        return _cmd_analyze(args)
    return 2


def _cmd_analyze(args) -> int:
    spec = load_spec(args.spec)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    formats = [f.strip().lower() for f in args.formats.split(",") if f.strip()]

    exit_code = 0
    for log in args.logs:
        parsed = parse_file(log)
        findings = validate(parsed, spec)
        report = build_report(parsed, spec, findings)
        stem = Path(log).stem

        if "json" in formats:
            (out_dir / f"{stem}.json").write_text(to_json(report), encoding="utf-8")
        if "md" in formats:
            (out_dir / f"{stem}.md").write_text(to_markdown(report), encoding="utf-8")
        if "html" in formats:
            (out_dir / f"{stem}.html").write_text(to_html(report), encoding="utf-8")

        status = "PASS" if report.passed else "FAIL"
        total = len(report.all_findings)
        print(f"[{status}] {log}: 样本 {report.sample_count}, 问题 {total}")

        if args.fail_on == "never":
            continue
        if args.fail_on == "warn":
            if any(f.severity in ("warn", "error") for f in report.all_findings):
                exit_code = 1
        else:
            if not report.passed:
                exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())