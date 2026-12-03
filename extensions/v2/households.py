"""Purchaser-conditional household associations, kept separate from store estimates."""

import json
import numpy as np
import pandas as pd
from scipy.stats import t as t_dist
from linearmodels.panel import PanelOLS
from src.household_analysis import restricted_wait
from src.preprocessing import price_fields, safe_product_join
from extensions.v2.prepare import ROOT, OUT, WORK
from extensions.v2.scope import HOUSEHOLD


def fit(frame, outcome, entity, controls, spec):
    d = frame[frame.groupby(entity)[entity].transform("size") >= 2].copy()
    v = d.groupby(entity).sale.nunique()
    varying = set(v[v.gt(1)].index)
    nh = d.loc[d[entity].isin(varying), "household_id"].nunique()
    common = dict(
        specification=spec,
        outcome=outcome,
        n_observations=len(d),
        household_clusters=d.household_id.nunique(),
        varying_entities=len(varying),
        varying_households=nh,
        entity_effect=entity,
        evidence_tier=(
            "main" if nh >= 100 else "exploratory" if nh >= 50 else "descriptive_only"
        ),
    )
    if nh < 10:
        return dict(common, status="insufficient_within_variation")
    d["occasion"] = np.arange(len(d))
    d = d.set_index([entity, "occasion"])
    regressors = ["sale"] + [c for c in controls if d[c].nunique() > 1]
    model = PanelOLS(
        d[outcome].astype(float),
        d[regressors].astype(float),
        entity_effects=True,
        other_effects=d[["week"]],
        drop_absorbed=True,
    )
    cl = pd.DataFrame(
        {"household": pd.Categorical(d.household_id).codes}, index=d.index
    )
    result = model.fit(cov_type="clustered", clusters=cl, group_debias=True)
    if "sale" not in result.params:
        return dict(common, status="sale_not_identified")
    b = float(result.params["sale"])
    se = float(result.std_errors["sale"])
    g = common["household_clusters"]
    crit = t_dist.ppf(0.975, g - 1)
    return dict(
        common,
        status="estimated",
        estimate=b,
        se=se,
        ci_low=b - crit * se,
        ci_high=b + crit * se,
        p_value=2 * t_dist.sf(abs(b / se), g - 1),
        controls=",".join(c for c in result.params.index if c != "sale"),
    )


def run():
    t = pd.read_parquet(ROOT / "data/processed/transactions.parquet")
    p = pd.read_parquet(ROOT / "data/processed/products.parquet")
    t = safe_product_join(t, p)
    t["date"] = (
        pd.to_datetime(t.transaction_timestamp, utc=True)
        .dt.tz_convert("America/New_York")
        .dt.tz_localize(None)
        .dt.normalize()
    )
    end = t.date.max()
    t = t[
        (t.quantity > 0) & (t.sales_value > 0) & (t.sales_value >= t.coupon_disc)
    ].copy()
    t = price_fields(t)
    results = []
    coverage = []
    curves = []
    for c, (cat, types) in HOUSEHOLD.items():
        z = t[t.product_category.eq(cat) & t.product_type.isin(types)].copy()
        z["sale"] = (z.retail_discount_rate >= 0.1).astype(int)
        z["coupon"] = (z.coupon_disc + z.coupon_match_disc > 0).astype(int)
        z["entity"] = z.household_id.astype(str) + "|" + z.product_id.astype(str)

        def add(data, outcome, entity, controls, spec):
            results.append(
                dict(
                    category=c,
                    mixed_household_scope=(c == "ptw"),
                    **fit(data, outcome, entity, controls, spec)
                )
            )

        add(z, "quantity", "entity", ["coupon"], "quantity")
        d = z.groupby(["household_id", "date"], as_index=False).agg(
            quantity=("quantity", "sum"),
            sales_value=("sales_value", "sum"),
            retail_disc=("retail_disc", "sum"),
            coupon_disc=("coupon_disc", "sum"),
            coupon_match_disc=("coupon_match_disc", "sum"),
            week=("week", "min"),
        )
        d = d.sort_values(["household_id", "date"])
        d["next_date"] = d.groupby("household_id").date.shift(-1)
        d["wait56"] = restricted_wait(d.next_date, d.date)
        d["sale"] = (
            d.retail_disc / (d.sales_value + d.retail_disc + d.coupon_match_disc) >= 0.1
        ).astype(int)
        d["coupon"] = (d.coupon_disc + d.coupon_match_disc > 0).astype(int)
        d["log_quantity"] = np.log(d.quantity)
        d["hh_entity"] = d.household_id
        gaps = d.groupby("household_id").date.diff().dt.days
        prior = gaps.groupby(d.household_id).transform(
            lambda a: a.shift(1).expanding(min_periods=2).median()
        )
        d["prior_gap_missing"] = prior.isna().astype(int)
        d["log_prior_gap"] = np.log1p(prior.fillna(56))
        e = d[d.date <= end - pd.Timedelta(days=56)].copy()
        add(e, "wait56", "hh_entity", ["coupon"], "wait56")
        add(
            e,
            "wait56",
            "hh_entity",
            ["coupon", "log_quantity"],
            "wait56_given_quantity",
        )
        add(
            e,
            "wait56",
            "hh_entity",
            ["coupon", "log_prior_gap", "prior_gap_missing"],
            "wait56_prior_history",
        )
        e["next_56_purchase_days"] = 0
        e["next_56_quantity"] = 0.0
        for hh, idx in e.groupby("household_id").groups.items():
            h = d[d.household_id == hh]
            dates = h.date.to_numpy()
            prefix = np.r_[0.0, np.cumsum(h.quantity)]
            starts = e.loc[idx, "date"].to_numpy()
            stops = starts + np.timedelta64(56, "D")
            l = np.searchsorted(dates, starts, side="right")
            r = np.searchsorted(dates, stops, side="right")
            e.loc[idx, "next_56_purchase_days"] = r - l
            e.loc[idx, "next_56_quantity"] = prefix[r] - prefix[l]
        e["total_56_quantity"] = e.quantity + e.next_56_quantity
        for outcome in [
            "next_56_purchase_days",
            "next_56_quantity",
            "total_56_quantity",
        ]:
            add(e, outcome, "hh_entity", ["coupon"], "followup56")
        # Same-day same-product purchases: aggregation check and UPC-return interval.
        u = z.groupby(["household_id", "product_id", "date"], as_index=False).agg(
            quantity=("quantity", "sum"),
            sales_value=("sales_value", "sum"),
            retail_disc=("retail_disc", "sum"),
            coupon_disc=("coupon_disc", "sum"),
            coupon_match_disc=("coupon_match_disc", "sum"),
            week=("week", "min"),
        )
        u["entity"] = u.household_id.astype(str) + "|" + u.product_id.astype(str)
        u["sale"] = (
            u.retail_disc / (u.sales_value + u.retail_disc + u.coupon_match_disc) >= 0.1
        ).astype(int)
        u["coupon"] = (u.coupon_disc + u.coupon_match_disc > 0).astype(int)
        add(u, "quantity", "entity", ["coupon"], "quantity_same_day")
        u = u.sort_values(["entity", "date"])
        u["next_date"] = u.groupby("entity").date.shift(-1)
        u["wait56"] = restricted_wait(u.next_date, u.date)
        ue = u[u.date <= end - pd.Timedelta(days=56)]
        add(ue, "wait56", "entity", ["coupon"], "same_upc_wait56")
        coverage.append(
            dict(
                category=c,
                purchase_lines=len(z),
                households=z.household_id.nunique(),
                products=z.product_id.nunique(),
                category_days=len(d),
                eligible_56day_starts=len(e),
                late_starts=len(d) - len(e),
                no_return_within56=int(e.wait56.eq(56).sum()),
                prior_gap_available=int(e.prior_gap_missing.eq(0).sum()),
                mixed_household_scope=(c == "ptw"),
            )
        )
        for sale, g in e.groupby("sale"):
            for day in range(56):
                curves.append(
                    dict(
                        category=c,
                        sale=int(sale),
                        day=day,
                        share_without_return=float((g.wait56 > day).mean()),
                        n_index_purchases=len(g),
                    )
                )
        print("HOUSEHOLD", c, "lines", len(z), "56-day starts", len(e), flush=True)
    pd.DataFrame(results).to_csv(OUT / "household_effects.csv", index=False)
    pd.DataFrame(coverage).to_csv(OUT / "household_coverage.csv", index=False)
    pd.DataFrame(curves).to_csv(OUT / "household_curves.csv", index=False)


if __name__ == "__main__":
    run()
