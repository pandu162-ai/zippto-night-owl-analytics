import os
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

url = os.getenv("ZIPPTO_ARCHIVE_URL")
archive = Path("zippto_night_owl_v1.zip")

EXPECTED = {
    "cost_sheet.json",
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
}


def unpack(source, folder):
    with ZipFile(source) as z:
        names = z.namelist()
        if set(names) not in (EXPECTED, EXPECTED | {"questions.md", "README.md"}) or len(
            names
        ) != len(set(names)):
            raise ValueError("Expected exactly the seven original data files")
        if z.testzip() is not None:
            raise ValueError("Invalid archive checksum")
        for name in sorted(EXPECTED):
            dest = folder / name
            if dest.exists() and dest.read_bytes() != z.read(name):
                raise FileExistsError(f"Existing input differs at {dest}")
        folder.mkdir(parents=True, exist_ok=True)
        for name in sorted(EXPECTED):
            if not (folder / name).exists():
                z.extract(name, folder)


if __name__ == "__main__":
    folder = Path("data/raw")
    archive = next(Path(".").glob("*zippto_night_owl_v1.1.zip"), archive)
    if archive.exists():
        unpack(archive, folder)
    else:
        if not url:
            raise SystemExit(
                "Place the authorized archive in the project root or set ZIPPTO_ARCHIVE_URL."
            )
        tmp = archive.with_suffix(".part")
        urlretrieve(url, tmp)
        unpack(tmp, folder)
        tmp.rename(archive)
