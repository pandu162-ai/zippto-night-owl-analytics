from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import os

url = os.getenv('ZIPPTO_ARCHIVE_URL')
archive = Path('zippto_night_owl_v1.zip')
if __name__ == '__main__':
    if not archive.exists():
        if not url:
            raise SystemExit('Place the authorized archive in the project root or set ZIPPTO_ARCHIVE_URL.')
        tmp = archive.with_suffix('.part')
        urlretrieve(url, tmp)
        with ZipFile(tmp) as z:
            assert z.testzip() is None
        tmp.rename(archive)
    with ZipFile(archive) as z:
        for name in z.namelist():
            assert Path(name).name == name
            dest = Path('data/raw') / name
            if dest.exists():
                assert dest.read_bytes() == z.read(name)
            else:
                z.extract(name, dest.parent)
