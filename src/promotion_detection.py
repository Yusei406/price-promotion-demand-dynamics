"""Price-observation feasibility, before inspecting post-event quantities.

Unknown prices remain unknown. A sale requires at least the requested number
of purchasing households and a <=5 percentage-point range of recorded discounts.
No use of quantities/revenues to select events or categories.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import yaml


def classify(cells, threshold=0.10, min_households=2, consensus_width=0.05):
    known = (cells.n_households >= min_households) & (
        (cells.max_discount - cells.min_discount) <= consensus_width + 1e-10
    )
    return pd.Series(
        np.where(known, (cells.discount >= threshold).astype(float), np.nan),
        index=cells.index,
    )


def scan_grid(grid, pre=4, post=8, first_full_week=2, last_full_week=52):
    """Scan a pair-by-source-week array; column zero is an unused sentinel."""
    rr, ww = np.where((grid[:, 2:53] == 1) & (grid[:, 1:52] == 0))
    rows = []
    for row, start0 in zip(rr, ww):
        start = int(start0 + 2)
        end = start
        while end < 53 and grid[row, end + 1] == 1:
            end += 1
        if end == 53 or grid[row, end + 1] != 0:
            continue
        eligible = start - pre >= first_full_week and end + post <= last_full_week
        observed = (
            eligible and np.isfinite(grid[row, start - pre : end + post + 1]).all()
        )
        quiet = (
            observed
            and (grid[row, start - pre : start] == 0).all()
            and (grid[row, end + 1 : end + post + 1] == 0).all()
        )
        rows.append(
            {
                "pair": int(row),
                "start": start,
                "end": end,
                "duration": end - start + 1,
                "calendar_eligible": bool(eligible),
                "full_price_window": bool(observed),
                "isolated_window": bool(quiet),
            }
        )
    return rows


def extract_runs(states, pre=4, post=8):
    """Single-pair interface to the same scanner used in the real-data audit."""
    grid = np.full((1, 54), np.nan)
    grid[0, 1:] = states.reindex(range(1, 54)).to_numpy()
    return [
        {k: v for k, v in row.items() if k != "pair"}
        for row in scan_grid(grid, pre=pre, post=post)
    ]


def audit_events(root):
    cfg = yaml.safe_load((root / "configs/analysis.yaml").read_text())
    c = pd.read_parquet(root / "data/processed/price_cells.parquet")
    reports = []
    all_rows = []
    keys = ["store_id", "product_id", "product_category"]
    pairs = c[keys].drop_duplicates().sort_values(keys).reset_index(drop=True)
    pairs["pair"] = np.arange(len(pairs))
    c = c.merge(pairs, how="left", on=keys, validate="many_to_one")
    cats = sorted(c.product_category.unique())
    for m in cfg["min_households_grid"]:
        for threshold in cfg["discount_thresholds"]:
            grid = np.full((len(pairs), 54), np.nan)
            grid[c.pair.to_numpy(), c.week.to_numpy()] = classify(
                c, threshold, m, cfg["consensus_width"]
            ).to_numpy()
            for post in cfg["post_weeks"]:
                rows = scan_grid(
                    grid,
                    cfg["pre_weeks"],
                    post,
                    cfg["first_full_week"],
                    cfg["last_full_week"],
                )
                e = (
                    pd.DataFrame(rows).merge(pairs, on="pair", validate="many_to_one")
                    if rows
                    else pd.DataFrame()
                )
                for category in cats:
                    a = e[e.product_category == category] if len(e) else pd.DataFrame()
                    isolated = a[a.isolated_window] if len(a) else a
                    reports.append(
                        {
                            "category": category,
                            "min_households": m,
                            "discount_threshold": threshold,
                            "post_weeks": post,
                            "bounded_runs": len(a),
                            "calendar_eligible_runs": (
                                int(a.calendar_eligible.sum()) if len(a) else 0
                            ),
                            "full_price_window_runs": (
                                int(a.full_price_window.sum()) if len(a) else 0
                            ),
                            "isolated_runs": len(isolated),
                            "isolated_stores": (
                                isolated.store_id.nunique() if len(isolated) else 0
                            ),
                            "isolated_products": (
                                isolated.product_id.nunique() if len(isolated) else 0
                            ),
                        }
                    )
                if len(e):
                    e["min_households"] = m
                    e["discount_threshold"] = threshold
                    e["post_weeks"] = post
                    all_rows.append(e)
    table = pd.DataFrame(reports)
    table.to_csv(root / "results/tables/event_feasibility.csv", index=False)
    if all_rows:
        pd.concat(all_rows).to_parquet(
            root / "data/processed/event_candidates.parquet", index=False
        )
    main = table[
        (table.min_households == cfg["main_min_households"])
        & (table.discount_threshold == cfg["main_discount_threshold"])
        & (table.post_weeks == cfg["main_post_weeks"])
    ]
    # A minimum adequacy screen, not a power calculation or causal guarantee.
    passed = main[
        (main.isolated_runs >= cfg["minimum_events"])
        & (main.isolated_stores >= cfg["minimum_stores"])
        & (main.isolated_products >= cfg["minimum_products"])
    ]
    decision = {
        "status": "PROCEED" if len(passed) else "STOP_RQ1",
        "min_events": cfg["minimum_events"],
        "min_stores": cfg["minimum_stores"],
        "min_products": cfg["minimum_products"],
        "categories_passing": passed.category.tolist(),
        "main_isolated_runs": int(main.isolated_runs.sum()),
        "note": "Counts are events, not independent randomized assignments. No effect size has been estimated.",
    }
    (root / "results/tables/feasibility_decision.json").write_text(
        json.dumps(decision, indent=2) + "\n"
    )
    print(
        table.groupby(["min_households", "discount_threshold", "post_weeks"])[
            ["bounded_runs", "full_price_window_runs", "isolated_runs"]
        ]
        .sum()
        .to_string(),
        flush=True,
    )
    print(main.to_string(index=False))
    print(decision)
    return decision


if __name__ == "__main__":
    audit_events(Path(__file__).resolve().parents[1])
