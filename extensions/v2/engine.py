"""Same-UPC matched event contrasts, including a distinct zero-preserving follow-up."""

import json
import numpy as np
import pandas as pd
from scipy.stats import t as t_dist
from src.event_study import summarize, cluster_mean, linear_summary
from extensions.v2.prepare import WORK, OUT, panel
from extensions.v2.scope import LABELS


def product_events(
    g, threshold=0.1, post=8, isolated=True, placebo=False, zero_preserving=False
):
    stores = np.sort(g.STORE.unique())
    nw = int(g.WEEK.max()) + 1
    ii = np.searchsorted(stores, g.STORE.to_numpy())
    ww = g.WEEK.to_numpy(int)

    def grid(col):
        a = np.full((len(stores), nw), np.nan)
        a[ii, ww] = g[col].to_numpy(float)
        return a

    disc, qty, rev = grid("discount"), grid("units"), grid("revenue")
    # A valid recorded zero quantity has zero sales; do not impute positive-sales prices.
    rev[qty == 0] = 0
    states = np.where(np.isfinite(disc), (disc >= threshold).astype(float), np.nan)
    states[np.isfinite(disc) & np.isclose(disc, threshold, atol=1e-10, rtol=0)] = 1
    starts = np.argwhere((states[:, 1:] == 1) & (states[:, :-1] == 0))
    candidates = []
    for i, w0 in starts:
        w = int(w0 + 1)
        end = w
        while end + 1 < nw and states[i, end + 1] == 1:
            end += 1
        candidates.append((int(i), w, end))
    if placebo:
        candidates = [
            (i, w, w) for i in range(len(stores)) for w in range(26, nw - post, 13)
        ]
    counts = dict(
        bounded_runs=0,
        length_and_calendar=0,
        price_window=0,
        isolated_window=0,
        pre_history=0,
        matched_events=0,
    )
    rows = []
    for i, start, end in candidates:
        if end + 1 >= nw or states[i, end + 1] != 0:
            continue
        counts["bounded_runs"] += 1
        dur = end - start + 1
        if start < 13 or end + post >= nw or dur > 4:
            continue
        counts["length_and_calendar"] += 1
        window = slice(start - 4, end + post + 1)
        price_window = slice(start - 4, end + 1) if zero_preserving else window
        if not np.isfinite(states[i, price_window]).all():
            continue
        counts["price_window"] += 1
        quiet = (states[i, start - 4 : start] == 0).all()
        if not zero_preserving:
            quiet = quiet and (states[i, end + 1 : end + post + 1] == 0).all()
        if placebo:
            quiet = quiet and (states[i, start : end + 1] == 0).all()
        if isolated and not quiet:
            continue
        counts["isolated_window"] += 1
        hist = qty[:, start - 12 : start - 4]
        nn = np.isfinite(hist).sum(axis=1)
        means = np.divide(
            np.nansum(hist, axis=1), nn, out=np.full(len(stores), np.nan), where=nn > 0
        )
        if nn[i] < 6 or means[i] < 1:
            continue
        counts["pre_history"] += 1
        controls = np.flatnonzero(
            (states[:, price_window] == 0).all(axis=1) & (nn >= 6) & (means >= 1)
        )
        controls = controls[controls != i]
        dist = np.abs(np.log(means[controls] / means[i]))
        controls = controls[dist <= np.log(2)]
        if zero_preserving:
            controls = controls[np.isfinite(qty[controls, window]).all(axis=1)]
        if len(controls) < 3:
            continue
        controls = sorted(
            controls, key=lambda j: (abs(np.log(means[j] / means[i])), stores[j])
        )[:5]
        selected = np.array([i] + controls)
        if not np.isfinite(qty[selected, window]).all():
            continue
        if not zero_preserving and not np.isfinite(rev[selected, window]).all():
            continue
        record = dict(
            store=int(stores[i]),
            start=start,
            end=end,
            duration=dur,
            n_controls=len(controls),
            controls=",".join(str(stores[j]) for j in controls),
            training_mean=means[i],
            discount=float(np.nanmean(disc[i, start : end + 1])),
            pre_units=float(qty[i, start - 4 : start].mean()),
            post_price_unknown=float(
                np.isnan(states[i, end + 1 : end + post + 1]).mean()
            ),
            post_repeat_sale=float((states[i, end + 1 : end + post + 1] == 1).mean()),
            controls_post_price_unknown=float(
                np.isnan(states[controls, end + 1 : end + post + 1]).mean()
            ),
            controls_post_repeat_sale=float(
                (states[controls, end + 1 : end + post + 1] == 1).mean()
            ),
            post_zero_sales=float((qty[i, end + 1 : end + post + 1] == 0).mean()),
        )
        for arr, label in [(qty, "units"), (rev, "revenue")]:
            treated = arr[i]
            control = arr[controls].mean(axis=0)
            diff = treated - control
            baseline = diff[start - 4 : start].mean()
            for k in range(-4, 0):
                record[f"{label}_{k}"] = float(diff[start + k] - baseline)
            record[f"{label}_S"] = float(diff[start : end + 1].sum() - dur * baseline)
            for k in range(1, post + 1):
                record[f"{label}_{k}"] = float(diff[end + k] - baseline)
            for n, val in [
                ("treated_pre", treated[start - 4 : start].mean()),
                ("control_pre", control[start - 4 : start].mean()),
                ("treated_sale", treated[start : end + 1].sum()),
                ("control_sale", control[start : end + 1].sum()),
            ]:
                record[f"{label}_{n}"] = float(val)
            for k in range(1, post + 1):
                record[f"{label}_treated_post{k}"] = float(treated[end + k])
                record[f"{label}_control_post{k}"] = float(control[end + k])
        rows.append(record)
        counts["matched_events"] += 1
    return rows, counts


def match(data, **kwargs):
    rows = []
    counts = {}
    for upc, g in data.groupby("UPC", sort=True):
        e, c = product_events(g, **kwargs)
        rows.extend([dict(r, upc=upc) for r in e])
        for k, v in c.items():
            counts[k] = counts.get(k, 0) + v
    return pd.DataFrame(rows), counts


def support(e):
    return dict(
        n_events=len(e),
        products=e.upc.nunique() if len(e) else 0,
        stores=e.store.nunique() if len(e) else 0,
        main_eligible=(
            bool(len(e) >= 100 and e.upc.nunique() >= 30 and e.store.nunique() >= 20)
            if len(e)
            else False
        ),
    )


def save_summary(e, category, spec, post=8):
    if len(e) < 2 or e.upc.nunique() < 2:
        return
    # Keep outcome samples explicit if revenue is unavailable for a positive quantity.
    all_names = [
        f"{o}_{k}"
        for o in ["units", "revenue"]
        for k in (["S"] + list(range(-4, 0)) + list(range(1, post + 1)))
    ]
    valid = np.isfinite(e[all_names]).all(axis=1)
    if not valid.all():
        raise ValueError(
            f"Positive-sale revenue missing for {category}/{spec}: report separately before pooling"
        )
    tab, coef, cov = summarize(e, category, spec, post)
    if post == 12:
        extra = []
        for outcome in ["units", "revenue"]:
            names = (
                [f"{outcome}_{k}" for k in range(-4, 0)]
                + [f"{outcome}_S"]
                + [f"{outcome}_{k}" for k in range(1, 13)]
            )
            mu, vc, g = cluster_mean(e[names], e.upc)
            common = tab[tab.outcome.eq(outcome)].iloc[0].to_dict()
            for metric, first in [("C", 4), ("P", 5)]:
                w = np.zeros(len(names))
                w[first:] = 1
                extra.append(
                    dict(
                        common,
                        metric=metric,
                        horizon=12,
                        **linear_summary(mu, vc, w, g),
                    )
                )
        tab = pd.concat([tab, pd.DataFrame(extra)], ignore_index=True)
    tab["main_eligible"] = support(e)["main_eligible"]
    tab["p_value"] = 2 * t_dist.sf(
        np.abs(tab.estimate / tab.se), tab.product_clusters - 1
    )
    tab.to_csv(OUT / f"effects_{category}_{spec}.csv", index=False)
    coef.to_csv(OUT / f"dynamic_{category}_{spec}.csv", index=False)
    (OUT / f"covariance_{category}_{spec}.json").write_text(json.dumps(cov) + "\n")
    if spec in ["main", "zero_preserving", "equal_upc"]:
        z = e.copy()
        for c in z.columns:
            if c.startswith("units_"):
                z[c] = z[c] / z.training_mean
        nt, _, _ = summarize(z, category, spec, post)
        nt[nt.outcome.eq("units")].to_csv(
            OUT / f"normalized_{category}_{spec}.csv", index=False
        )


def run(category, spec="main", lookback=13, quantile=0.9, **kwargs):
    done = OUT / f"selection_{category}_{spec}.json"
    if done.exists():
        return pd.read_parquet(WORK / f"events_{category}_{spec}.parquet")
    path = panel(category, lookback, quantile)
    data = pd.read_parquet(
        path, columns=["STORE", "UPC", "WEEK", "units", "discount", "revenue"]
    )
    e, counts = match(data, **kwargs)
    del data
    e.to_parquet(WORK / f"events_{category}_{spec}.parquet", index=False)
    save_summary(e, category, spec, kwargs.get("post", 8))
    counts.update(support(e))
    counts.update(category=category, specification=spec)
    done.write_text(json.dumps(counts, indent=2, default=int) + "\n")
    print("ESTIMATED", category, spec, counts, flush=True)
    return e


if __name__ == "__main__":
    for c in LABELS:
        run(c)
