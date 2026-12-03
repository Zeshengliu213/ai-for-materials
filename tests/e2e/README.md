# AI for Materials — 4-Tier Opaque-Box E2E Test Suite

Requirement-driven, opaque-box end-to-end verification suite covering features **F1–F7** (`R1`–`R6`) using Python 3.12 stdlib `unittest`, `defusedxml`, `beautifulsoup4`/`lxml`, `fontTools`, `nbformat`/`nbconvert`, Node.js (`node --check`), and headless Chromium (`playwright`).

## Layout

```text
course/tests/e2e/
├── __init__.py
├── README.md
├── run_e2e.py                 # CLI orchestrator (--tier 1|2|3|4|all, --fast, -v, -x, --json-report)
├── _helpers.py                # Shared opaque-box validators, local HTTP server, Playwright context
├── test_tier1_features.py     # Tier 1: 41 positive feature tests (>=5 per F1–F7)
├── test_tier2_boundary.py     # Tier 2: 35 isolated boundary/negative fixture tests (5 per F1–F7)
├── test_tier3_pairwise.py     # Tier 3: 8 cross-feature pairwise integration pipeline tests
└── test_tier4_scenarios.py    # Tier 4: 6 real-world E2E browser, build & notebook execution scenarios
```

## Running the Suite

Canonical Python interpreter:

```powershell
$PY = "C:\Users\18101\AppData\Local\Programs\Python\Python312\python.exe"

# Tier 2: Isolated negative/boundary fixture tests (must always pass cleanly)
& $PY course/tests/e2e/run_e2e.py --tier 2 -v

# Tier 1: Feature coverage across F1–F7
& $PY course/tests/e2e/run_e2e.py --tier 1 -v

# Tier 3: Cross-feature pairwise integration
& $PY course/tests/e2e/run_e2e.py --tier 3 -v

# Tier 4: Real-world browser/build/execution E2E (--fast uses representative notebook subset)
& $PY course/tests/e2e/run_e2e.py --tier 4 --fast -v

# Full 4-tier run with JSON summary
& $PY course/tests/e2e/run_e2e.py --tier all --json-report e2e_report.json

# Or via standard unittest discovery from repo root
& $PY -m unittest discover -s course/tests/e2e -v
```

## Isolation & Safety Guarantees

- All Tier 2 negative/boundary tests and Tier 4 notebook executions (`ExecutePreprocessor`) operate exclusively inside `tempfile.TemporaryDirectory()` and never mutate tracked course files.
- Browser tests run against an ephemeral local `ThreadingHTTPServer` (`127.0.0.1:0`) with Playwright `page.route` blocking external requests on interactive guides to guarantee zero-CDN offline compliance.
- Missing M1–M5 deliverables fail cleanly with descriptive `AssertionError`s rather than import-time or discovery crashes.
