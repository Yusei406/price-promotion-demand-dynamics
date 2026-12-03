"""Reproducible input audit; no demand-effect estimation occurs here."""

from pathlib import Path
import json
import duckdb
import pandas as pd
import yaml


def audit(root: Path):
    config = yaml.safe_load((root / "configs/analysis.yaml").read_text())
    con = duckdb.connect(config={"threads": 1})
    for name in ["transactions", "products", "promotions"]:
        con.execute(
            f"CREATE VIEW {name} AS SELECT * FROM read_parquet('{root / 'data/processed' / (name+'.parquet')}')"
        )
    out = root / "results/tables"
    out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name in ["transactions", "products", "promotions"]:
        summary[name] = con.sql(f"SELECT count(*) n FROM {name}").fetchall()[0][0]
        cols = con.sql(f"DESCRIBE {name}").df().column_name
        summary[name + "_nulls"] = {
            c: con.sql(f"SELECT count(*) FROM {name} WHERE {c} IS NULL").fetchall()[0][
                0
            ]
            for c in cols
        }
    summary["transaction_counts"] = (
        con.sql(
            """SELECT count(DISTINCT household_id) households,count(DISTINCT store_id) stores,
     count(DISTINCT product_id) products, count(DISTINCT basket_id) baskets, min(transaction_timestamp) start,max(transaction_timestamp) finish,
     min(week) first_week,max(week) last_week,sum(quantity) quantity,sum(sales_value) revenue,
     count(*) FILTER (WHERE quantity<=0) nonpositive_quantity,count(*) FILTER (WHERE sales_value<=0) nonpositive_sales,
     count(*) FILTER (WHERE retail_disc<0 OR coupon_disc<0 OR coupon_match_disc<0) negative_discounts,
     count(*) FILTER (WHERE sales_value-coupon_disc<0) negative_customer_payment FROM transactions"""
        )
        .df()
        .iloc[0]
        .to_dict()
    )
    for name, keys in [
        ("transactions", "household_id,store_id,basket_id,product_id"),
        ("products", "product_id"),
        ("promotions", "store_id,product_id,week"),
    ]:
        summary[name + "_extra_key_rows"] = (
            con.sql(
                f"SELECT sum(n-1) FROM (SELECT count(*) n FROM {name} GROUP BY {keys} HAVING n>1)"
            ).fetchall()[0][0]
            or 0
        )
    summary["exact_duplicate_transactions"] = con.sql(
        "SELECT count(*)-(SELECT count(*) FROM (SELECT DISTINCT * FROM transactions)) FROM transactions"
    ).fetchall()[0][0]
    summary["unmatched_product_rows"] = con.sql(
        "SELECT count(*) FROM transactions t ANTI JOIN products p USING(product_id)"
    ).fetchall()[0][0]
    summary["category_count"] = con.sql(
        "SELECT count(DISTINCT product_category) FROM products"
    ).fetchall()[0][0]
    cats = con.sql(
        """SELECT product_category,count(*) lines,count(DISTINCT household_id) households,
     count(DISTINCT t.product_id) products,count(DISTINCT store_id) stores,
     sum(quantity) quantity_sum,avg(retail_disc/(sales_value+retail_disc+coupon_match_disc)) mean_discount,
     avg(CASE WHEN package_size IS NULL OR trim(package_size)='' THEN 1 ELSE 0 END) missing_size_share
     FROM transactions t JOIN products p USING(product_id) WHERE quantity>0 AND sales_value>0 GROUP BY 1 ORDER BY lines DESC, product_category"""
    ).df()
    cats.to_csv(out / "category_audit.csv", index=False)
    con.sql(
        """SELECT household_id,count(DISTINCT week) active_weeks,min(week) first_week,max(week) last_week,
     count(DISTINCT basket_id) trips FROM transactions GROUP BY 1"""
    ).df().drop(columns="household_id").describe().to_csv(
        out / "household_coverage_summary.csv"
    )
    target = config["categories"]
    con.register("target", pd.DataFrame({"product_category": target}))
    con.execute(
        """CREATE TABLE price_cells AS SELECT store_id,t.product_id,week,p.product_category,
     count(*) n_lines,count(DISTINCT household_id) n_households,sum(quantity) quantity,sum(sales_value) revenue,
     median(retail_disc/(sales_value+retail_disc+coupon_match_disc)) discount,
     min(retail_disc/(sales_value+retail_disc+coupon_match_disc)) min_discount,
     max(retail_disc/(sales_value+retail_disc+coupon_match_disc)) max_discount,
     median((sales_value+coupon_match_disc)/quantity) loyalty_price,
     median((sales_value+retail_disc+coupon_match_disc)/quantity) regular_price
     FROM transactions t JOIN products p USING(product_id) JOIN target USING(product_category)
     WHERE quantity>0 AND sales_value>0 AND retail_disc>=0 AND coupon_match_disc>=0
     GROUP BY 1,2,3,4"""
    )
    cells = con.sql("SELECT * FROM price_cells").df()
    cells.to_parquet(root / "data/processed/price_cells.parquet", index=False)
    summary["candidate_price_cells"] = len(cells)
    summary["candidate_price_cells_one_household_share"] = float(
        (cells.n_households == 1).mean()
    )
    cov = con.sql(
        """WITH sp AS (SELECT store_id,product_id,product_category,count(*) n_weeks,
     count(*) FILTER (WHERE n_households>=2) weeks_2hh,count(*) FILTER (WHERE n_households>=3) weeks_3hh
     FROM price_cells GROUP BY 1,2,3)
     SELECT product_category,count(*) store_product_pairs,median(n_weeks) median_observed_weeks,max(n_weeks) max_observed_weeks,
     count(*) FILTER(WHERE n_weeks>=40) pairs_40weeks,count(*) FILTER(WHERE weeks_2hh>=40) pairs_40weeks_2hh,
     count(*) FILTER(WHERE weeks_3hh>=40) pairs_40weeks_3hh FROM sp GROUP BY 1 ORDER BY 1"""
    ).df()
    cov.to_csv(out / "price_coverage.csv", index=False)
    summary["promotions_zero_zero_rows"] = con.sql(
        "SELECT count(*) FROM promotions WHERE display_location='0' AND mailer_location='0'"
    ).fetchall()[0][0]
    con.execute(
        "CREATE TABLE promo_keys AS SELECT DISTINCT store_id,product_id,week FROM promotions"
    )
    summary["promotions_price_cell_match_share"] = con.sql(
        "SELECT avg(CASE WHEN p.product_id IS NOT NULL THEN 1 ELSE 0 END) FROM price_cells c LEFT JOIN promo_keys p USING(store_id,product_id,week)"
    ).fetchall()[0][0]
    joined_count = con.sql(
        "SELECT count(*) FROM price_cells c LEFT JOIN promo_keys p USING(store_id,product_id,week)"
    ).fetchall()[0][0]
    assert joined_count == len(cells), "Promotion key join inflated price cells"
    summary["promotion_key_join_rows"] = joined_count
    summary["promotions_exact_duplicate_rows"] = con.sql(
        "SELECT count(*)-(SELECT count(*) FROM (SELECT DISTINCT * FROM promotions)) FROM promotions"
    ).fetchall()[0][0]
    summary["local_date_range"] = [
        pd.Timestamp(summary["transaction_counts"][k])
        .tz_localize("UTC")
        .tz_convert("America/New_York")
        .date()
        .isoformat()
        for k in ["start", "finish"]
    ]
    summary["utc_timestamp_warning"] = (
        "pyreadr decodes POSIXct into naive UTC; convert to America/New_York before deriving dates. These calendar dates were assigned upstream, not historical dates."
    )
    joined = con.sql(
        "SELECT count(*) n,sum(quantity) q,sum(sales_value) sales FROM transactions LEFT JOIN products USING(product_id)"
    ).fetchall()[0]
    original = con.sql(
        "SELECT count(*),sum(quantity),sum(sales_value) FROM transactions"
    ).fetchall()[0]
    assert joined[0] == original[0]
    import numpy as np

    assert np.allclose(joined[1:], original[1:], rtol=1e-12, atol=1e-6)
    summary["product_join_conserves_rows_quantity_revenue"] = True
    summary["quantity_percentiles"] = con.sql(
        "SELECT quantile_cont(quantity,[0.5,0.99,0.999,1]) FROM transactions"
    ).fetchall()[0][0]
    con.sql(
        "SELECT coalesce(department,'UNMATCHED') department,count(*) rows,sum(quantity) sum_raw_quantity FROM transactions LEFT JOIN products USING(product_id) GROUP BY 1 ORDER BY sum_raw_quantity DESC, department"
    ).df().to_csv(out / "quantity_units_by_department.csv", index=False)
    con.sql(
        "SELECT product_category,product_type,count(*) lines FROM transactions JOIN products USING(product_id) JOIN target USING(product_category) GROUP BY 1,2 ORDER BY 1,3 DESC,2"
    ).df().to_csv(out / "category_composition.csv", index=False)
    summary["price_identity_max_abs_error"] = con.sql(
        "SELECT max(abs(((sales_value+retail_disc+coupon_match_disc)/quantity)-(sales_value+coupon_match_disc)/quantity-retail_disc/quantity)) FROM transactions WHERE quantity>0 AND sales_value>0"
    ).fetchall()[0][0]
    (out / "audit_summary.json").write_text(
        json.dumps(summary, indent=2, default=str) + "\n"
    )
    print(json.dumps(summary, indent=2, default=str))
    print(cov.to_string(index=False))
    print(cats[cats.product_category.isin(target)].to_string(index=False))
    return summary


if __name__ == "__main__":
    audit(Path(__file__).resolve().parents[1])
