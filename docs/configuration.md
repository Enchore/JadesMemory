# External configuration

Required JSON keys: vault_path, ledger_path. Optional: state_path, note_roots (relative Markdown roots), categories (name -> relative prefix list), timezone (IANA name, default UTC), runtime_path, writes_enabled (default false). Relative paths resolve against the configuration file. Runtime must be outside the Vault. Keep production config outside this repository.

Start from examples/demo-config.json. The ledger schema is defined by envelope.SCHEMA and validation.MEMORY_SCHEMA; no arbitrary Markdown vault ingestion is implied. Configured ledger/state are trusted inputs and may contain private data. Missing or invalid configuration fails closed. Never configure credential/cache files as ledgers.

Read-only is the supported MCP mode. An experimental programmatic writer needs an explicit runtime and writes_enabled true; it is not exposed over MCP.

## Reproducible Windows artifact installation

On Windows x64 CPython 3.11, in a new virtual environment, install the exact wheel set with `python -m pip install --require-hashes -r constraints/windows-py311.lock`. Then install the reviewed local JadesMemory wheel or sdist with `--no-deps`; sdist uses the pinned build backend. For offline installation, pre-download only the lock's allowed wheels, use `--no-index --find-links <wheelhouse>`, and add `--no-build-isolation` after installing locked build requirements. Never treat this Windows artifact lock as portable to macOS/Linux. The unpinned quick start is convenient but a reproducible deployment must retain its reviewed lock and artifacts.

Installed-artifact tests use `JADESMEMORY_TEST_INSTALLED=1` to forbid fallback to the source package and check import origin. Run them from the matching source distribution with its fictional fixtures. No real Vault is needed. Existing ledgers with extra root fields require a reviewed adapter; no drop-in production schema compatibility is asserted.
