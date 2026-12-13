"""Score delayed gratification under every distance, from the traces run_sorting.py wrote.

For each condition (algorithm x frozen type x number of frozen cells) and each distance,
averaged over repetitions:
  dg_paper      their avg_wandering_range on the trace, computed as in the paper
                (trace starts after the first swap; sum/mean quirk kept)
  dg_episode    mean episode score, (decrease - increase) / increase, over all episodes
  n_episodes    episodes per run
  frac_away     fraction of swaps that moved away from the goal under that distance
  total_away    total increase in that distance per run
  final         distance at the end of the run

Writes results/sorting_summary.csv and prints the same table.
It refuses to run until PREDICTIONS.md is filled in (or --force).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import metrics  # noqa: E402
from prereg import check_predictions  # noqa: E402


def summarize(npz_path: Path):
    z = np.load(npz_path)
    meta = json.loads(str(z["meta"]))
    reps = meta["reps"]
    names = [k[: -len("_0")] for k in z.files if k.endswith("_0") and not k.startswith("frozen_pos")]
    rows = []
    for name in names:
        dg_p, eps, n_eps, fa, ta, fin = [], [], [], [], [], []
        for r in range(reps):
            s = z[f"{name}_{r}"]
            dg_p.append(metrics.dg_original(s[1:].tolist()))
            e = metrics.dg_episodes(s.tolist())
            eps.extend(e)
            n_eps.append(len(e))
            b = metrics.backtracking(s)
            fa.append(b["frac_away"])
            ta.append(b["total_away"])
            fin.append(int(s[-1]))
        rows.append({
            "algo": meta["algo"], "frozen_type": meta["frozen_type"], "n_frozen": meta["n_frozen"],
            "distance": name, "reps": reps,
            "dg_paper": np.mean(dg_p), "dg_episode": np.mean(eps) if eps else 0.0,
            "n_episodes": np.mean(n_eps), "frac_away": np.mean(fa), "total_away": np.mean(ta),
            "final": np.mean(fin), "unstopped": int((~z["stopped"]).sum()),
        })
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--raw", default=str(HERE / "results" / "raw"))
    p.add_argument("--out", default=str(HERE / "results" / "sorting_summary.csv"))
    p.add_argument("--force", action="store_true", help="run even if PREDICTIONS.md is not filled in")
    a = p.parse_args(argv)
    stamp = check_predictions("sorting", force=a.force)
    rows = []
    for f in sorted(Path(a.raw).glob("*.npz")):
        rows.extend(summarize(f))
    if not rows:
        sys.exit(f"no .npz files in {a.raw}; run run_sorting.py first")
    rows.sort(key=lambda r: (r["algo"], r["frozen_type"], r["n_frozen"], r["distance"]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", newline="") as fh:
        fh.write(f"# {stamp}\n")
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cols = ["algo", "frozen_type", "n_frozen", "distance", "dg_paper", "dg_episode", "n_episodes",
            "frac_away", "total_away", "final", "unstopped"]
    print(stamp)
    print("  ".join(f"{c:>12}" for c in cols))
    for r in rows:
        print("  ".join(f"{r[c]:>12.4g}" if isinstance(r[c], float) else f"{r[c]:>12}" for c in cols))
    print(f"\nwrote {a.out}")


if __name__ == "__main__":
    main()
