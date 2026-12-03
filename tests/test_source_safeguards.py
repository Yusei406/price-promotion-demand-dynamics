"""Small artificial fixtures verify transformations; never empirical observations."""

import json
import pandas as pd
import pytest
from src.store_panel import build_store_panel
from src.data_acquisition import acquire


def test_calendar_reference_excludes_current_future_and_handles_bundle(tmp_path):
    for folder in ["data/processed", "data/raw/dominicks", "results/tables"]:
        (tmp_path / folder).mkdir(parents=True)
    frame = pd.DataFrame(
        {
            "STORE": [1] * 16,
            "UPC": ["101"] * 16,
            "WEEK": range(1, 17),
            "MOVE": [3] * 14 + [0, 3],
            "QTY": [2] * 16,
            "PRICE": [20] * 13 + [16, 0, 200],
            "SALE": [""] * 16,
            "OK": [1] * 16,
        }
    )
    frame.to_parquet(tmp_path / "data/processed/dominicks_lnd.parquet")
    pd.DataFrame({"UPC": ["101"]}).to_csv(
        tmp_path / "data/raw/dominicks/upclnd.csv", index=False
    )
    p = build_store_panel(tmp_path).set_index("WEEK")
    assert p.loc[14, "reference_price"] == 10
    assert p.loc[14, "discount"] == pytest.approx(0.2)
    assert p.loc[14, "revenue"] == 24
    assert p.loc[1:10, "reference_price"].isna().all()
    assert p.loc[15, "units"] == 0
    assert pd.isna(p.loc[15, "unit_price"])
    assert pd.isna(p.loc[15, "discount"])
    assert p.loc[16, "reference_price"] == 10


def test_corrupt_source_fails_before_conversion(tmp_path):
    (tmp_path / "data/raw").mkdir(parents=True)
    (tmp_path / "data/raw/example.rds").write_bytes(b"corrupt fixture")
    (tmp_path / "data/source_manifest.json").write_text(
        json.dumps(
            {
                "files": [
                    {
                        "filename": "example.rds",
                        "sha256": "0" * 64,
                        "url": "https://example.invalid",
                    }
                ]
            }
        )
    )
    with pytest.raises(ValueError, match="Checksum mismatch"):
        acquire(tmp_path)
