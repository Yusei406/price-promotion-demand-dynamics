"""Streaming conversion, scope audit and backward-only price panels."""

from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import duckdb
from extensions.v2.scope import classify, SOURCE

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "data/processed/extension_v2"
OUT = ROOT / "results/extension_v2/tables"
COLS = ["STORE", "UPC", "WEEK", "MOVE", "QTY", "PRICE", "SALE", "OK"]
SCHEMA = pa.schema(
    [
        ("STORE", pa.int64()),
        ("UPC", pa.string()),
        ("WEEK", pa.int64()),
        ("MOVE", pa.float64()),
        ("QTY", pa.float64()),
        ("PRICE", pa.float64()),
        ("SALE", pa.string()),
        ("OK", pa.float64()),
    ]
)


def convert(source):
    metadata = pd.read_csv(
        ROOT / f"data/raw/dominicks/upc{source}.csv",
        encoding="cp1252",
        dtype={"UPC": str},
    )
    assert not metadata.UPC.duplicated().any()
    scope = classify(source, metadata)
    scope.to_csv(WORK / f"scope_{source}.csv", index=False)  # Identifiers stay private.
    maps = scope[scope.included].set_index("UPC").category.to_dict()
    cats = sorted(set(maps.values()))
    totals = dict(
        source=source,
        rows=0,
        unmatched_metadata=0,
        invalid_quality=0,
        zero_units=0,
        positive_units_missing_price=0,
        raw_units=0.0,
        selected_rows=0,
        selected_units=0.0,
    )
    details = {
        c: dict(
            category=c,
            source=source,
            metadata_total=len(metadata),
            metadata_selected=sum(scope.included & scope.category.eq(c)),
            rows=0,
            units=0.0,
        )
        for c in cats
    }
    writers = {
        c: pq.ParquetWriter(WORK / f"raw_{c}.parquet", SCHEMA, compression="zstd")
        for c in cats
    }
    old = ROOT / f"data/processed/dominicks_{source}.parquet"
    if old.exists():
        chunks = (
            b.to_pandas()
            for b in pq.ParquetFile(old).iter_batches(batch_size=400000, columns=COLS)
        )
    else:
        chunks = pd.read_csv(
            ROOT / f"data/raw/dominicks/w{source}.zip",
            usecols=COLS,
            dtype={"UPC": str, "SALE": str},
            chunksize=400000,
        )
    known = set(metadata.UPC)
    try:
        for x in chunks:
            x["UPC"] = x.UPC.astype(str)
            totals["rows"] += len(x)
            totals["unmatched_metadata"] += int((~x.UPC.isin(known)).sum())
            totals["invalid_quality"] += int(x.OK.ne(1).sum())
            totals["zero_units"] += int(x.MOVE.eq(0).sum())
            totals["positive_units_missing_price"] += int(
                (x.MOVE.gt(0) & x.PRICE.le(0)).sum()
            )
            totals["raw_units"] += float(x.MOVE.sum())
            labels = x.UPC.map(maps)
            for c in cats:
                z = x.loc[labels.eq(c), COLS]
                if z.empty:
                    continue
                totals["selected_rows"] += len(z)
                totals["selected_units"] += float(z.MOVE.sum())
                details[c]["rows"] += len(z)
                details[c]["units"] += float(z.MOVE.sum())
                writers[c].write_table(
                    pa.Table.from_pandas(z, schema=SCHEMA, preserve_index=False)
                )
    finally:
        for w in writers.values():
            w.close()
    (OUT / f"source_audit_{source}.json").write_text(
        json.dumps(totals, indent=2) + "\n"
    )
    for c in cats:
        con = duckdb.connect(config={"threads": 1})
        p = str(WORK / f"raw_{c}.parquet")
        extra = (
            con.sql(
                f"""SELECT count(distinct UPC) products,count(distinct STORE) stores,min(WEEK) first_week,max(WEEK) last_week,
        sum(CASE WHEN MOVE=0 AND PRICE<=0 THEN 1 ELSE 0 END) zero_units_missing_price,
        sum(CASE WHEN MOVE=0 AND PRICE>0 THEN 1 ELSE 0 END) zero_units_positive_price,
        sum(CASE WHEN QTY<=0 OR MOVE<0 THEN 1 ELSE 0 END) invalid_quantity,
        sum(CASE WHEN OK=1 THEN 1 ELSE 0 END) valid_quality FROM read_parquet('{p}')"""
            )
            .df()
            .iloc[0]
            .to_dict()
        )
        dup = con.sql(
            f"SELECT count(*) FROM (SELECT STORE,UPC,WEEK,count(*) n FROM read_parquet('{p}') GROUP BY 1,2,3 HAVING n>1)"
        ).fetchall()[0][0]
        assert dup == 0
        details[c].update(extra)
        (OUT / f"data_audit_{c}.json").write_text(
            json.dumps(details[c], indent=2, default=int) + "\n"
        )
        con.close()
    print(
        "PREPARED",
        source,
        totals["rows"],
        {c: d["rows"] for c, d in details.items()},
        flush=True,
    )


def panel(category, lookback=13, quantile=0.9):
    target = WORK / f"panel_{category}_{lookback}_{quantile}.parquet"
    if target.exists():
        return target
    p = WORK / f"raw_{category}.parquet"
    con = duckdb.connect(config={"threads": 1, "memory_limit": "2GB"})
    minimum = int(np.ceil(0.75 * lookback))
    con.execute(f"""COPY (
    WITH clean AS (SELECT *,CASE WHEN OK=1 AND PRICE>0 AND QTY>0 AND MOVE>=0 THEN PRICE/QTY END unit_price,
    CASE WHEN OK=1 AND QTY>0 AND MOVE>=0 THEN MOVE END units FROM read_parquet('{p}')),
    history AS (SELECT *,quantile_cont(unit_price,{quantile}) OVER w ref,
    count(unit_price) OVER w reference_n FROM clean
    WINDOW w AS (PARTITION BY STORE,UPC ORDER BY WEEK RANGE BETWEEN {lookback} PRECEDING AND 1 PRECEDING))
    SELECT *, CASE WHEN reference_n>={minimum} THEN ref END reference_price,
    CASE WHEN reference_n>={minimum} THEN 1-unit_price/ref END discount,
    units*unit_price revenue FROM history
    ORDER BY UPC,STORE,WEEK) TO '{target}' (FORMAT PARQUET,COMPRESSION ZSTD)""")
    con.close()
    return target


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for source in dict.fromkeys(SOURCE.values()):
        convert(source)
    audit = [json.loads(p.read_text()) for p in sorted(OUT.glob("data_audit_*.json"))]
    pd.DataFrame(audit).to_csv(OUT / "scope_audit.csv", index=False)
    freeze = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in [
            Path(__file__).with_name("scope.py"),
            Path(__file__).with_name("specification.json"),
        ]
    }
    (OUT / "design_freeze.json").write_text(
        json.dumps(
            dict(
                date_jst="2026-12-04",
                phase="configuration_snapshot_for_execution",
                sha256=freeze,
            ),
            indent=2,
        )
        + "\n"
    )
