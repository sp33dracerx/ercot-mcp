# Contributing

Issues and pull requests are welcome once the public repository is available.
Describe the expected behavior, actual behavior, Python version and a minimal
reproduction. Remove credentials, private reports and personal information.

## Local checks

Use Python 3.12 or newer and a virtual environment. Install requirements.txt, then run:

```sh
python -m unittest discover -s tests -v
python tests/protocol_smoke.py
```

Tests mock ERCOT responses and require no ERCOT credentials. The protocol smoke
test launches a real subprocess and performs an MCP handshake and tool calls.
Live upstream checks are separate and should not be required for ordinary tests.

Preserve source timestamps, units, provenance, explicit upstream errors, bounded
requests and the read-only scope. Add meaningful tests for behavior changes.
Never commit .env files, tokens, keys or real authenticated report payloads.

By contributing, you agree that your contribution is licensed under the MIT
License included in this project.
