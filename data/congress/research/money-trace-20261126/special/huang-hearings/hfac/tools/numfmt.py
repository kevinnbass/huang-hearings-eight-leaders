"""Number formats shared by build_cards.py (which prints) and checks.py (which re-derives every printed number from its own cell).
A printed number is registered as (card, part, printed, kind, ref, fmt): kind 'fact' (ref = facts.tsv key), 'cell' (ref = 'table :: col=val && col=val :: column'),
or 'literal' (ref = why: a form number, a statute, an axis tick, an office's years). checks.py C9 re-derives fact and cell entries."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import math, re
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
def usd(v, dec=False):
    v = float(v)
    if v < 0: return '−' + usd(-v, dec)
    return f'${v:,.2f}' if dec else f'${v:,.0f}'
def klab(v):
    """One rule for every bar label: thousands of dollars, nearest thousand, halves up."""
    return f'${int((Decimal(str(round(float(v), 2))) / 1000).quantize(Decimal(1), rounding=ROUND_HALF_UP)):,}k'
def dshort(s):
    d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}'
FMT = {
    'usd': lambda v: usd(v), 'usd2': lambda v: usd(v, True), 'klab': klab,
    'mil': lambda v: f'${float(v) / 1e6:.2f} million', 'mil1': lambda v: f'${float(v) / 1e6:.1f} million', 'mil0': lambda v: f'${float(v) / 1e6:.0f} million',
    'pct': lambda v: f'{100 * float(v):.1f}%', 'pfloor': lambda v: f'{math.floor(100 * float(v))}%', 'f1pct': lambda v: f'{float(v):.1f}%',
    'int': lambda v: f'{int(float(v))}', 'intc': lambda v: f'{int(float(v)):,}', 'x2': lambda v: f'{float(v):.2f}',
    'dshort': dshort, 'str': lambda v: str(v),
}
DATE_RX = re.compile(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.|January|February|August|September|October|November|December)'
                     r'(?:\s+\d{1,2}(?!\d)(?:\s*[–-]\s*(?:[A-Z][a-z]+\.?\s+)?\d{1,2}(?!\d))?)?(?:,?\s+\d{4}(?!\d))?')
TOKEN_RX = re.compile(r'(?<![A-Za-z\d])[$−-]?\d[\d,]*(?:\.\d+)?(?:%|k\b| million\b|M\b|×)?')
def tokens(text):
    """Number tokens of a text, outside quotations (C7 checks those word for word) and outside calendar dates."""
    t = re.sub(r'“[^”]*”', ' ', text)
    t = DATE_RX.sub(' ', t)
    return [m.group(0).rstrip(',.') for m in TOKEN_RX.finditer(t)]
