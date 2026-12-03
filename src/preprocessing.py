"""Shared accounting and join rules. Never infer a price from a zero purchase."""

import numpy as np
import pandas as pd


def price_fields(frame):
    x = frame.copy()
    valid = (
        (x.quantity > 0)
        & (x.sales_value > 0)
        & (x[["retail_disc", "coupon_disc", "coupon_match_disc"]] >= 0).all(axis=1)
    )
    q = x.quantity.where(valid)
    x["retailer_receipt_unit"] = x.sales_value / q
    x["customer_payment_unit"] = (x.sales_value - x.coupon_disc) / q
    x["loyalty_price_unit"] = (x.sales_value + x.coupon_match_disc) / q
    x["reference_price_unit"] = (
        x.sales_value + x.coupon_match_disc + x.retail_disc
    ) / q
    x["retail_discount_rate"] = x.retail_disc / (
        x.sales_value + x.coupon_match_disc + x.retail_disc
    ).where(valid)
    # Negative net payments are anomalies to audit, not negative observed prices.
    x.loc[x.customer_payment_unit < 0, "customer_payment_unit"] = np.nan
    return x


def safe_product_join(transactions, products):
    before = transactions[["quantity", "sales_value"]].sum()
    joined = transactions.merge(
        products, on="product_id", how="left", validate="many_to_one", indicator=True
    )
    if len(joined) != len(transactions) or not np.allclose(
        before, joined[["quantity", "sales_value"]].sum(), rtol=1e-12, atol=1e-6
    ):
        raise ValueError("Product join changed transaction counts or totals")
    return joined
