# Architecture

`mcp-lint` is structured as a zero-dependency Python package with four focused modules:

1. **`models.py`**: Defines `Severity`, `Finding`, and `LintReport` dataclasses with JSON serialization helpers.
2. **`rules.py`**: Implements stateless rule checks (`MCP001`–`MCP007`) for tool naming, descriptions, `inputSchema` strictness, prompt-injection patterns, and duplicate names.
3. **`linter.py`**: Normalizes MCP JSON payloads (single tool, tool list, or `{ "tools": [...] }`) and orchestrates file or directory scans.
4. **`cli.py`**: Provides the `mcp-lint` CLI supporting human-readable text and CI-friendly JSON output (`--format json`, `--strict`).

## Data Flow

```text
JSON File(s) ─▶ linter.extract_tools() ─▶ rules.check_duplicate_names()
                                       └─▶ rules.check_tool() ─▶ LintReport ─▶ text / JSON
```
