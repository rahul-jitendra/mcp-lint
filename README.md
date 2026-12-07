# mcp-lint

**Static analyzer and security linter for Model Context Protocol (MCP) tool schemas.**

`mcp-lint` scans MCP server and tool JSON definitions for missing parameter descriptions, overly permissive schemas, ambiguous tool names, duplicate definitions, and potential prompt-injection surfaces—outputting clean terminal or CI-friendly JSON reports.

---

## Why This Exists

As more developers ship MCP servers, broken or underspecified tool schemas are one of the most common causes of unreliable LLM tool calls:
- Missing parameter descriptions force models to guess argument formats.
- Omitting `additionalProperties: false` allows hallucinated fields to pass validation.
- Generic names like `run` or `execute` cause tool-selection ambiguity.
- Unchecked tool descriptions can introduce prompt-injection risks.

Existing JSON Schema validators only check syntax, not LLM ergonomics or MCP-specific safety checks. `mcp-lint` fills that gap with zero runtime dependencies.

---

## Architecture

```text
mcp-lint/
├── src/mcp_lint/
│   ├── models.py    # Severity, Finding, and LintReport data structures
│   ├── rules.py     # Built-in MCP001–MCP007 schema & security checks
│   ├── linter.py    # File/directory loader and payload normalizer
│   └── cli.py       # CLI entrypoint (--format text|json, --strict)
├── examples/        # Sample valid and invalid MCP server definitions
├── tests/           # Unit tests (stdlib unittest)
└── docs/            # Architecture overview
```

### Built-in Rules

| Rule | Severity | Check |
| :--- | :--- | :--- |
| `MCP001` | Error / Warning | Missing, malformed, or overly generic tool `name` |
| `MCP002` | Error / Warning | Missing or overly short tool `description` |
| `MCP003` | Warning | Missing `inputSchema` or non-`object` root type |
| `MCP004` | Warning / Error | Parameter missing `type` or `description` |
| `MCP005` | Warning | Missing `additionalProperties: false` on `inputSchema` |
| `MCP006` | Error | Prompt-injection or instruction-override patterns in descriptions |
| `MCP007` | Error | Duplicate tool names within a server definition |

---

## Quick Start

Requires Python 3.10+.

```bash
git clone https://github.com/rahul-jitendra/mcp-lint.git
cd mcp-lint
pip install -e .
```

Run against the included examples:

```bash
# Passes cleanly
mcp-lint examples/good_server.json

# Flags issues in JSON format for CI
mcp-lint examples/bad_server.json --format json --strict
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

---

## Roadmap & Status

- [x] Core schema & security rules (`MCP001`–`MCP007`)
- [x] Zero-dependency CLI with `text` and `json` output formats
- [x] Unit test suite (`unittest`)
- [ ] Configurable rule severity and ignore lists via `pyproject.toml`
- [ ] GitHub Actions workflow & SARIF output for code scanning
- [ ] Live inspection mode against running stdio/HTTP MCP servers
