"""Minimal reader for the IISR-Bench release. Run from any directory:  python tools/read_iisr.py [provenance]

provenance = "reference" | "predicted" | "all"   (default "all")
Reference and predicted responses are always distinguished by the `response_kind` / `provenance` columns.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def list_candidates(provenance="all", scenario=None, scale=None, training_eligible=None):
    m = pd.read_csv(ROOT / "RELEASE_MANIFEST.csv")
    if provenance in ("reference", "predicted"):
        m = m[m.response_kind == provenance.upper()]
    elif provenance != "all":
        raise ValueError("provenance must be reference | predicted | all")
    if scenario:
        m = m[m.scenario == scenario]
    if scale:
        m = m[m.scale == scale]
    if training_eligible is not None:
        m = m[m.training_eligible == training_eligible]
    return m.reset_index(drop=True)


def load_response(row, method):
    """Return a dict of arrays for one candidate and method. `row` is a row of list_candidates()."""
    spec = dict(p.split(":", 1) for p in row.response_path.split(";"))[method]
    path, _, idx = spec.partition("#")
    f = ROOT / path
    if f.suffix == ".csv":
        d = pd.read_csv(f)
        return {c: d[c].to_numpy() for c in d.columns}
    z = np.load(f, allow_pickle=True)
    n = len(z["case_ids"])
    return {k: (z[k][int(idx)] if z[k].ndim >= 1 and z[k].shape[0] == n and k != "feature_names" else z[k]) for k in z.files}


if __name__ == "__main__":
    prov = sys.argv[1] if len(sys.argv) > 1 else "all"
    m = list_candidates(prov)
    print(m.groupby(["scenario", "scale", "response_kind"]).size().unstack(fill_value=0))
    print("total records:", len(m))
