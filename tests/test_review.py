"""Run reviewer-facing examples with only the files published on GitHub."""

import json
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
import pytest

from src.download_data import unpack
from src.forecast import predict

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("number", range(1, 8))
def test_review_notebook(number, monkeypatch):
    folder = ROOT / "notebooks"
    monkeypatch.chdir(folder)
    (path,) = folder.glob(f"{number:02}_*.ipynb")
    notebook = json.loads(path.read_text(encoding="utf8"))
    scope = {}
    code = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    assert code
    for cell in code:
        assert cell["outputs"] and cell["execution_count"]
        exec(compile("".join(cell["source"]), str(path), "exec"), scope)


def test_archive_rejects_unexpected_files(tmp_path):
    archive = tmp_path / "bad.zip"
    with ZipFile(archive, "w") as z:
        z.writestr("../orders.csv", "invalid")
    with pytest.raises(ValueError):
        unpack(archive, tmp_path / "raw")
    assert not (tmp_path / "orders.csv").exists()


@pytest.mark.parametrize(
    "size,model,h",
    [(0, "weekday_mean", 7), (8, "weekday_mean", 7), (7, "invalid", 7), (7, "weekday_mean", 0)],
)
def test_forecast_inputs(size, model, h):
    with pytest.raises(ValueError):
        predict(list(range(size)), model, h)


def test_store_rollup():
    stores = pd.read_csv(ROOT / "reports/store_profitability.csv")
    cities = pd.read_csv(ROOT / "reports/city_profitability.csv").set_index("city").sort_index()
    cols = ["orders", "on_time", "variable_cm", "fixed_cost", "cm", "gmv", "refunds", "revenue"]
    pd.testing.assert_frame_equal(
        stores.groupby("city")[cols].sum(), cities[cols], rtol=0, atol=0.01
    )
    assert stores.store_id.nunique() == 16
    assert stores.on_time.sum() == 23566


def test_published_figures():
    from PIL import Image

    for number in range(1, 8):
        with Image.open(ROOT / "looker_studio" / "panels" / f"Graph{number:02}.png") as chart:
            assert chart.size == (2100, 1125)
            # Detect accidental publication of a blank Looker Studio table area.
            table = chart.crop((80, 630, 2020, 1000)).convert("L")
            assert sum(table.histogram()[:150]) > 5000
