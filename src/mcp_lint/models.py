"""Data models for mcp-lint findings and reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    """Severity level for a lint finding."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class Finding:
    """Represents a single lint issue discovered in an MCP tool definition."""

    rule_id: str
    severity: Severity
    message: str
    tool_name: str
    field_path: str = ""
    file_path: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize finding to a JSON-compatible dictionary."""
        data = asdict(self)
        data["severity"] = self.severity.value
        return data


@dataclass
class LintReport:
    """Aggregated lint results across one or more MCP definition files."""

    files_scanned: int = 0
    tools_scanned: int = 0
    findings: list[Finding] = field(default_factory=list)

    @property
    def error_count(self) -> int:
        """Return total number of error-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        """Return total number of warning-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.WARNING)

    @property
    def passed(self) -> bool:
        """Return True when no error-level findings are present."""
        return self.error_count == 0

    def to_dict(self) -> dict[str, Any]:
        """Serialize report to a JSON-compatible dictionary."""
        return {
            "files_scanned": self.files_scanned,
            "tools_scanned": self.tools_scanned,
            "errors": self.error_count,
            "warnings": self.warning_count,
            "passed": self.passed,
            "findings": [f.to_dict() for f in self.findings],
        }
