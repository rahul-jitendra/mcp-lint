"""Command-line interface for mcp-lint."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from mcp_lint.linter import lint_path
from mcp_lint.models import LintReport, Severity


def _format_text(report: LintReport) -> str:
    """Format a LintReport as human-readable terminal output."""
    lines: list[str] = []
    for finding in report.findings:
        location = finding.file_path or "<memory>"
        field = f" ({finding.field_path})" if finding.field_path else ""
        lines.append(
            f"[{finding.severity.value.upper()}] {finding.rule_id} "
            f"{location} :: {finding.tool_name}{field} - {finding.message}"
        )

    summary = (
        f"Scanned {report.files_scanned} file(s), {report.tools_scanned} tool(s): "
        f"{report.error_count} error(s), {report.warning_count} warning(s)."
    )
    lines.append(summary)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="mcp-lint",
        description="Static analyzer and security linter for MCP tool schemas.",
    )
    parser.add_argument(
        "target",
        type=Path,
        help="Path to an MCP JSON file or directory of JSON files.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as failures (exit code 1 if any warning exists).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning exit code 0 on pass or 1 on lint failure."""
    parser = build_parser()
    args = parser.parse_args(argv)
    report = lint_path(args.target)

    if args.format == "json":
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(_format_text(report))

    if report.error_count > 0:
        return 1
    if args.strict and any(f.severity == Severity.WARNING for f in report.findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
