# Contributing to mcp-lint

Contributions are welcome! Here is how to get started:

1. Fork the repository and create a feature branch (`git checkout -b feat/my-rule`).
2. Install in editable mode (`pip install -e .`).
3. Add or update unit tests in `tests/` for any new rule or behavior.
4. Run the test suite before opening a pull request:

```bash
python -m unittest discover -s tests -v
```

5. Keep PRs focused and include clear commit messages.
