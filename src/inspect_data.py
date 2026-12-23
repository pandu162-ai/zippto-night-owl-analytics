import json
from pathlib import Path

import pandas as pd

raw = Path("data/raw")
reports = Path("reports")
reports.mkdir(exist_ok=True)


def inspect(write_reports=True):
    rows, lines, tables = (
        [],
        [
            "# Source dictionary",
            "",
            "Orders link to customers, assignments, stores and riders by matching IDs. IST hour joins the rider schedule. Refund IDs append -R. Monetary fields use INR. Blank promotions indicate no code recorded.",
        ],
        {},
    )
    for f in sorted(raw.glob("*.*")):
        df = pd.read_csv(f) if f.suffix == ".csv" else pd.DataFrame([json.loads(f.read_text())])
        tables[f.stem] = df
        key = df.columns[0] if f.suffix == ".csv" else None
        rows.append(
            [
                f.name,
                len(df),
                len(df.columns),
                key,
                df.duplicated().sum(),
                df[key].duplicated().sum() if key else 0,
                df.isna().sum().sum(),
            ]
        )
        lines.extend(
            [
                "",
                "## " + f.name,
                "",
                "Field | Type | Missing | Unique | Range or values",
                "---|---|---:|---:|---",
            ]
        )
        for col, s in df.items():
            detail = ""
            if s.nunique() <= 24:
                detail = ", ".join(map(str, s.dropna().unique()))
            elif s.dtype.kind in "if" or col.endswith("_date"):
                detail = f"{s.min()} to {s.max()}"
            elif col == "created_at":
                detail = "Mixed app local and legacy UTC. See audit for IST dates."
            lines.append(
                f"{col} | {s.dtype} | {s.isna().sum()} | {s.nunique()} | {detail}".rstrip()
            )
    if not write_reports:
        return tables
    pd.DataFrame(
        rows,
        columns="file rows columns candidate_key exact_duplicates excess_keys missing_cells".split(),
    ).to_csv(reports / "data_inventory.csv", index=False)
    (reports / "data_dictionary.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    return tables


if __name__ == "__main__":
    inspect()
