"""Convert the published Ecdat panel to one row per alternative."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
import pandas as pd
from io import BytesIO

ROOT = Path(__file__).resolve().parent
URL = 'https://vincentarelbundock.github.io/Rdatasets/csv/Ecdat/Yogurt.csv'
BRANDS = ['dannon', 'hiland', 'weight', 'yoplait']


def prepare(raw):
    if sha256(raw).hexdigest() != '522552372b313d537a7c8b9d7acf28a3d9a6ba8950c69a0dd78d86f0e164cf0d':
        raise ValueError('Source changed. Review its version before continuing.')
    wide = pd.read_csv(BytesIO(raw))
    frames = []
    for i, brand in enumerate(BRANDS, 1):
        frames.append(pd.DataFrame(dict(id=wide.id, obsID=wide.rownames, alt=i,
                      choice=wide.choice.eq(brand).astype(int), price=wide['price.'+brand],
                      feat=wide['feat.'+brand], brand=brand)))
    return pd.concat(frames).sort_values(['obsID','alt']).reset_index(drop=True)


if __name__ == '__main__':
    with urlopen(URL, timeout=60) as response:
        panel = prepare(response.read())
    panel.to_csv(ROOT/'choices.csv', index=False)
