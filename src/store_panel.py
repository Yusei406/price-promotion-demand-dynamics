"""Audit Dominick's inputs and construct prices using past observations only."""

from pathlib import Path
import json
import duckdb
import numpy as np
import pandas as pd


def build_store_panel(root, category="lnd", lookback=13, quantile=0.9):
    con = duckdb.connect(config={"threads": 1})
    path = root / f"data/processed/dominicks_{category}.parquet"
    con.execute(f"CREATE VIEW raw AS SELECT * FROM read_parquet('{path}')")
    audit = (
        con.sql(
            """SELECT count(*) rows,count(DISTINCT STORE) stores,count(DISTINCT UPC) products,
      min(WEEK) first_week,max(WEEK) last_week,sum(MOVE) raw_units,
      count(*) FILTER(WHERE OK!=1) invalid_quality,
      count(*) FILTER(WHERE PRICE<=0) missing_or_nonpositive_price,
      count(*) FILTER(WHERE MOVE=0) zero_units,
      count(*) FILTER(WHERE PRICE>0 AND MOVE=0) zero_units_with_positive_price,
      count(*) FILTER(WHERE MOVE>0 AND PRICE<=0) positive_units_missing_price,
      count(*) FILTER(WHERE QTY<=0 OR MOVE<0) invalid_quantity
      FROM raw"""
        )
        .df()
        .iloc[0]
        .to_dict()
    )
    assert (
        con.sql(
            "SELECT count(*) FROM (SELECT STORE,UPC,WEEK,count(*) n FROM raw GROUP BY 1,2,3 HAVING n>1)"
        ).fetchall()[0][0]
        == 0
    )
    con.execute(
        """CREATE TABLE clean AS SELECT *, CASE WHEN OK=1 AND PRICE>0 AND QTY>0 AND MOVE>=0 THEN PRICE/QTY END unit_price,
        CASE WHEN OK=1 AND QTY>0 AND MOVE>=0 THEN MOVE END units FROM raw"""
    )
    min_obs = int(np.ceil(lookback * 0.75))
    panel = con.sql(f"""WITH history AS (
      SELECT *, quantile_cont(unit_price,{quantile}) OVER w reference_price,
      count(unit_price) OVER w reference_n FROM clean
      WINDOW w AS (PARTITION BY STORE,UPC ORDER BY WEEK RANGE BETWEEN {lookback} PRECEDING AND 1 PRECEDING))
      SELECT STORE,UPC,WEEK,MOVE,QTY,PRICE,SALE,OK,unit_price,units,
      CASE WHEN reference_n>={min_obs} THEN reference_price END reference_price,
      reference_n FROM history""").df()
    panel["discount"] = 1 - panel.unit_price / panel.reference_price
    panel["revenue"] = panel.units * panel.unit_price
    audit["usable_current_prices"] = int(panel.unit_price.notna().sum())
    audit["usable_discount_rows"] = int(panel.discount.notna().sum())
    audit["lookback_weeks"] = lookback
    audit["minimum_reference_observations"] = min_obs
    audit["reference_quantile"] = quantile
    audit["sale_codes"] = (
        con.sql(
            "SELECT coalesce(SALE,'blank') code,count(*) n FROM raw GROUP BY 1 ORDER BY 2 DESC"
        )
        .df()
        .to_dict("records")
    )
    upc = pd.read_csv(
        root / f"data/raw/dominicks/upc{category}.csv",
        dtype={"UPC": str},
        encoding="cp1252",
    )
    audit["upc_metadata_rows"] = len(upc)
    audit["duplicate_metadata_upcs"] = int(upc.duplicated("UPC").sum())
    audit["unmatched_metadata_rows"] = int((~panel.UPC.isin(upc.UPC)).sum())
    out = root / "results/tables"
    audit_name = (
        f"dominicks_{category}_audit.json"
        if (lookback, quantile) == (13, 0.9)
        else f"dominicks_{category}_reference_{lookback}_{quantile}_audit.json"
    )
    (out / audit_name).write_text(json.dumps(audit, indent=2, default=int) + "\n")
    panel.to_parquet(
        root / f"data/processed/store_panel_{category}_{lookback}_{quantile}.parquet",
        index=False,
    )
    print(category, audit, flush=True)
    return panel


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    for category in ["lnd", "tti"]:
        build_store_panel(root, category)
