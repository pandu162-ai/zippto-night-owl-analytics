"""Synthetic unit fixtures for cleaning and model routing. No business results use them."""

import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import ttest_ind

from chatbot import app
from chatbot.evaluate import evaluate
from src.analysis import compare
from src.preprocessing import clean
from src.forecast import predict


@pytest.fixture
def tiny():
    row = dict(
        order_id="A",
        customer_id="C",
        store_id="S",
        rider_id="R",
        source_system="app",
        city="variant",
        created_at="2026-09-28 00:00:00",
        status="DELIVERED",
        gmv=100.0,
        delivery_fee=25.0,
        discount=0.0,
        promo_code=None,
        is_test=False,
        promised_minutes=15,
        delivered_minutes=12,
    )
    return dict(
        orders=pd.DataFrame(
            [
                row,
                {**row, "source_system": "legacy_pos", "created_at": "2026-09-27T18:30:00Z"},
                {**row, "order_id": "A-R", "status": "REFUNDED", "gmv": -20.0, "delivery_fee": 0.0},
                {**row, "order_id": "B", "status": "CANCELLED"},
                {**row, "order_id": "T", "is_test": True, "customer_id": "missing"},
            ]
        ),
        customers=pd.DataFrame({"customer_id": ["C"]}),
        experiment_assignment=pd.DataFrame({"customer_id": ["C"]}),
        riders=pd.DataFrame({"rider_id": ["R"]}),
        stores=pd.DataFrame({"store_id": ["S"], "city": ["Bengaluru"]}),
    )


def test_cleaning_fixture(tiny):
    result = clean(tiny, write_reports=False)
    assert result.order_id.tolist() == ["A", "A-R", "B"]
    assert result.city.eq("Bengaluru").all()
    assert result.promo_code.isna().all()
    assert not result.is_test.any()


@pytest.mark.parametrize(
    "bad", ["over_refund", "missing_price", "conflicting_id", "duplicate_store", "orphan"]
)
def test_invalid_inputs(tiny, bad):
    rows = tiny["orders"]
    if bad == "over_refund":
        rows.loc[2, "gmv"] = -120
    elif bad == "missing_price":
        rows.loc[:1, "gmv"] = np.nan
    elif bad == "conflicting_id":
        rows.loc[1, "gmv"] = 101
    elif bad == "duplicate_store":
        tiny["stores"] = pd.concat([tiny["stores"]] * 2)
    else:
        rows.loc[:1, "customer_id"] = "other"
    with pytest.raises(AssertionError):
        clean(tiny, write_reports=False)


def test_welch_against_scipy():
    x, y = [0, 0, 1, 2, 5], [0, 0, 0, 1, 2, 3]
    frame = pd.DataFrame(
        {"experiment_group": ["free_delivery"] * len(x) + ["control"] * len(y), "orders": x + y}
    )
    actual = compare(frame, "orders")
    ref = ttest_ind(x, y, equal_var=False)
    assert actual["p"] == pytest.approx(ref.pvalue)
    np.testing.assert_allclose([actual["low"], actual["high"]], ref.confidence_interval())


def test_expanding_holdouts():
    history = pd.read_csv("reports/history.csv", index_col=0)
    for row in pd.read_csv("reports/forecast_model_comparison.csv").itertuples():
        x = history[row.city].to_numpy()
        errors = np.concatenate(
            [x[end : end + 7] - predict(x[:end], row.model, 7) for end in (28, 35, 42, 49)]
        )
        assert np.abs(errors).mean() == pytest.approx(row.mae)
        assert np.sqrt(np.mean(errors**2)) == pytest.approx(row.rmse)
        assert 100 * np.abs(errors).sum() / x[28:].sum() == pytest.approx(row.wape_pct)


@pytest.mark.parametrize("valid", [True, False])
def test_mock_model_routes(monkeypatch, valid):
    monkeypatch.setenv("OLLAMA_MODEL", "fixture")
    sql = app.catalog["week"][1] if valid else "DROP TABLE demand"
    monkeypatch.setattr(
        app, "urlopen", lambda *a, **kw: io.BytesIO(json.dumps({"response": sql}).encode())
    )
    assert app.choose("next week") == ("week", "Ollama" if valid else "Deterministic fallback")


def test_evaluation_is_current():
    assert evaluate() == Path("reports/chatbot_evaluation.md").read_text(encoding="utf8")


def test_supplementary_exports():
    from src.experiment_checks import checks, daytime

    for frame, filename in [(checks(), "proportion_checks"), (daytime(), "daytime_comparison")]:
        pd.testing.assert_frame_equal(frame, pd.read_csv(f"reports/{filename}.csv"))
    assert checks().p_two_sided.to_list() == pytest.approx([0.3772794577, 0.0003888785], abs=1e-8)
