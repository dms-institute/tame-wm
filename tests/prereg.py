"""Refuse to analyze until PREDICTIONS.md has a filled-in, dated prediction for the test."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

PRED = Path(__file__).resolve().parent / "PREDICTIONS.md"


def check_predictions(test: str, force: bool = False) -> str:
    text = PRED.read_text() if PRED.exists() else ""
    m = re.search(rf"<!-- {test}:begin -->(.*?)<!-- {test}:end -->", text, re.S)
    section = m.group(1) if m else ""
    filled = bool(re.search(r"^Written on:\s*\d{4}-\d{2}-\d{2}", section, re.M)) and "TODO" not in section
    digest = hashlib.sha256(text.encode()).hexdigest()[:16]
    if not filled and not force:
        sys.exit(f"PREDICTIONS.md: the '{test}' section still has TODOs or no 'Written on:' date. "
                 f"Fill it in first, or pass --force.")
    return f"PREDICTIONS.md sha256[:16]={digest} ({'filled' if filled else 'NOT FILLED, --force'})"
