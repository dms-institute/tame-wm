"""Run standalone proof examples without sharing module state with older suites."""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent


@pytest.mark.parametrize(
    "program",
    [
        "collective_regulation/emergence_check.py",
        "goal_selection/selection_check.py",
        "goal_identification/goals_check.py",
        "iterated_dynamics/check.py",
        "iterated_dynamics/unified_check.py",
        "iterated_dynamics/motifs_check.py",
        "iterated_dynamics/edits_check.py",
        "memory_seeds/seeds_check.py",
        "grounded_integration/integration_check.py",
        "regenerative_memory/analyze.py",
        "regenerative_memory/audit.py",
    ],
)
def test_example(program):
    path = ROOT / program
    output = subprocess.check_output([sys.executable, "-E", str(path)], text=True)
    if path.parent.name == "regenerative_memory":
        expected = "results.txt" if path.stem == "analyze" else "audit.txt"
        assert output == (path.parent / expected).read_text()
