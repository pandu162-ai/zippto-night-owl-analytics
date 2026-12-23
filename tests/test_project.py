from pathlib import Path

import pandas as pd
import pytest

from chatbot.app import catalog, validate
from src.forecast import predict
from src.preprocessing import localize


def test_window():
    o = pd.DataFrame(
        dict(
            created_at=[
                "2026-09-27T18:30:00Z",
                "2026-09-28 03:59:59",
                "2026-09-28 04:00:00",
                "2026-09-27 23:59:59",
            ],
            source_system=["legacy_pos", "app", "app", "app"],
        )
    )
    assert (localize(o).dt.hour < 4).tolist() == [True, True, False, False]


@pytest.mark.parametrize(
    "s",
    [
        "DROP TABLE cities",
        "SELECT * FROM customers",
        "INSTALL httpfs",
        "SELECT * FROM read_csv('x')",
        "SELECT 1; SELECT 2",
        "LOAD json",
        "ATTACH database",
    ],
)
def test_guard(s):
    with pytest.raises(ValueError):
        validate(s)


def test_queries():
    for v in catalog.values():
        validate(v[1])


def test_holdout():
    assert predict(list(range(28)), "seasonal_naive", 7).tolist() == list(range(21, 28))


@pytest.mark.skipif(not Path("reports/dashboard.csv").exists(), reason="requires local archive")
def test_exports():
    d = pd.read_csv("looker_studio/datasets/dashboard.csv")
    n = d[d.band == "Night"]
    a = pd.read_csv("reports/city_profitability.csv")
    assert n.orders.sum() == a.orders.sum()
    assert n.cm.sum() == pytest.approx(a.cm.sum())
    assert (d.on_time <= d.orders).all()
    assert d.orders.sum() == pd.read_csv("reports/data_quality_audit.csv").final.iloc[0]
    assert pd.read_csv("reports/demand_forecast.csv").groupby("city").size().eq(28).all()


def test_offline_answers(monkeypatch):
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)
    from chatbot.app import answer

    for q in ["highest", "lowest", "hour", "free", "forecast", "habit", "overall"]:
        assert answer(q)[3]
