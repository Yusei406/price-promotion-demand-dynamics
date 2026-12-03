"""Small artificial examples test rules only. They are not research data."""

import numpy as np
import pandas as pd
import pytest
from src.preprocessing import price_fields, safe_product_join
from src.promotion_detection import classify, extract_runs


def test_discount_sign_and_coupon_accounting():
    x = pd.DataFrame(
        {
            "quantity": [2, 1, 1, 0],
            "sales_value": [3.34, 2.89, 0.2, 1.0],
            "retail_disc": [0.36, 0, 0, 0],
            "coupon_disc": [0, 0.55, 0.4, 0],
            "coupon_match_disc": [0, 0.45, 0, 0],
        }
    )
    p = price_fields(x)
    assert p.reference_price_unit.iloc[0] == pytest.approx(1.85)
    assert p.loyalty_price_unit.iloc[0] == pytest.approx(1.67)
    assert p.customer_payment_unit.iloc[1] == pytest.approx(2.34)
    assert p.loyalty_price_unit.iloc[1] == pytest.approx(3.34)
    assert np.isnan(p.customer_payment_unit.iloc[2])
    assert np.isnan(p.reference_price_unit.iloc[3])


def test_manufacturer_coupon_is_not_retail_sale():
    p = price_fields(
        pd.DataFrame(
            {
                "quantity": [1],
                "sales_value": [3.0],
                "retail_disc": [0.0],
                "coupon_disc": [1.0],
                "coupon_match_disc": [0.0],
            }
        )
    )
    assert p.retail_discount_rate.iloc[0] == 0
    assert p.customer_payment_unit.iloc[0] == 2


def test_unknown_price_is_not_no_sale():
    c = pd.DataFrame(
        {
            "n_households": [1, 2, 3, 2],
            "min_discount": [0.2, 0.15, 0, 0.09],
            "max_discount": [0.2, 0.4, 0, 0.11],
            "discount": [0.2, 0.25, 0, 0.1],
        }
    )
    state = classify(c)
    assert state.isna().tolist() == [True, True, False, False]
    assert state.iloc[2:].tolist() == [0, 1]


def test_sale_run_and_followup():
    s = pd.Series(0.0, index=range(1, 54))
    s.loc[10:12] = 1
    e = extract_runs(s)
    assert len(e) == 1 and e[0]["duration"] == 3
    assert e[0]["isolated_window"]
    s.loc[15] = np.nan
    assert not extract_runs(s)[0]["full_price_window"]


def test_repeated_sale_is_not_isolated():
    s = pd.Series(0.0, index=range(1, 54))
    s.loc[[10, 14]] = 1
    e = extract_runs(s)
    assert len(e) == 2
    assert e[0]["full_price_window"] and not e[0]["isolated_window"]


def test_unobserved_start_and_end_do_not_define_events():
    s = pd.Series(0.0, index=range(1, 54))
    s.loc[10] = 1
    s.loc[9] = np.nan
    assert extract_runs(s) == []
    s.loc[9] = 0
    s.loc[11] = np.nan
    assert extract_runs(s) == []


def test_partial_edge_weeks_excluded():
    s = pd.Series(0.0, index=range(1, 54))
    s.loc[5] = 1
    assert not extract_runs(s)[0]["calendar_eligible"]
    s.loc[5] = 0
    s.loc[45] = 1
    assert not extract_runs(s)[0]["calendar_eligible"]


def test_product_join_rejects_duplicate_key_and_preserves_unmatched():
    t = pd.DataFrame(
        {"product_id": ["a", "b"], "quantity": [2.0, 1.0], "sales_value": [4.0, 3.0]}
    )
    p = pd.DataFrame({"product_id": ["a"], "category": ["A"]})
    j = safe_product_join(t, p)
    assert len(j) == 2 and j.sales_value.sum() == 7
    assert (j["_merge"] == "left_only").sum() == 1
    with pytest.raises(pd.errors.MergeError):
        safe_product_join(t, pd.concat([p, p]))
