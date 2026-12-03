"""Sensitivity checks; primary category and specifications fixed before estimation."""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from src.store_panel import build_store_panel
from src.event_study import run_store_effects, summarize, cluster_mean, linear_summary


def _save_subset(root, category, events, spec):
    if len(events) < 30 or events.upc.nunique() < 10:
        return
    tab, coefs, _ = summarize(events, category, spec)
    tab.to_csv(root / f"results/tables/effects_{category}_{spec}.csv", index=False)
    coefs.to_csv(root / f"results/tables/dynamic_{category}_{spec}.csv", index=False)


def robustness(root):
    for category in ["lnd", "tti"]:
        for threshold in [0.05, 0.20]:
            run_store_effects(
                root,
                category,
                threshold=threshold,
                specification=f"threshold_{int(threshold*100):02d}",
            )
        run_store_effects(root, category, specification="placebo", placebo=True)
    run_store_effects(root, "lnd", post=4, specification="horizon4")
    run_store_effects(root, "lnd", specification="repeated_sales", isolated=False)
    for lookback, quantile, spec in [
        (13, 1.0, "reference_max"),
        (26, 0.9, "reference26"),
    ]:
        build_store_panel(root, "lnd", lookback, quantile)
        run_store_effects(
            root, "lnd", lookback=lookback, quantile=quantile, specification=spec
        )
    stability = []
    depth = []
    for category in ["lnd", "tti"]:
        e = pd.read_parquet(
            root / f"data/processed/matched_events_{category}_main.parquet"
        )
        cut = e.training_mean.quantile(0.99)
        _save_subset(root, category, e[e.training_mean <= cut], "prevolume99")
        _save_subset(root, category, e[e.training_mean >= 5], "prevolume5")
        panel = pd.read_parquet(
            root / f"data/processed/store_panel_{category}_13_0.9.parquet",
            columns=["STORE", "UPC", "WEEK", "SALE"],
        )
        coupons = set(
            map(
                tuple, panel.loc[panel.SALE == "C", ["STORE", "UPC", "WEEK"]].to_numpy()
            )
        )
        keep = []
        for row in e.itertuples():
            stores = [row.store] + [int(s) for s in row.controls.split(",")]
            keep.append(
                not any(
                    (s, row.upc, w) in coupons
                    for s in stores
                    for w in range(row.start - 4, row.end + 9)
                )
            )
        _save_subset(root, category, e.loc[keep], "no_coupon_tag")
        for upc in e.upc.unique():
            subset = e[e.upc != upc]
            stability.append(
                {
                    "category": category,
                    "omitted_product_event_count": int((e.upc == upc).sum()),
                    "S": subset.units_S.mean(),
                    "C8": subset[[f"units_{k}" for k in range(1, 9)] + ["units_S"]]
                    .sum(axis=1)
                    .mean(),
                }
            )
        bins = pd.cut(
            e.discount,
            [0.1, 0.2, 0.3, np.inf],
            right=False,
            labels=["10-20%", "20-30%", "30%+"],
        )
        for label in ["10-20%", "20-30%", "30%+"]:
            subset = e[bins == label]
            if len(subset) >= 100 and subset.upc.nunique() >= 10:
                tab, _, _ = summarize(subset, category, "depth_" + label)
                depth.append(tab.assign(discount_group=label))
        columns = ["units_S"] + [f"units_{k}" for k in range(1, 9)]
        mu, cov, g = cluster_mean(e[columns], e.store)
        result = linear_summary(mu, cov, np.ones(9), g)
        (root / f"results/tables/store_cluster_{category}.json").write_text(
            json.dumps(dict(result, clusters=g), indent=2) + "\n"
        )
    pd.DataFrame(stability).groupby("category").agg(
        leave_one_product_S_min=("S", "min"),
        leave_one_product_S_max=("S", "max"),
        leave_one_product_C8_min=("C8", "min"),
        leave_one_product_C8_max=("C8", "max"),
        largest_product_event_count=("omitted_product_event_count", "max"),
    ).to_csv(root / "results/tables/leave_one_product_out.csv")
    if depth:
        pd.concat(depth, ignore_index=True).to_csv(
            root / "results/tables/discount_depth.csv", index=False
        )
    files = list((root / "results/tables").glob("effects_*.csv"))
    pd.concat([pd.read_csv(p) for p in sorted(files)], ignore_index=True).to_csv(
        root / "results/tables/all_effects.csv", index=False
    )


if __name__ == "__main__":
    robustness(Path(__file__).resolve().parents[1])
