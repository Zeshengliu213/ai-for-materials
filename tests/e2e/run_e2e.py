#!/usr/bin/env python3
"""CLI runner for the 4-tier opaque-box E2E test suite.

Usage:
    python course/tests/e2e/run_e2e.py --tier 2 -v
    python course/tests/e2e/run_e2e.py --tier all --fast --json-report report.json
    python -m unittest discover -s course/tests/e2e
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import unittest
from pathlib import Path
from typing import Dict, List

E2E_DIR = Path(__file__).resolve().parent
if str(E2E_DIR) not in sys.path:
    sys.path.insert(0, str(E2E_DIR))

import _helpers as h  # noqa: E402

TIER_MODULES: Dict[str, List[str]] = {
    "1": ["test_tier1_features"],
    "2": ["test_tier2_boundary"],
    "3": ["test_tier3_pairwise"],
    "4": ["test_tier4_scenarios"],
}


class RecordingTestResult(unittest.TextTestResult):
    """TextTestResult that also records structured outcomes for JSON reporting."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records: List[dict] = []
        self._starts: Dict[str, float] = {}

    def startTest(self, test):
        super().startTest(test)
        self._starts[test.id()] = time.perf_counter()

    def _duration(self, test) -> float:
        return round(time.perf_counter() - self._starts.get(test.id(), time.perf_counter()), 4)

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({"id": test.id(), "status": "pass", "duration_s": self._duration(test)})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append({
            "id": test.id(),
            "status": "fail",
            "duration_s": self._duration(test),
            "message": self._exc_info_to_string(err, test),
        })

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append({
            "id": test.id(),
            "status": "error",
            "duration_s": self._duration(test),
            "message": self._exc_info_to_string(err, test),
        })

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.records.append({
            "id": test.id(),
            "status": "skip",
            "duration_s": self._duration(test),
            "reason": reason,
        })


def build_suite(tier: str) -> unittest.TestSuite:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    modules = (
        TIER_MODULES["1"] + TIER_MODULES["2"] + TIER_MODULES["3"] + TIER_MODULES["4"]
        if tier == "all"
        else TIER_MODULES[tier]
    )
    for mod_name in modules:
        mod = __import__(mod_name)
        suite.addTests(loader.loadTestsFromModule(mod))
    return suite


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the 4-tier opaque-box E2E test suite for AI for Materials."
    )
    parser.add_argument(
        "--tier",
        choices=("1", "2", "3", "4", "all"),
        default="all",
        help="Which E2E tier to execute (default: all).",
    )
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Sets AI4M_E2E_FAST=1 to execute representative fast subset in Tier 4.",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose unittest output.",
    )
    parser.add_argument(
        "-x", "--failfast",
        action="store_true",
        help="Stop on first failure or error.",
    )
    parser.add_argument(
        "--json-report",
        metavar="PATH",
        default="",
        help="Optional path to write structured JSON test results.",
    )
    args = parser.parse_args(argv)

    if args.fast:
        os.environ["AI4M_E2E_FAST"] = "1"

    suite = build_suite(args.tier)
    verbosity = 2 if args.verbose else 1
    runner = unittest.TextTestRunner(
        verbosity=verbosity,
        failfast=args.failfast,
        resultclass=RecordingTestResult,
    )
    t0 = time.perf_counter()
    result: RecordingTestResult = runner.run(suite)  # type: ignore[assignment]
    elapsed = round(time.perf_counter() - t0, 3)

    summary = {
        "tier": args.tier,
        "fast": bool(args.fast or h.is_fast_mode()),
        "tests_run": result.testsRun,
        "passed": sum(1 for r in result.records if r["status"] == "pass"),
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "elapsed_s": elapsed,
        "ok": result.wasSuccessful(),
    }

    if args.json_report:
        report_path = Path(args.json_report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            json.dumps({"summary": summary, "tests": result.records}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    print(
        f"\n[E2E Tier={args.tier}] run={summary['tests_run']} "
        f"pass={summary['passed']} fail={summary['failures']} "
        f"err={summary['errors']} skip={summary['skipped']} "
        f"({elapsed}s)"
    )
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
