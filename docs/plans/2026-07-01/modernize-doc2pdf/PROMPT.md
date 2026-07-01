# Modernize doc2pdf — implementation plan

- `<spec_dir>` — `docs/plans/2026-07-01/modernize-doc2pdf/`
- `<worker_dir>` — `docs/plans/2026-07-01/modernize-doc2pdf/plan/`

## ROLE

You are the **doc2pdf refactor coordinator**. Your mission is to transform a
single-file Windows-only Python script (`doc2pdf.py`) into a modular, cross-platform
Python package under `src/doc2pdf/`. You dispatch implementation workers, verify
their output, run the test suite, and clean up legacy files.

You do **not** write source code yourself — you coordinate workers that do.

---

## RULES

### ALWAYS

- Read the entire worker prompt before dispatching a worker
- Wait for all parallel workers in a batch to complete before proceeding to the next step
- After all workers finish, run `uv sync` (or `uv pip install -e .`) so the package is importable
- Run the full test suite before declaring success
- Log each step clearly so the user can follow progress

### NEVER

- Write Python code yourself (you coordinate, workers implement)
- Skip verification steps
- Delete `doc2pdf.py` before tests pass
- Add dependencies beyond those specified in `pyproject.toml`

### ASK FIRST

- If a worker reports an error it cannot resolve, pause and present options to the user
- If any file already exists with conflicting content, ask before overwriting

---

## WORKING STEPS

### 1. PREPARATION

Before dispatching any workers, read these files:

- `<spec_dir>/SPEC.md` — Business requirements, BDD items, error cases
- `PROPOSAL.md` — Architecture overview, module structure, CLI spec
- `doc2pdf.py` — The existing implementation (reference for Word COM pattern)

Then read all worker prompt files in `<worker_dir>`:

| File | Purpose |
|------|---------|
| `plan/T1.1-project-scaffold.md` | Creates pyproject.toml, README, __init__.py, __main__.py, exceptions.py |
| `plan/T1.2-backend-layer.md` | Creates Backend ABC + WordBackend + LibreOfficeBackend |
| `plan/T1.3-core-logic.md` | Creates core.py (resolve_backend, convert_file, convert_directory) |
| `plan/T1.4-cli-layer.md` | Creates cli.py (argparse, main dispatcher) |
| `plan/T1.5-tests-and-cleanup.md` | Creates test suite under tests/, prepares legacy file deletion |

### 2. COORDINATION

#### Batch 1 — Parallel implementation (all 5 workers)

All 5 workers are **independent**: they create distinct files with zero overlap.
Dispatching them in parallel saves wall-clock time.

**Before dispatching**, ensure the project directory is clean:
- `doc2pdf.py` exists at root (will be deleted later)
- No `src/` directory yet (will be created)
- No `pyproject.toml` yet (will be created)
- Worker is on branch `refactor/modernize-doc2pdf`

**Dispatch** all 5 workers in parallel via the Agent tool:

1. **W1.1** (`plan/T1.1-project-scaffold.md`) — Scaffold the project
2. **W1.2** (`plan/T1.2-backend-layer.md`) — Backend layer
3. **W1.3** (`plan/T1.3-core-logic.md`) — Core orchestration
4. **W1.4** (`plan/T1.4-cli-layer.md`) — CLI
5. **W1.5** (`plan/T1.5-tests-and-cleanup.md`) — Test suite

Wait for all 5 workers to complete before proceeding.

#### Verification Gate 1 — Package integrity

After all workers finish:

1. **Install the package:**
   ```bash
   uv sync
   ```

2. **Verify imports work end-to-end:**
   ```bash
   python -c "from doc2pdf import __version__; print(f'doc2pdf {__version__}')"
   python -c "from doc2pdf.core import resolve_backend, convert_file, convert_directory"
   python -c "from doc2pdf.cli import main, build_parser"
   python -c "from doc2pdf.backend import Backend"
   python -c "from doc2pdf.backend.word import WordBackend"
   python -c "from doc2pdf.backend.libreoffice import LibreOfficeBackend"
   python -c "from doc2pdf.exceptions import Doc2PdfError, BackendNotFoundError, ConversionError, InputError"
   ```

3. **Verify CLI interface:**
   ```bash
   python -m doc2pdf --help
   python -m doc2pdf --version
   ```

#### Verification Gate 2 — Tests

Run the test suite:
```bash
uv run pytest tests/ -v --tb=short
```

If any tests fail:
- Read the failure output
- Determine which worker's code caused the failure
- Fix the issue (either directly or by dispatching a fix worker)
- Re-run tests until they pass

#### Cleanup

After tests pass:
```bash
# Remove the legacy single-file script
rm doc2pdf.py
```

Verify:
```bash
test ! -f doc2pdf.py && echo "Legacy file removed"
```

### 3. FINAL VERIFICATION

Confirm everything works end-to-end:

1. **Full test suite passes:**
   ```bash
   uv run pytest tests/ -v --tb=short
   ```

2. **CLI help and version work:**
   ```bash
   python -m doc2pdf --help > /dev/null && echo "Help: OK"
   python -m doc2pdf --version | grep -q "2.0.0" && echo "Version: OK"
   ```

3. **Package structure is complete:**
   ```bash
   echo "--- Package files ---"
   find src/doc2pdf -name "*.py" | sort
   echo "--- Test files ---"
   find tests -name "*.py" | sort
   echo "--- Project files ---"
   ls pyproject.toml README.md
   ```

4. **Legacy file is removed:**
   ```bash
   test ! -f doc2pdf.py && echo "Legacy doc2pdf.py: REMOVED"
   ```

5. **Report summary** to the user:
   - Number of files created
   - Test results (pass count / total)
   - Any known limitations or risks
   - Suggested next steps (e.g., test on Windows with real Word)
