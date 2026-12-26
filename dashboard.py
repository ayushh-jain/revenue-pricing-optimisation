"""Bundle the fitted results into a portable, self-contained HTML file."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent


def build():
    data = {}
    for name in ['shares','coefficients','scenarios','validation']:
        frame = pd.read_csv(ROOT/'results'/f'{name}.csv')
        data[name] = frame.to_dict('records')
    panel = pd.read_csv(ROOT/'choices.csv')
    data['households'] = panel.id.nunique()
    assert panel.obsID.nunique() == sum(r['purchases'] for r in data['shares'])
    assert len(data['scenarios']) == 20
    body = (ROOT/'template.html').read_text(encoding='utf-8')
    payload = json.dumps(data, allow_nan=False, separators=(',',':')).replace('<',r'\u003c')
    (ROOT/'dashboard.html').write_text(body.replace('__RESULTS__', payload),encoding='utf-8')


if __name__ == '__main__':
    build()
