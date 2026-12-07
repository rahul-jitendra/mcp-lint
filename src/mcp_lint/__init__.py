"""mcp_lint: Static analyzer and security linter for MCP tool schemas."""

from mcp_lint.linter import lint_file, lint_path, lint_tools
from mcp_lint.models import Finding, LintReport, Severity

__all__ = [
    "Finding",
    "LintReport",
    "Severity",
    "lint_file",
    "lint_path",
    "lint_tools",
]

__version__ = "0.1.0"
