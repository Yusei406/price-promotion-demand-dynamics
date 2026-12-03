"""Recompute all primary contrasts and verify published-baseline equivalence."""

import json
import numpy as np
import pandas as pd
from extensions.v2.prepare import ROOT, WORK, OUT
from extensions.v2.engine import match
from extensions.v2.scope import LABELS


def run():
    checks = []
    for c in LABELS:
        old = pd.read_parquet(WORK / f"events_{c}_main.parquet")
        p = pd.read_parquet(
            WORK / f"panel_{c}_13_0.9.parquet",
            columns=["STORE", "UPC", "WEEK", "units", "discount", "revenue"],
        )
        new, _ = match(p)
        pd.testing.assert_frame_equal(
            old, new, check_dtype=False, atol=1e-10, rtol=1e-10
        )
        checks.append(dict(category=c, events=len(new), reproduced=True))
        print("REPRODUCED", c, len(new), flush=True)
        del p, new, old
    a = pd.read_csv(ROOT / "results/tables/effects_lnd_main.csv")
    b = pd.read_csv(OUT / "effects_lnd_main.csv")
    cols = ["estimate", "se", "ci_low", "ci_high"]
    np.testing.assert_allclose(a[cols], b[cols], rtol=1e-10, atol=1e-10, equal_nan=True)
    (OUT / "reproduction_checks.json").write_text(
        json.dumps(
            dict(
                primary=checks,
                published_laundry_matches=True,
                scope="Recomputation from saved panels; not independent replication",
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    run()
