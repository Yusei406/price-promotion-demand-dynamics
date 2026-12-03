"""Secondary observed-category contrast to diagnose within-category substitution.

Same product-event controls as the main analysis; category assortment is not fixed.
Inference clusters event starts in 13-week blocks, with a focal-store alternative.
"""

from pathlib import Path
import pandas as pd
import numpy as np
from src.event_study import cluster_mean, linear_summary


def category_check(root):
    output = []
    for cat in ["lnd", "tti"]:
        raw = pd.read_parquet(
            root / f"data/processed/dominicks_{cat}.parquet",
            columns=["STORE", "WEEK", "OK", "MOVE"],
        )
        raw["valid_units"] = raw.MOVE.where(raw.OK == 1)
        totals = raw.groupby(["STORE", "WEEK"]).agg(
            units=("valid_units", "sum"), valid_share=("OK", "mean")
        )
        e = pd.read_parquet(root / f"data/processed/matched_events_{cat}_main.parquet")
        # Coincident identical treatment/control windows are counted once in this category diagnostic.
        e = e.drop_duplicates(["store", "start", "end", "controls"])
        rows = []
        for row in e.itertuples():
            stores = [row.store] + [int(s) for s in row.controls.split(",")]
            weeks = range(row.start - 4, row.end + 9)
            panel = totals.reindex(
                pd.MultiIndex.from_product([stores, weeks], names=["STORE", "WEEK"])
            )
            if panel.units.isna().any() or (panel.valid_share < 0.95).any():
                continue
            arr = panel.units.to_numpy().reshape(len(stores), -1)
            diff = arr[0] - arr[1:].mean(axis=0)
            baseline = diff[:4].mean()
            s = diff[4 : 4 + row.duration].sum() - row.duration * baseline
            p = diff[4 + row.duration :].sum() - 8 * baseline
            rows.append(
                {
                    "S": s,
                    "P": p,
                    "C": s + p,
                    "store": row.store,
                    "block": row.start // 13,
                }
            )
        d = pd.DataFrame(rows)
        for cluster in ["block", "store"]:
            mu, cov, g = cluster_mean(d[["S", "P", "C"]], d[cluster])
            for j, metric in enumerate(["S", "P", "C"]):
                output.append(
                    dict(
                        category=cat,
                        metric=metric,
                        horizon=0 if metric == "S" else 8,
                        n_events=len(d),
                        cluster=cluster,
                        n_clusters=g,
                        **linear_summary(mu, cov, np.eye(3)[j], g),
                    )
                )
    pd.DataFrame(output).to_csv(
        root / "results/tables/category_diagnostic.csv", index=False
    )
    print(pd.DataFrame(output).to_string(index=False))


if __name__ == "__main__":
    category_check(Path(__file__).resolve().parents[1])
