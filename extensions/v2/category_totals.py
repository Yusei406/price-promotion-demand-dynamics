"""Secondary fixed-pre-event-assortment diagnostic; not category causal effects."""

import json
import numpy as np
import pandas as pd
from src.event_study import cluster_mean, linear_summary
from extensions.v2.prepare import WORK, OUT
from extensions.v2.engine import support
from extensions.v2.scope import LABELS


def run(category):
    e = pd.read_parquet(WORK / f"events_{category}_main.parquet")
    if not support(e)["main_eligible"]:
        return
    e = e.drop_duplicates(["store", "start", "end", "controls"])
    p = pd.read_parquet(
        WORK / f"raw_{category}.parquet",
        columns=["STORE", "UPC", "WEEK", "MOVE", "OK", "QTY"],
    )
    grids = {}
    for store, g in p.groupby("STORE"):
        prods = np.sort(g.UPC.unique())
        nw = int(g.WEEK.max()) + 1
        a = np.full((len(prods), nw), np.nan)
        vals = g.MOVE.where(g.OK.eq(1) & g.QTY.gt(0) & g.MOVE.ge(0)).to_numpy(float)
        a[np.searchsorted(prods, g.UPC), g.WEEK.to_numpy(int)] = vals
        grids[int(store)] = a
    del p
    cache = {}

    def path(store, start, end):
        key = (store, start, end)
        if key in cache:
            return cache[key]
        a = grids[store]
        last = end + 8
        if last >= a.shape[1]:
            cache[key] = None
            return None
        # Assortment eligibility determined entirely before the event: >=10 of prior13 recorded weeks.
        keep = np.isfinite(a[:, max(0, start - 13) : start]).sum(axis=1) >= 10
        z = a[keep, start - 4 : last + 1]
        # Do not turn missing product rows into zero or sum a changing subset.
        if not len(z) or not np.isfinite(z).all():
            cache[key] = None
            return None
        cache[key] = (z.sum(axis=0), int(keep.sum()))
        return cache[key]

    rows = []
    for r in e.itertuples():
        stores = [int(r.store)] + [int(v) for v in r.controls.split(",")]
        paths = [path(s, r.start, r.end) for s in stores]
        if any(a is None for a in paths):
            continue
        treated = paths[0][0]
        control = np.mean([a[0] for a in paths[1:]], axis=0)
        d = treated - control
        base = d[:4].mean()
        L = r.duration
        S = d[4 : 4 + L].sum() - L * base
        P = d[4 + L :].sum() - 8 * base
        rows.append(
            dict(
                store=r.store,
                block=r.start // 13,
                S=S,
                P=P,
                C=S + P,
                n_assortment=paths[0][1],
            )
        )
    q = pd.DataFrame(rows)
    diag = dict(
        category=category,
        eligible_unique_paths=len(e),
        complete_fixed_assortment_paths=len(q),
        definition="Store-specific UPC universe fixed using >=10 valid quantity records in prior13 weeks; require complete quantity follow-up for entire universe; no zero imputation",
    )
    (OUT / f"category_diagnostic_coverage_{category}.json").write_text(
        json.dumps(diag, indent=2) + "\n"
    )
    out = []
    if len(q) and q.store.nunique() >= 2:
        for cluster in ["store", "block"]:
            if q[cluster].nunique() < 2:
                continue
            mu, cov, g = cluster_mean(q[["S", "P", "C"]], q[cluster])
            for i, name in enumerate(["S", "P8", "C8"]):
                out.append(
                    dict(
                        category=category,
                        metric=name,
                        clustering=cluster,
                        n_paths=len(q),
                        clusters=g,
                        mean_assortment=q.n_assortment.mean(),
                        **linear_summary(mu, cov, np.eye(3)[i], g),
                    )
                )
    pd.DataFrame(out).to_csv(OUT / f"category_diagnostic_{category}.csv", index=False)
    print("CATEGORY DIAGNOSTIC", category, len(q), "/", len(e), flush=True)


if __name__ == "__main__":
    for c in LABELS:
        run(c)
