"""Matched same-UPC / same-calendar-time event contrasts with product clustering.

Observational contrasts, not a randomized or fully identified causal effect.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import t as t_dist, chi2


def cluster_mean(values, groups):
    """Equal-event mean and cluster sandwich covariance of that mean."""
    y = np.asarray(values, float)
    groups = np.asarray(groups)
    if y.ndim == 1:
        y = y[:, None]
    n = len(y)
    unique = np.unique(groups)
    g = len(unique)
    if n < 2 or g < 2:
        raise ValueError("At least two clusters required")
    mu = y.mean(axis=0)
    u = y - mu
    sums = np.vstack([u[groups == key].sum(axis=0) for key in unique])
    cov = (g / (g - 1)) * (sums.T @ sums) / (n * n)
    return mu, cov, g


def linear_summary(mu, cov, weights, clusters):
    w = np.asarray(weights, float)
    mean = float(w @ mu)
    se = float(np.sqrt(max(w @ cov @ w, 0)))
    crit = t_dist.ppf(0.975, clusters - 1)
    return dict(estimate=mean, se=se, ci_low=mean - crit * se, ci_high=mean + crit * se)


def _events_for_product(g, threshold, post, isolated=True, placebo=False):
    stores = sorted(g.STORE.unique())
    nweek = int(g.WEEK.max()) + 1

    def grid(col):
        return (
            g.pivot(index="STORE", columns="WEEK", values=col)
            .reindex(index=stores, columns=range(nweek))
            .to_numpy(float)
        )

    disc = grid("discount")
    qty = grid("units")
    rev = grid("revenue")
    states = np.where(np.isfinite(disc), (disc >= threshold).astype(float), np.nan)
    # Price reconstruction has a narrow numeric tolerance at exact thresholds.
    states[np.isfinite(disc) & np.isclose(disc, threshold, atol=1e-10, rtol=0)] = 1
    starts = np.argwhere((states[:, 1:] == 1) & (states[:, :-1] == 0))
    candidates = []
    for i, w0 in starts:
        w = int(w0 + 1)
        end = w
        while end + 1 < nweek and states[i, end + 1] == 1:
            end += 1
        candidates.append((int(i), w, end))
    if placebo:
        # Deterministic spacing fixed independently of quantities and of significance.
        candidates = [
            (i, w, w) for i in range(len(stores)) for w in range(26, nweek - post, 13)
        ]
    rows = []
    counts = {
        "bounded_runs": 0,
        "length_and_calendar": 0,
        "price_window": 0,
        "isolated_window": 0,
        "pre_history": 0,
        "matched_events": 0,
    }
    for i, start, end in candidates:
        if end + 1 >= nweek or states[i, end + 1] != 0:
            continue
        counts["bounded_runs"] += 1
        duration = end - start + 1
        if start < 13 or end + post >= nweek or duration > 4:
            continue
        counts["length_and_calendar"] += 1
        window = slice(start - 4, end + post + 1)
        if not np.isfinite(states[i, window]).all():
            continue
        counts["price_window"] += 1
        quiet = (states[i, start - 4 : start] == 0).all() and (
            states[i, end + 1 : end + post + 1] == 0
        ).all()
        if placebo:
            quiet = quiet and (states[i, start : end + 1] == 0).all()
        if isolated and not quiet:
            continue
        counts["isolated_window"] += 1
        history = qty[:, start - 12 : start - 4]
        train_n = np.isfinite(history).sum(axis=1)
        train_mean = np.divide(
            np.nansum(history, axis=1),
            train_n,
            out=np.full(len(stores), np.nan),
            where=train_n > 0,
        )
        if train_n[i] < 6 or train_mean[i] < 1:
            continue
        counts["pre_history"] += 1
        controls = np.flatnonzero(
            (states[:, window] == 0).all(axis=1) & (train_n >= 6) & (train_mean >= 1)
        )
        controls = controls[controls != i]
        distance = np.abs(np.log(train_mean[controls] / train_mean[i]))
        controls = controls[distance <= np.log(2)]
        if len(controls) < 3:
            continue
        # Sort by distance then store ID for deterministic ties.
        controls = sorted(
            controls,
            key=lambda j: (abs(np.log(train_mean[j] / train_mean[i])), stores[j]),
        )[:5]
        if not np.isfinite(qty[np.array([i] + controls), window]).all():
            continue
        if not np.isfinite(rev[np.array([i] + controls), window]).all():
            continue
        record = {
            "store": int(stores[i]),
            "start": start,
            "end": end,
            "duration": duration,
            "n_controls": len(controls),
            "controls": ",".join(str(stores[j]) for j in controls),
            "training_mean": train_mean[i],
            "discount": float(np.nanmean(disc[i, start : end + 1])),
            "pre_units": float(qty[i, start - 4 : start].mean()),
        }
        for arr, label in [(qty, "units"), (rev, "revenue")]:
            treated = arr[i]
            control = arr[controls].mean(axis=0)
            diff = treated - control
            baseline = diff[start - 4 : start].mean()
            for k in range(-4, 0):
                record[f"{label}_{k}"] = float(diff[start + k] - baseline)
            record[f"{label}_S"] = float(
                diff[start : end + 1].sum() - duration * baseline
            )
            for k in range(1, post + 1):
                record[f"{label}_{k}"] = float(diff[end + k] - baseline)
            record[f"{label}_treated_pre"] = float(treated[start - 4 : start].mean())
            record[f"{label}_control_pre"] = float(control[start - 4 : start].mean())
            record[f"{label}_treated_sale"] = float(treated[start : end + 1].sum())
            record[f"{label}_control_sale"] = float(control[start : end + 1].sum())
            for k in range(1, post + 1):
                record[f"{label}_treated_post{k}"] = float(treated[end + k])
                record[f"{label}_control_post{k}"] = float(control[end + k])
        rows.append(record)
        counts["matched_events"] += 1
    return rows, counts


def match_events(panel, threshold=0.1, post=8, isolated=True, placebo=False):
    rows = []
    totals = {}
    for upc, g in panel.groupby("UPC", sort=True):
        events, counts = _events_for_product(g, threshold, post, isolated, placebo)
        rows.extend([dict(e, upc=upc) for e in events])
        for k, v in counts.items():
            totals[k] = totals.get(k, 0) + v
    return pd.DataFrame(rows), totals


def summarize(events, category, specification, post=8):
    results = []
    coefficients = []
    covariances = {}
    for outcome in ["units", "revenue"]:
        names = (
            [f"{outcome}_{k}" for k in range(-4, 0)]
            + [f"{outcome}_S"]
            + [f"{outcome}_{k}" for k in range(1, post + 1)]
        )
        mu, cov, g = cluster_mean(events[names].to_numpy(), events.upc)
        covariances[outcome] = {"columns": names, "covariance": cov.tolist()}
        common = {
            "category": category,
            "specification": specification,
            "outcome": outcome,
            "n_events": len(events),
            "product_clusters": g,
            "stores": events.store.nunique(),
            "mean_duration": events.duration.mean(),
            "mean_pre_units": events.pre_units.mean(),
        }
        for j, name in enumerate(names):
            w = np.eye(len(names))[j]
            coefficients.append(
                dict(common, term=name, **linear_summary(mu, cov, w, g))
            )
        for horizon in [0, 2, 4, 8]:
            if horizon > post:
                continue
            w = np.zeros(len(names))
            w[4 : 5 + horizon] = 1
            results.append(
                dict(
                    common,
                    metric="S" if horizon == 0 else "C",
                    horizon=horizon,
                    **linear_summary(mu, cov, w, g),
                )
            )
            if horizon:
                w[4] = 0
                p = linear_summary(mu, cov, w, g)
                results.append(dict(common, metric="P", horizon=horizon, **p))
                s = linear_summary(mu, cov, np.eye(len(names))[4], g)
                if s["ci_low"] > 0:
                    grad = -100 * w / mu[4]
                    grad[4] = 100 * p["estimate"] / (mu[4] ** 2)
                    se = np.sqrt(max(grad @ cov @ grad, 0))
                    ratio = -100 * p["estimate"] / mu[4]
                    crit = t_dist.ppf(0.975, g - 1)
                    results.append(
                        dict(
                            common,
                            metric="offset_pct",
                            horizon=horizon,
                            estimate=ratio,
                            se=se,
                            ci_low=ratio - crit * se,
                            ci_high=ratio + crit * se,
                        )
                    )
        # Pre-window effects sum to zero by construction: test three independent entries.
        vv = cov[:3, :3]
        stat = float(mu[:3] @ np.linalg.pinv(vv) @ mu[:3])
        results.append(
            dict(
                common,
                metric="pretrend_wald_p",
                horizon=-1,
                estimate=float(chi2.sf(stat, np.linalg.matrix_rank(vv))),
                se=np.nan,
                ci_low=np.nan,
                ci_high=np.nan,
            )
        )
        # Standard error sensitivity to common calendar shocks (13-week blocks).
        blocks = (events.start // 13).to_numpy()
        if len(np.unique(blocks)) >= 2:
            bm, bc, bg = cluster_mean(events[names].to_numpy(), blocks)
            w = np.zeros(len(names))
            w[4:] = 1
            results.append(
                dict(
                    common,
                    metric="C_calendar_block_CI",
                    horizon=post,
                    **linear_summary(bm, bc, w, bg),
                )
            )
    return pd.DataFrame(results), pd.DataFrame(coefficients), covariances


def run_store_effects(
    root,
    category="lnd",
    threshold=0.1,
    post=8,
    lookback=13,
    quantile=0.9,
    specification="main",
    isolated=True,
    placebo=False,
):
    panel = pd.read_parquet(
        root / f"data/processed/store_panel_{category}_{lookback}_{quantile}.parquet"
    )
    events, counts = match_events(panel, threshold, post, isolated, placebo)
    (
        root / f"results/tables/event_selection_{category}_{specification}.json"
    ).write_text(json.dumps(counts, indent=2) + "\n")
    print(category, specification, counts, flush=True)
    if len(events) < 30 or events.upc.nunique() < 10:
        print(
            "INSUFFICIENT SUPPORT:",
            len(events),
            "events",
            events.upc.nunique() if len(events) else 0,
            "products",
            flush=True,
        )
        return None
    events.to_parquet(
        root / f"data/processed/matched_events_{category}_{specification}.parquet",
        index=False,
    )
    results, coefs, cov = summarize(events, category, specification, post)
    results.to_csv(
        root / f"results/tables/effects_{category}_{specification}.csv", index=False
    )
    coefs.to_csv(
        root / f"results/tables/dynamic_{category}_{specification}.csv", index=False
    )
    (root / f"results/tables/covariance_{category}_{specification}.json").write_text(
        json.dumps(cov, indent=2) + "\n"
    )
    print(
        results.query(
            "outcome=='units' and metric in ['S','C','P','offset_pct','pretrend_wald_p']"
        ).to_string(index=False),
        flush=True,
    )
    return events


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    for c in ["lnd", "tti"]:
        run_store_effects(root, c)
