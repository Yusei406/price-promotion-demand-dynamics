"""Synthetic fixtures verify code, never contribute research observations."""

import numpy as np
import pandas as pd
import pytest
from src.event_study import match_events
from extensions.v2.engine import match
from extensions.v2.scope import classify


def fixture():
    rows = []
    for store in range(5):
        for week in range(1, 61):
            sale = store == 0 and 30 <= week <= 31
            units = (
                20
                + week / 10
                + (10 if sale else 0)
                - (1 if store == 0 and 32 <= week <= 39 else 0)
            )
            rows.append(
                dict(
                    STORE=store,
                    UPC="TEST",
                    WEEK=week,
                    units=units,
                    discount=0.2 if sale else 0.0,
                    revenue=units * (8 if sale else 10),
                )
            )
    return pd.DataFrame(rows)


def test_strict_engine_matches_original():
    data = fixture()
    old, _ = match_events(data)
    new, _ = match(data)
    pd.testing.assert_frame_equal(
        old.sort_index(axis=1), new[old.columns].sort_index(axis=1), check_dtype=False
    )


def test_unknown_price_zero_preserved_but_not_relabelled():
    data = fixture()
    sel = (data.STORE == 0) & (data.WEEK == 35)
    data.loc[sel, ["units", "discount", "revenue"]] = [0, np.nan, np.nan]
    assert match(data)[0].empty
    e, _ = match(data, zero_preserving=True)
    assert len(e) == 1 and e.iloc[0].post_price_unknown == pytest.approx(1 / 8)
    assert e.iloc[0].post_zero_sales == pytest.approx(1 / 8)
    assert np.isfinite(e.filter(regex="^revenue_").to_numpy()).all()
    data.loc[sel, "units"] = np.nan
    assert match(data, zero_preserving=True)[0].empty


def test_followup_does_not_require_future_nonsale():
    data = fixture()
    data.loc[(data.STORE == 0) & (data.WEEK == 35), "discount"] = 0.2
    assert match(data)[0].empty
    e, _ = match(data, zero_preserving=True)
    assert e.loc[e.start == 30, "post_repeat_sale"].iloc[0] == pytest.approx(1 / 8)


def test_metadata_excludes_observed_contaminants():
    x = pd.DataFrame(
        {
            "UPC": ["1", "2", "3"],
            "DESCRIP": ["DOWNY ULTRA BLUE", "NIAGARA SPRAY STRCH", "DOWNY DISPENSER"],
            "COM_CODE": [657] * 3,
        }
    )
    assert classify("fsf", x).included.tolist() == [True, False, False]
    x = pd.DataFrame(
        {
            "UPC": ["1", "2", "3"],
            "DESCRIP": ["DOVE BODY WASH", "LIQUID DIAL REFILL", "FELS NAPTHA BAR SOAP"],
            "COM_CODE": [659, 659, 658],
        }
    )
    assert classify("soa", x).included.tolist() == [True, False, False]


def test_extension_rejects_corrupt_pinned_input(tmp_path, monkeypatch):
    import json
    from extensions.v2 import acquire

    monkeypatch.setattr(acquire, "ROOT", tmp_path)
    (tmp_path / "extensions/v2").mkdir(parents=True)
    (tmp_path / "data/raw/dominicks").mkdir(parents=True)
    raw = tmp_path / "data/raw/dominicks/fixture.csv"
    raw.write_text("corrupt fixture, not empirical data")
    (tmp_path / "extensions/v2/source_manifest.json").write_text(
        json.dumps(
            {
                "files": [
                    {
                        "filename": "fixture.csv",
                        "sha256": "0" * 64,
                        "url": "https://example.invalid/fixture.csv",
                    }
                ]
            }
        )
    )
    with pytest.raises(ValueError, match="Checksum mismatch"):
        acquire.acquire()
    assert raw.read_text() == "corrupt fixture, not empirical data"
