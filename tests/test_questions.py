"""Check the public M3 evidence and, when available, the source calculations."""

from pathlib import Path
from zipfile import ZipFile

import duckdb
import pandas as pd
import pytest

from src.business_questions import build_answers, queries
from src.download_data import EXPECTED, unpack
from src.inspect_data import inspect
from src.preprocessing import clean

database = Path("data/processed/zippto.duckdb")


def test_official_answers():
    data = pd.read_csv("reports/answer_table.csv")
    assert data.number.tolist() == list(range(1, 13))
    assert not data.isna().any().any()
    page = Path("reports/answer_table.md").read_text(encoding="utf8")
    for (_, q, sql), row in zip(queries(), data.itertuples(), strict=True):
        assert row.official_question == q and row.sql == sql
        assert q in page and sql in page and row.answer in page
    weekly = pd.read_csv("reports/weekly.csv")
    post = weekly.query("week_no > 0").groupby("band").sum(numeric_only=True)
    assert f"{weekly.orders.sum():,}" == data.answer.iloc[0]
    assert f"{100 * post.loc['Night', 'orders'] / post.orders.sum():.2f}%" in data.answer.iloc[2]
    for name, r in post.iterrows():
        assert f"{name} INR {r.gmv / r.orders:.2f}" in data.answer.iloc[3]
        assert f"{name} {100 * r.on_time / r.orders:.2f}%" in data.answer.iloc[4]
        assert f"{name} INR {r.cm / r.orders:.2f}" in data.answer.iloc[5]
        assert f"{name} {100 * r.refunds / r.gmv:.2f}%" in data.answer.iloc[8]


def test_v11_documents_stay_outside_raw(tmp_path):
    archive = tmp_path / "v1.1.zip"
    with ZipFile(archive, "w") as z:
        for name in EXPECTED | {"questions.md", "README.md"}:
            z.writestr(name, "fixture")
    unpack(archive, tmp_path / "raw")
    assert {p.name for p in (tmp_path / "raw").iterdir()} == EXPECTED


@pytest.mark.skipif(not database.exists(), reason="Requires authorized source data")
def test_all_questions_against_source():
    t = inspect(write_reports=False)
    with duckdb.connect(str(database), read_only=True) as db:
        actual = build_answers(db, t, clean(t, write_reports=False), write=False)
    pd.testing.assert_frame_equal(actual, pd.read_csv("reports/answer_table.csv"))
