"""Core file/directory scanning and linting orchestration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcp_lint.models import Finding, LintReport, Severity
from mcp_lint.rules import check_duplicate_names, check_tool


def extract_tools(payload: Any) -> list[dict[str, Any]]:
    """Normalize supported MCP JSON shapes into a list of tool dictionaries."""
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if isinstance(payload, dict):
        if isinstance(payload.get("tools"), list):
            return [item for item in payload["tools"] if isinstance(item, dict)]
        if "name" in payload or "inputSchema" in payload:
            return [payload]
    raise ValueError(
        "Unsupported MCP JSON structure. Expected a tool object, a list of tools, "
        "or an object containing a 'tools' array."
    )


def lint_tools(tools: list[dict[str, Any]], file_path: str = "") -> LintReport:
    """Lint an in-memory list of MCP tool dictionaries."""
    report = LintReport(files_scanned=1 if file_path else 0, tools_scanned=len(tools))
    report.findings.extend(check_duplicate_names(tools, file_path=file_path))
    for tool in tools:
        report.findings.extend(check_tool(tool, file_path=file_path))
    return report


def lint_file(path: Path) -> LintReport:
    """Load and lint a single JSON file containing MCP tool definitions."""
    file_str = str(path)
    try:
        raw_text = path.read_text(encoding="utf-8")
        payload = json.loads(raw_text)
        tools = extract_tools(payload)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return LintReport(
            files_scanned=1,
            tools_scanned=0,
            findings=[
                Finding(
                    rule_id="MCP000",
                    severity=Severity.ERROR,
                    message=f"Failed to parse MCP definition: {exc}",
                    tool_name="<file>",
                    file_path=file_str,
                )
            ],
        )

    return lint_tools(tools, file_path=file_str)


def lint_path(target: Path) -> LintReport:
    """Lint a single JSON file or recursively scan a directory for *.json files."""
    if target.is_file():
        return lint_file(target)

    if not target.is_dir():
        return LintReport(
            files_scanned=0,
            tools_scanned=0,
            findings=[
                Finding(
                    rule_id="MCP000",
                    severity=Severity.ERROR,
                    message=f"Path does not exist: {target}",
                    tool_name="<file>",
                    file_path=str(target),
                )
            ],
        )

    combined = LintReport()
    for json_file in sorted(target.rglob("*.json")):
        file_report = lint_file(json_file)
        combined.files_scanned += file_report.files_scanned
        combined.tools_scanned += file_report.tools_scanned
        combined.findings.extend(file_report.findings)
    return combined
