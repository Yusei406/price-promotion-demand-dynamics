import numpy as np
import pandas as pd
import pytest
from src.event_study import match_events, cluster_mean, linear_summary
from src.household_analysis import restricted_wait


def test_event_contrast_removes_shared_time_trend():
    records = []
    for store in range(5):
        for week in range(1, 61):
            sale = store == 0 and 30 <= week <= 31
            units = (
                20.0
                + week / 10
                + (10 if sale else 0)
                - (1 if store == 0 and 32 <= week <= 39 else 0)
            )
            price = 8.0 if sale else 10.0
            records.append(
                dict(
                    STORE=store,
                    UPC="TEST_ONLY",
                    WEEK=week,
                    units=units,
                    discount=0.2 if sale else 0.0,
                    revenue=units * price,
                )
            )
    e, counts = match_events(pd.DataFrame(records))
    assert len(e) == 1 and e.iloc[0].duration == 2 and e.iloc[0].n_controls == 4
    assert e.iloc[0].units_S == pytest.approx(20.0)
    assert sum(e.iloc[0][f"units_{k}"] for k in range(1, 9)) == pytest.approx(-8.0)
    assert e.iloc[0].units_S + sum(
        e.iloc[0][f"units_{k}"] for k in range(1, 9)
    ) == pytest.approx(12.0)
    assert e.iloc[0]["units_-1"] == pytest.approx(0.0)
    d = pd.DataFrame(records)
    d.loc[(d.STORE == 0) & (d.WEEK == 35), "discount"] = np.nan
    assert len(match_events(d)[0]) == 0


def test_cumulative_uncertainty_includes_covariance():
    y = np.array([[1.0, 2.0], [1.0, 2.0], [3.0, 6.0], [3.0, 6.0]])
    mu, cov, g = cluster_mean(y, ["a", "a", "b", "b"])
    z = linear_summary(mu, cov, [1, 1], g)
    assert z["estimate"] == 6
    assert z["se"] == pytest.approx(3)
    assert z["se"] != pytest.approx(np.sqrt(np.trace(cov)))
    with pytest.raises(ValueError):
        cluster_mean(y, ["a"] * 4)


def test_nonreturners_are_kept_and_wait_is_restricted():
    current = pd.Series(pd.to_datetime(["2017-01-01"] * 3))
    next_date = pd.Series(pd.to_datetime(["2017-01-11", "2017-04-01", None]))
    assert restricted_wait(next_date, current).tolist() == [10.0, 56.0, 56.0]
