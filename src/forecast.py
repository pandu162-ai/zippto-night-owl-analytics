import numpy as np
import pandas as pd

from .inspect_data import reports


def predict(x, model, h=28):
    if model not in {"seasonal_naive", "weekday_mean", "smoothed_weekday"}:
        raise ValueError("Unknown forecast model")
    if not len(x) or len(x) % 7 or h <= 0:
        raise ValueError("Supply complete weeks and a positive horizon")
    weeks = np.asarray(x).reshape(-1, 7)
    if model == "seasonal_naive":
        base = weeks[-1]
    elif model == "weekday_mean":
        base = weeks.mean(axis=0)
    else:
        base = weeks[0]
        for w in weeks[1:]:
            base = 0.5 * w + 0.5 * base
    return np.resize(base, h)


def forecast(night):
    daily = night.groupby(["service_date", "city"]).size().unstack(fill_value=0)
    assert len(daily) == 56 and daily.index.to_series().diff().dropna().dt.days.eq(1).all()
    daily.to_csv(reports / "history.csv")
    future = pd.date_range(daily.index.max() + pd.Timedelta(days=1), periods=28)
    scores = []
    forecasts = []
    rng = np.random.default_rng(42)
    sims = []
    for city, s in daily.items():
        models = {}
        for m in ["seasonal_naive", "weekday_mean", "smoothed_weekday"]:
            err = np.concatenate(
                [s.values[i : i + 7] - predict(s.values[:i], m, 7) for i in range(28, 56, 7)]
            )
            mae = np.abs(err).mean()
            models[m] = (mae, err)
            scores.append(
                [
                    city,
                    m,
                    mae,
                    np.mean(err**2) ** 0.5,
                    100 * np.abs(err).sum() / s.values[28:].sum(),
                ]
            )
        best = min(models, key=lambda k: models[k][0])
        point = predict(s.values, best)
        paths = np.maximum(0, point + rng.choice(models[best][1], size=(4000, 28)))
        sims.append(paths)
        forecasts.append(pd.DataFrame(dict(date=future, city=city, forecast=point, model=best)))
    total = pd.DataFrame(
        dict(
            date=future,
            city="Overall",
            forecast=sum(x.forecast for x in forecasts),
            model="bottom_up",
        )
    )
    weeks = []
    for frame, paths in zip(forecasts + [total], sims + [sum(sims)]):
        frame["low"], frame["high"] = np.quantile(paths, [0.025, 0.975], axis=0)
        for j in range(4):
            block = slice(j * 7, j * 7 + 7)
            weeks.append(
                [
                    frame.city.iloc[0],
                    future[j * 7],
                    frame.forecast.iloc[block].sum(),
                    *np.quantile(paths[:, block].sum(axis=1), [0.025, 0.975]),
                ]
            )
    pd.concat(forecasts + [total]).to_csv(reports / "demand_forecast.csv", index=False)
    pd.DataFrame(weeks, columns="city week forecast low high".split()).to_csv(
        reports / "forecast_weekly.csv", index=False
    )
    pd.DataFrame(scores, columns="city model mae rmse wape_pct".split()).to_csv(
        reports / "forecast_model_comparison.csv", index=False
    )
