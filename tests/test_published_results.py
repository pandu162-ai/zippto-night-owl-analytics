"""Reconcile the published findings without access to individual orders."""

from pathlib import Path

import pandas as pd
import pytest

REPORTS = Path(__file__).resolve().parents[1] / "reports"


def test_city_and_week_totals_agree():
    cities = pd.read_csv(REPORTS / "city_profitability.csv")
    weeks = pd.read_csv(REPORTS / "weekly.csv")
    nights = weeks[weeks.band == "Night"]
    assert weeks.orders.sum() == 316_981
    assert nights.orders.sum() == cities.orders.sum() == 29_343
    assert cities.cm.sum() == pytest.approx(-714_893.05, abs=0.01)
    assert nights.cm.sum() == pytest.approx(cities.cm.sum(), abs=0.01)
    assert cities.fixed_cost.sum() == pytest.approx(896 * 2300)


def test_experiment_includes_customers_without_night_orders():
    cohorts = pd.read_csv(REPORTS / "cohorts.csv")
    trial = pd.read_csv(REPORTS / "experiment_results.csv").set_index("metric")
    orders = trial.loc["orders"]
    assert orders.n_t + orders.n_c == cohorts.customers.sum() == 42_000
    assert cohorts.loc[cohorts.cohort == 0, "customers"].sum() == 33_032
    assert orders.low < orders.difference < orders.high


def test_forecast_matches_city_rollup():
    forecast = pd.read_csv(REPORTS / "demand_forecast.csv")
    assert forecast.date.min() == "2026-11-23" and forecast.date.max() == "2026-12-20"
    assert forecast.low.le(forecast.high).all()
    daily = forecast.pivot(index="date", columns="city", values="forecast")
    assert daily.shape == (28, 5)
    assert not daily.isna().any().any()
    total = daily.pop("Overall")
    assert (total - daily.sum(axis=1)).abs().max() < 0.01
    assert round(total.sum()) == 14_269
