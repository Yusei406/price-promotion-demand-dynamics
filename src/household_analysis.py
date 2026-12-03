"""Purchaser-conditional associations in completejourney, separate from store data."""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import t as t_dist
from linearmodels.panel import PanelOLS
from src.preprocessing import price_fields, safe_product_join

CATEGORIES = {"LAUNDRY DETERGENTS": "lnd", "BATH TISSUES": "tti"}


def fit_within(frame, outcome, entity, controls, spec):
    d = frame.copy()
    # Singleton groups contain no within-entity information; treatment and outcome are never imputed.
    d = d[d.groupby(entity)[entity].transform("size") >= 2].copy()
    d["occasion"] = np.arange(len(d))
    d = d.set_index([entity, "occasion"])
    regressors = ["sale"] + controls
    model = PanelOLS(
        d[outcome].astype(float),
        d[regressors].astype(float),
        entity_effects=True,
        other_effects=d[["week"]],
        drop_absorbed=False,
    )
    clusters = pd.DataFrame(
        {"household": pd.Categorical(d.household_id).codes}, index=d.index
    )
    result = model.fit(cov_type="clustered", clusters=clusters, group_debias=True)
    beta = float(result.params["sale"])
    se = float(result.std_errors["sale"])
    g = d.household_id.nunique()
    crit = t_dist.ppf(0.975, g - 1)
    return {
        "specification": spec,
        "outcome": outcome,
        "estimate": beta,
        "se": se,
        "ci_low": beta - crit * se,
        "ci_high": beta + crit * se,
        "n_observations": len(d),
        "household_clusters": g,
        "entities": d.index.get_level_values(0).nunique(),
        "entities_with_sale_variation": int(
            d.reset_index().groupby(entity).sale.nunique().gt(1).sum()
        ),
        "entity_effect": entity,
        "calendar_week_effect": True,
        "controls": ",".join(controls),
    }


def restricted_wait(next_date, current_date, horizon=56):
    """No next recorded purchase becomes the restriction horizon, not a dropped row."""
    gap = (next_date - current_date).dt.days
    return gap.clip(upper=horizon).fillna(horizon)


def household_analysis(root):
    t = pd.read_parquet(root / "data/processed/transactions.parquet")
    p = pd.read_parquet(root / "data/processed/products.parquet")
    t = safe_product_join(t, p)
    # pyreadr returns the original POSIXct numeric timestamps as naive UTC.
    t["date"] = (
        pd.to_datetime(t.transaction_timestamp, utc=True)
        .dt.tz_convert("America/New_York")
        .dt.tz_localize(None)
        .dt.normalize()
    )
    end = t.date.max()
    selected = t[
        t.product_category.isin(CATEGORIES)
        & (t.quantity > 0)
        & (t.sales_value > 0)
        & (t.sales_value >= t.coupon_disc)
    ].copy()
    selected = price_fields(selected)
    results = []
    coverage = []
    curves = []
    for category, label in CATEGORIES.items():
        z = selected[selected.product_category == category].copy()
        z["sale"] = (z.retail_discount_rate >= 0.1).astype(int)
        z["coupon"] = (z.coupon_disc + z.coupon_match_disc > 0).astype(int)
        z["entity"] = z.household_id.astype(str) + "|" + z.product_id.astype(str)
        results.append(
            dict(
                category=label,
                **fit_within(
                    z,
                    "quantity",
                    "entity",
                    ["coupon"],
                    "same_household_product_quantity",
                ),
            )
        )
        # Purchase occasions are category-days, so multiple baskets on a day do not create zero waits.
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
        # End-of-dataset censoring is handled by a fixed 56-day estimand and a start-date restriction.
        eligible = d[d.date <= end - pd.Timedelta(days=56)].copy()
        results.append(
            dict(
                category=label,
                **fit_within(
                    eligible,
                    "wait56",
                    "hh_entity",
                    ["coupon"],
                    "category_wait_56_total",
                ),
            )
        )
        results.append(
            dict(
                category=label,
                **fit_within(
                    eligible,
                    "wait56",
                    "hh_entity",
                    ["coupon", "log_quantity"],
                    "category_wait_56_given_quantity",
                ),
            )
        )
        # Future 56-day recorded category shopping and quantity, conditional on an observed index purchase.
        eligible["next_56_purchase_days"] = 0
        eligible["next_56_quantity"] = 0.0
        for hh, idx in eligible.groupby("household_id").groups.items():
            hist = d[d.household_id == hh]
            dates = hist.date.to_numpy()
            quantities = hist.quantity.to_numpy()
            prefix = np.r_[0.0, np.cumsum(quantities)]
            for row in idx:
                start = eligible.loc[row, "date"].to_datetime64()
                stop = start + np.timedelta64(56, "D")
                left = np.searchsorted(dates, start, side="right")
                right = np.searchsorted(dates, stop, side="right")
                eligible.loc[row, "next_56_purchase_days"] = right - left
                eligible.loc[row, "next_56_quantity"] = prefix[right] - prefix[left]
        eligible["total_56_quantity"] = eligible.quantity + eligible.next_56_quantity
        for outcome in [
            "next_56_purchase_days",
            "next_56_quantity",
            "total_56_quantity",
        ]:
            results.append(
                dict(
                    category=label,
                    **fit_within(
                        eligible,
                        outcome,
                        "hh_entity",
                        ["coupon"],
                        "category_followup_56",
                    ),
                )
            )
        coverage.append(
            {
                "category": label,
                "purchase_lines": len(z),
                "households": z.household_id.nunique(),
                "category_days": len(d),
                "eligible_56day_starts": len(eligible),
                "excluded_late_starts": len(d) - len(eligible),
                "eligible_without_next_within56": int((eligible.wait56 == 56).sum()),
                "administrative_end": str(end.date()),
            }
        )
        for sale, g in eligible.groupby("sale"):
            for day in range(0, 57):
                # P(wait > day) before day 56; at day 56 the restricted variable is censored.
                if day == 56:
                    continue
                curves.append(
                    {
                        "category": label,
                        "sale": sale,
                        "day": day,
                        "share_without_next_purchase": float((g.wait56 > day).mean()),
                        "n_index_purchases": len(g),
                    }
                )
        eligible.to_parquet(
            root / f"data/processed/household_occasions_{label}.parquet", index=False
        )
    pd.DataFrame(results).to_csv(
        root / "results/tables/household_associations.csv", index=False
    )
    pd.DataFrame(curves).to_csv(
        root / "results/tables/household_wait_curves.csv", index=False
    )
    (root / "results/tables/household_analysis_coverage.json").write_text(
        json.dumps(coverage, indent=2, default=int) + "\n"
    )
    print(pd.DataFrame(results).to_string(index=False), flush=True)
    return pd.DataFrame(results)


if __name__ == "__main__":
    household_analysis(Path(__file__).resolve().parents[1])
