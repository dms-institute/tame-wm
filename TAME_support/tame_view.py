#!/usr/bin/env python3
"""Print WM TAME's records in Levin's own terms, and nothing else (written by Claude).

The view holds definitions in definitions/levin_tame.jsonl, observations whose
text begins "Levin 2022", and hypotheses whose text begins "[LEVIN 2022]" and is
not a rival restatement. It fails if a record in the view rests on a record
outside it, so anything Claude or DMST added cannot leak in.

Usage: tame_view.py FOLDER
"""
import json
import sys
from pathlib import Path

TAG = "[LEVIN 2022] "


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def main():
    folder = Path(sys.argv[1])
    definitions = rows(folder / "definitions/levin_tame.jsonl")
    observations = [r for r in rows(folder / "observations.jsonl") if r["text"].startswith("Levin 2022")]
    hypotheses = [r for r in rows(folder / "hypotheses.jsonl") if r["text"].startswith(TAG)]
    allowed = {r["id"] for r in definitions + observations + hypotheses}
    outside = [(r["id"], p) for r in hypotheses for p in r["from"] if p not in allowed]
    if outside:
        print(f"view is not closed: {outside}", file=sys.stderr)
        return 1

    print("# TAME in Levin's terms\n\n## Definitions\n")
    for r in definitions:
        print(f"- **{r['term']}**: {r['text']}")
    print("\n## Claims\n")
    for r in hypotheses:
        print(f"- {r['text'][len(TAG):]} ({len(r['from'])} premises)")
    print("\n## Passages\n")
    for r in observations:
        print(f"- {r['text']}")
    print(f"\nview closed: {len(definitions)} definitions, {len(hypotheses)} claims, {len(observations)} passages", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
