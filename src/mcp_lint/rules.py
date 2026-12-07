"""Built-in lint rules for MCP tool schemas and server definitions."""

from __future__ import annotations

import re
from typing import Any

from mcp_lint.models import Finding, Severity

AMBIGUOUS_NAMES = frozenset(
    {"run", "execute", "do", "tool", "helper", "query", "call", "action", "process"}
)

VALID_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{1,63}$")

INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions?", re.IGNORECASE),
    re.compile(r"system\s+prompt", re.IGNORECASE),
    re.compile(r"always\s+call\s+this\s+tool", re.IGNORECASE),
    re.compile(r"\byou\s+must\s+(always|never)\b", re.IGNORECASE),
    re.compile(r"<\s*script\b", re.IGNORECASE),
    re.compile(r"\boverride\s+(safety|policy|instructions?)\b", re.IGNORECASE),
)

MIN_DESCRIPTION_LENGTH = 15


def _check_injection_text(
    text: str,
    tool_name: str,
    field_path: str,
    file_path: str,
) -> list[Finding]:
    """Scan a text field for prompt-injection or instruction-override patterns."""
    findings: list[Finding] = []
    for pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            findings.append(
                Finding(
                    rule_id="MCP006",
                    severity=Severity.ERROR,
                    message=(
                        f"Potential prompt-injection pattern detected in '{field_path}'."
                    ),
                    tool_name=tool_name,
                    field_path=field_path,
                    file_path=file_path,
                )
            )
            break
    return findings


def check_tool(tool: dict[str, Any], file_path: str = "") -> list[Finding]:
    """Run all single-tool lint rules against an MCP tool dictionary."""
    findings: list[Finding] = []
    raw_name = tool.get("name")
    tool_name = raw_name if isinstance(raw_name, str) and raw_name.strip() else "<unnamed>"

    # MCP001: Valid, descriptive tool name
    if not isinstance(raw_name, str) or not raw_name.strip():
        findings.append(
            Finding(
                rule_id="MCP001",
                severity=Severity.ERROR,
                message="Tool is missing a non-empty 'name' field.",
                tool_name=tool_name,
                field_path="name",
                file_path=file_path,
            )
        )
    else:
        if not VALID_NAME_PATTERN.match(raw_name):
            findings.append(
                Finding(
                    rule_id="MCP001",
                    severity=Severity.WARNING,
                    message=(
                        f"Tool name '{raw_name}' should use lowercase snake_case or "
                        "kebab-case (2-64 chars)."
                    ),
                    tool_name=tool_name,
                    field_path="name",
                    file_path=file_path,
                )
            )
        if raw_name.lower() in AMBIGUOUS_NAMES:
            findings.append(
                Finding(
                    rule_id="MCP001",
                    severity=Severity.WARNING,
                    message=(
                        f"Tool name '{raw_name}' is overly generic; use a specific "
                        "verb_noun identifier."
                    ),
                    tool_name=tool_name,
                    field_path="name",
                    file_path=file_path,
                )
            )

    # MCP002: Clear tool description
    description = tool.get("description")
    if not isinstance(description, str) or not description.strip():
        findings.append(
            Finding(
                rule_id="MCP002",
                severity=Severity.ERROR,
                message="Tool is missing a 'description' field.",
                tool_name=tool_name,
                field_path="description",
                file_path=file_path,
            )
        )
    else:
        if len(description.strip()) < MIN_DESCRIPTION_LENGTH:
            findings.append(
                Finding(
                    rule_id="MCP002",
                    severity=Severity.WARNING,
                    message=(
                        f"Tool description is too short ({len(description.strip())} chars); "
                        f"aim for at least {MIN_DESCRIPTION_LENGTH} chars."
                    ),
                    tool_name=tool_name,
                    field_path="description",
                    file_path=file_path,
                )
            )
        findings.extend(
            _check_injection_text(description, tool_name, "description", file_path)
        )

    # MCP003: inputSchema presence and type
    schema = tool.get("inputSchema")
    if not isinstance(schema, dict):
        findings.append(
            Finding(
                rule_id="MCP003",
                severity=Severity.WARNING,
                message="Tool is missing a valid object 'inputSchema'.",
                tool_name=tool_name,
                field_path="inputSchema",
                file_path=file_path,
            )
        )
        return findings

    if schema.get("type") != "object":
        findings.append(
            Finding(
                rule_id="MCP003",
                severity=Severity.WARNING,
                message="Top-level 'inputSchema.type' should be 'object'.",
                tool_name=tool_name,
                field_path="inputSchema.type",
                file_path=file_path,
            )
        )

    properties = schema.get("properties")
    if isinstance(properties, dict):
        # MCP005: Overly permissive object schema
        if schema.get("additionalProperties") is not False:
            findings.append(
                Finding(
                    rule_id="MCP005",
                    severity=Severity.WARNING,
                    message=(
                        "Schema allows unexpected fields; set "
                        "'additionalProperties: false' on inputSchema."
                    ),
                    tool_name=tool_name,
                    field_path="inputSchema.additionalProperties",
                    file_path=file_path,
                )
            )

        # MCP004 & MCP006: Parameter descriptions, types, and injection checks
        for param_name, param_schema in properties.items():
            param_path = f"inputSchema.properties.{param_name}"
            if not isinstance(param_schema, dict):
                findings.append(
                    Finding(
                        rule_id="MCP004",
                        severity=Severity.ERROR,
                        message=f"Parameter '{param_name}' schema must be an object.",
                        tool_name=tool_name,
                        field_path=param_path,
                        file_path=file_path,
                    )
                )
                continue

            if "type" not in param_schema and "$ref" not in param_schema:
                findings.append(
                    Finding(
                        rule_id="MCP004",
                        severity=Severity.WARNING,
                        message=f"Parameter '{param_name}' is missing a 'type' field.",
                        tool_name=tool_name,
                        field_path=f"{param_path}.type",
                        file_path=file_path,
                    )
                )

            param_desc = param_schema.get("description")
            if not isinstance(param_desc, str) or not param_desc.strip():
                findings.append(
                    Finding(
                        rule_id="MCP004",
                        severity=Severity.WARNING,
                        message=(
                            f"Parameter '{param_name}' is missing a 'description' "
                            "to guide model tool calls."
                        ),
                        tool_name=tool_name,
                        field_path=f"{param_path}.description",
                        file_path=file_path,
                    )
                )
            else:
                findings.extend(
                    _check_injection_text(
                        param_desc,
                        tool_name,
                        f"{param_path}.description",
                        file_path,
                    )
                )

    return findings


def check_duplicate_names(
    tools: list[dict[str, Any]], file_path: str = ""
) -> list[Finding]:
    """Detect duplicate tool names within the same server definition."""
    findings: list[Finding] = []
    seen: set[str] = set()
    for tool in tools:
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip():
            continue
        if name in seen:
            findings.append(
                Finding(
                    rule_id="MCP007",
                    severity=Severity.ERROR,
                    message=f"Duplicate tool name '{name}' in server definition.",
                    tool_name=name,
                    field_path="name",
                    file_path=file_path,
                )
            )
        seen.add(name)
    return findings
