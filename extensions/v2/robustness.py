"""A uniform, prespecified sensitivity grid; no result-directed specification selection."""

import json
import numpy as np
import pandas as pd
from src.event_study import cluster_mean, linear_summary
from extensions.v2.engine import run, save_summary, support
from extensions.v2.prepare import WORK, OUT
from extensions.v2.scope import LABELS


def compact(e, c, spec, groups):
    if len(e) < 2 or len(np.unique(groups)) < 2:
        return []
    rows = []
    for outcome in ["units", "revenue"]:
        cols = [f"{outcome}_S"] + [f"{outcome}_{j}" for j in range(1, 9)]
        mu, cov, g = cluster_mean(e[cols], groups)
        for metric, w in [
            ("S", np.r_[1.0, np.zeros(8)]),
            ("P8", np.r_[0.0, np.ones(8)]),
            ("C8", np.ones(9)),
        ]:
            rows.append(
                dict(
                    category=c,
                    specification=spec,
                    outcome=outcome,
                    metric=metric,
                    n_events=len(e),
                    clusters=g,
                    **linear_summary(mu, cov, w, g),
                )
            )
    return rows


def extras(c, e):
    if e.empty:
        return
    rows = []
    subsets = {
        "prevolume5": e[e.training_mean >= 5],
        "prevolume99": e[e.training_mean <= e.training_mean.quantile(0.99)],
        "one_week_sales": e[e.duration == 1],
        "common_period": e[(e.start >= 141) & (e.end + 8 <= 399)],
    }
    for spec, z in subsets.items():
        rows += compact(z, c, spec, z.upc)
    # Average each UPC's event vector first, then average UPCs equally.
    cols = [f"{o}_{j}" for o in ["units", "revenue"] for j in ["S"] + list(range(1, 9))]
    equal = e.groupby("upc")[cols].mean().reset_index()
    rows += compact(equal, c, "equal_upc", equal.upc)
    rows += compact(e, c, "store_cluster", e.store)
    rows += compact(e, c, "calendar_block_cluster", e.start // 13)
    for lo, hi in [(0.1, 0.2), (0.2, 0.3), (0.3, np.inf)]:
        z = e[(e.discount >= lo) & (e.discount < hi)]
        if support(z)["main_eligible"]:
            rows += compact(z, c, f"depth_{lo}_{hi}", z.upc)
    p = pd.read_parquet(
        WORK / f"panel_{c}_13_0.9.parquet", columns=["STORE", "UPC", "WEEK", "SALE"]
    )
    tagged = set(map(tuple, p.loc[p.SALE.eq("C"), ["STORE", "UPC", "WEEK"]].to_numpy()))
    del p
    keep = []
    for r in e.itertuples():
        stores = [r.store] + [int(x) for x in r.controls.split(",")]
        keep.append(
            not any(
                (s, r.upc, w) in tagged
                for s in stores
                for w in range(r.start - 4, r.end + 9)
            )
        )
    z = e.loc[keep]
    rows += compact(z, c, "no_coupon_tag", z.upc)
    pd.DataFrame(rows).to_csv(OUT / f"sensitivity_extra_{c}.csv", index=False)
    concentration = e.upc.value_counts(normalize=True)
    loo = []
    for key in e.upc.unique():
        z = e[e.upc != key]
        if len(z):
            loo.append(
                [
                    z.units_S.mean(),
                    z[[f"units_{j}" for j in range(1, 9)]].sum(axis=1).mean(),
                    z[["units_S"] + [f"units_{j}" for j in range(1, 9)]]
                    .sum(axis=1)
                    .mean(),
                ]
            )
    a = np.array(loo)
    report = (
        dict(
            category=c,
            effective_product_count=float(1 / (concentration**2).sum()),
            largest_upc_event_share=float(concentration.max()),
            calendar_blocks=int((e.start // 13).nunique()),
            control_assignments=int(e.n_controls.sum()),
            unique_focal_store_start_end=int(
                len(e[["store", "start", "end"]].drop_duplicates())
            ),
            leave_one_upc_S_range=[float(a[:, 0].min()), float(a[:, 0].max())],
            leave_one_upc_P8_range=[float(a[:, 1].min()), float(a[:, 1].max())],
            leave_one_upc_C8_range=[float(a[:, 2].min()), float(a[:, 2].max())],
        )
        if len(a)
        else dict(category=c)
    )
    (OUT / f"stability_{c}.json").write_text(json.dumps(report, indent=2) + "\n")


def all_robustness():
    for c in LABELS:
        e = run(c)
        specs = [
            ("threshold05", dict(threshold=0.05)),
            ("threshold20", dict(threshold=0.2)),
            ("reference_max", dict(quantile=1.0)),
            ("reference26", dict(lookback=26)),
            ("repeated_sales", dict(isolated=False)),
            ("horizon4", dict(post=4)),
            ("placebo", dict(placebo=True)),
            ("zero_preserving", dict(zero_preserving=True)),
        ]
        for name, kw in specs:
            run(c, name, **kw)
        if len(e):
            z = pd.read_parquet(WORK / f"events_{c}_zero_preserving.parquet")
            keys = ["upc", "store", "start", "end"]
            common = z.merge(e[keys].drop_duplicates(), on=keys, validate="one_to_one")
            save_summary(common, c, "zero_common_events")
            coverage = dict(
                category=c,
                n_events=len(z),
                common_events=len(common),
                strict_events=len(e),
            )
            for field in [
                "post_price_unknown",
                "post_repeat_sale",
                "controls_post_price_unknown",
                "controls_post_repeat_sale",
                "post_zero_sales",
            ]:
                coverage[field] = float(z[field].mean()) if len(z) else None
            (OUT / f"zero_coverage_{c}.json").write_text(
                json.dumps(coverage, indent=2) + "\n"
            )
            extras(c, e)


if __name__ == "__main__":
    all_robustness()
