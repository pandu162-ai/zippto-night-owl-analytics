import shutil
from pathlib import Path

import pandas as pd


def export():
    out = Path("looker_studio/datasets")
    out.mkdir(exist_ok=True, parents=True)
    for name in "dashboard city_profitability store_profitability hourly_profitability weekly heatmap experiment_results weekly_experiment_results customer_habit_analysis cohorts history demand_forecast forecast_weekly forecast_model_comparison data_quality_audit".split():
        path = Path("reports", name + ".csv")
        data = pd.read_csv(path)
        assert not {"customer_id", "order_id", "rider_id"}.intersection(data.columns)
        assert (len(data) + 1) * len(data.columns) < 10000000
        shutil.copyfile(path, out / path.name)


if __name__ == "__main__":
    export()
