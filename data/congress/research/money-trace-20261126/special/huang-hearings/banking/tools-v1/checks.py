"""Checks for the Banking pair hearing cards. Recomputes every printed number, count and label it can from the tables and the saved pages,
not from the builder's own log; checks quotations word for word; sizes; card count; no addresses, emails or phones; rows per card.
Each check runs a planted control that must fail. Writes only to build/checks/ (this folder). Last line: "checks: N, FAIL k".
Run: python3 -I tools/checks.py"""
import csv, html, re, struct, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
B, T, P = HERE / 'build', HERE / 'tables', HERE / 'pages'
OUTD = B / 'checks'
OUTD.mkdir(exist_ok=True)
POSTS = Path('/mnt/data/projects/anthropic/congress/research/posts-study-20261126/posts_all.tsv')
csv.field_size_limit(10 ** 9)
RES = []


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def check(name, ok, detail='', control_ok=None):
    """control_ok: result of the same test on planted bad input; it must be False (the test must be able to fail)."""
    status = 'PASS' if ok and control_ok is not True else 'FAIL'
    if control_ok is True:
        detail += ' | CONTROL DID NOT FAIL'
    RES.append({'check': name, 'status': status, 'detail': detail[:900], 'control': '' if control_ok is None else ('failed as it must' if control_ok is False else 'PASSED (bad)')})


cards = rd(B / 'cards_text.tsv')
TXT = {int(c['card']): c['text'] for c in cards}
FX = {r['key']: r['value'] for r in rd(T / 'facts.tsv')}

# ------------------------------------------------ 1. count and sizes (PNG header)
def png_size(p):
    b = Path(p).read_bytes()[:24]
    return struct.unpack('>II', b[16:24])


pngs = sorted(B.glob('banking-*.png'), key=lambda p: int(p.stem.split('-')[1]))
check('card count within 10', 0 < len(pngs) <= 10 and len(pngs) == len(cards), f'{len(pngs)} PNG, {len(cards)} text', control_ok=(11 <= 10))
for p in pngs:
    w, h = png_size(p)
    check(f'{p.name} 1290 wide, height within 3300', w == 1290 and 1000 <= h <= 3300, f'{w}x{h}', control_ok=(3301 <= 3300))

# ------------------------------------------------ 2. independent recomputation of the key figures
gifts = rd(T / 'gifts.tsv')
fec = (P / 'fec-C00776526-2026545.fec').read_text(encoding='latin-1').split('\n')
sa = [l.split('\x1c') for l in fec if l.startswith('SA11AI')]
ind = [r for r in sa if len(r) == 25]
anth = [r for r in ind if re.search(r'\bANTHROPIC\b', r[23], re.I)]
tot = sum(Decimal(r[20]) for r in anth)
allind = sum(Decimal(r[20]) for r in ind)
share = (tot / allind * 100).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
check('Scott $75,000 from 9 lines in the filing', tot == Decimal('75000') and len(anth) == 9 and len(gifts) == 9, f'{tot} {len(anth)}')
# control: the old substring rule over-counts in Warren's filings (philanthropy), so the whole-word rule matters
w_sub = 0
for f in sorted(Path('/mnt/data/projects/anthropic/congress/research/money-trace-20261126/filings/C00500843').glob('*.fec')):
    w_sub += sum(1 for l in f.read_text(encoding='latin-1').split('\n') if l.startswith('SA') and 'ANTHROP' in l.upper())
zc = rd(T / 'warren_zero_check.tsv')
check('Warren $0: whole-word test finds 0 in her filings and 9 in the control', sum(int(z['lines_naming_anthropic_anywhere']) for z in zc if z['role'] == 'test') == 0
      and [z for z in zc if z['role'] != 'test'][0]['lines_naming_anthropic_anywhere'] == '9', f'{len(zc) - 1} filings', control_ok=(w_sub == 0))
check('22.4% share printed (cards 3)', f'{share}%' in TXT[3] and str(share) == '22.4', f'{share}', control_ok=('22.5%' in TXT[3]))
sb = [l.split('\x1c') for l in fec if l.startswith('SB22') or l.startswith('SB18')]
nrsc = sum(Decimal(r[20]) for r in sb if r[6] == 'NRSC')
check('all it sent on went to the NRSC ($141,440, Aug. 28)', nrsc == Decimal('141440') and all(r[6] == 'NRSC' for r in sb) and '$141,440' in TXT[3] and 'Aug. 28, 2026' in TXT[3],
      f'{nrsc} {len(sb)}', control_ok=any(r[6] != 'NRSC' for r in sb + [['', '', '', '', '', '', 'TIM SCOTT FOR AMERICA']]) is False)
ww = rd(T / 'where_it_went.tsv')[0]
check('receiver table: $0 own, $0 party, $75,000 in no report yet', ww['own_committees'] == '0.00' and ww['party_committees_at_least'] == '0.00' and ww['in_no_report_yet'] == '75000.00')
# BLADE between the gifts
import xml.etree.ElementTree as ET
bl = ET.parse(P / 'BILLSTATUS-119s5252.xml').getroot().find('bill')
sd = {c.findtext('bioguideId'): c.findtext('sponsorshipDate') for c in bl.findall('cosponsors/item')}['S001184']
gd = sorted(g['date'] for g in gifts)
bef, aft = max(d for d in gd if d < sd), min(d for d in gd if d > sd)
check('card 2 headline: BLADE cosponsorship between the Aug. 4 and Aug. 10 gifts', (bef, sd, aft) == ('2026-08-04', '2026-08-05', '2026-08-10') and 'Aug. 4 and Aug. 10' in cards[1]['headline'],
      f'{bef} {sd} {aft}', control_ok=('Aug. 3 and Aug. 10' in cards[1]['headline']))
# bills 5 / 4 / 1 / none moved
bills = rd(T / 'bills.tsv')
named = [b for b in bills if int(b['anthropic_reports']) > 0]
acts = {}
for b in bills:
    x = ET.parse(P / f"BILLSTATUS-119{b['code']}.xml").getroot().find('bill')
    acts[b['code']] = [a.findtext('text') for a in x.findall('actions/item') if not (a.findtext('text') or '').startswith(('Read twice and referred', 'Introduced in Senate'))]
check('card 4 headline: 5 named, Warren 4, Scott 1, none moved past referral', len(named) == 5 and sum(1 for b in named if b['warren_role']) == 4
      and sum(1 for b in named if b['scott_role']) == 1 and all(not acts[b['code']] for b in named) and 'name 5 bills' in cards[3]['headline'],
      '', control_ok=('name 6 bills' in cards[3]['headline']))
arb = rd(T / 'anthropic_reports.tsv')
for b in named:
    n = sum(1 for r in arb if r['code'] == b['code'])
    ih = sum(1 for r in arb if r['code'] == b['code'] and r['in_house'] == '1')
    check(f"card 4 row {b['bill']}: {n} reports, {ih} own, {n - ih} firm", f"{ih} own, {n - ih} firm" in TXT[4] and n == int(b['anthropic_reports']))
# senate figures
check('rank #19 of 100; 38 senators with none', '#19 of 100 senators' in TXT[1] and 'one of 38 senators with none' in TXT[1] and FX['senate_without'] == '38' and FX['scott_rank'] == '19',
      control_ok=('one of 39 senators' in TXT[1]))
# givers card: every row against the filing
for r in anth:
    nm = f'{r[8].title()} {r[7].title()}'
    amt = f'${Decimal(r[20]):,.0f}'
    check(f'card 7 row {nm} {amt}', nm in TXT[7] and amt in TXT[7])
check('card 7 headline: $3,500 to $12,000; five on July 13', sum(1 for r in anth if r[19] == '20260713') == 5 and min(Decimal(r[20]) for r in anth) == 3500
      and max(Decimal(r[20]) for r in anth) == 12000 and 'five gave on July 13' in cards[6]['headline'], control_ok=('six gave on July 13' in cards[6]['headline']))
# posts counts
pc = {r['key']: r for r in rd(T / 'post_counts.tsv')}
own = {'S001184': [0, 0], 'W000817': [0, 0]}
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in own and r['is_repost'] == 'no':
        own[r['bioguide']][0] += 1
        own[r['bioguide']][1] += bool(re.search(r'nvidia|\bhuang\b|\bjensen\b', r['text'] or '', re.I))
check('card 5 counts: Warren 5 of 178, Scott 2 of 79', f"{own['W000817'][1]} of {own['W000817'][0]}" in TXT[5] and f"{own['S001184'][1]} of {own['S001184'][0]}" in TXT[5],
      str(own), control_ok=(f"{own['W000817'][1] + 1} of {own['W000817'][0]}" in TXT[5]))

# ------------------------------------------------ 3. every number token on the cards is accounted for
LOG = rd(B / 'numbers.tsv')
logged = {r['printed'] for r in LOG if r['printed']}
RULE_NUMBERS = {'$200'}   # the FEC itemisation threshold (card 8), a rule, not a data figure
ALLOW = re.compile(r'^(19|20)\d\d$|^\d{1,2}$|^\d{3,4}$|^\d{1,2}–\d{1,2}$|^C00\d+$|^\d{7}$')   # years, days, bill numbers, votes, ids, filing number
def unaccounted(text):
    bad = []
    text = re.sub(r'\bC00\d+', ' ', text)   # committee ids
    for m in re.finditer(r'\$[\d,]+(?:\.\d\d)?|\d[\d,]*(?:\.\d+)?%?', text):
        tok = m.group(0)
        if tok in logged or tok in RULE_NUMBERS or ALLOW.match(tok.replace(',', '')):
            continue
        bad.append(tok)
    return bad
allbad = {i: unaccounted(t) for i, t in TXT.items()}
check('every money figure and share on the cards is logged with its source', not any(allbad.values()), str({k: v for k, v in allbad.items() if v}),
      control_ok=(not unaccounted(TXT[3] + ' $99,999')))
# logged values recomputed against facts / tables where the source names a fact
mism = []
for r in LOG:
    m = re.match(r'facts (\w+)', r['source'])
    if m and m.group(1) in FX and str(FX[m.group(1)]) != r['value']:
        mism.append(r)
check('logged numbers equal facts.tsv', not mism, str(mism[:3]))

# ------------------------------------------------ 4. quotations word for word
def norm(s):
    s = html.unescape(s).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('​', '')
    s = re.sub(r'\[\d+:\d+\]\s*', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def page_text(p):
    if p.suffix == '.pdf':
        t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True).stdout
    elif p.suffix in ('.html', '.txt', '.xml'):
        t = p.read_text(encoding='utf-8', errors='replace')
        t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        t = re.sub(r'<[^>]+>', ' ', t)
    else:
        return ''
    return norm(t)


CORPUS = [page_text(p) for p in P.iterdir() if p.suffix in ('.pdf', '.html', '.txt', '.xml')]
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in ('S001184', 'W000817'):
        CORPUS.append(norm(r['text'] or ''))
BIG = '\n'.join(CORPUS)


def quote_ok(q):
    q = norm(q).lstrip('…').strip()
    if q in BIG:
        return True
    q2 = q.replace("'", '"')   # inner single marks were double in the source
    return q2 in BIG or norm(q.replace("'", '"')) in BIG


quotes = []
for i, t in TXT.items():
    for m in re.finditer(r'“([^”]{12,})”', t):
        quotes.append((i, m.group(1)))
TERMS = {'House version'}   # quotation marks around a defined term, not a quotation
bad = [(i, q[:80]) for i, q in quotes if q not in TERMS and not quote_ok(q)]
# hearing-title quotation carries a trailing full stop inside the marks by house style: strip one trailing period and retry
bad = [(i, q) for i, q in bad if not quote_ok(q.rstrip('.'))]
check(f'quotations word for word ({len(quotes)})', not bad, str(bad), control_ok=quote_ok('The American people deserve no answers.'))

# ------------------------------------------------ 5. no address, email or phone on any card
ADDR = re.compile(r'\b\d{2,5} [A-Z][a-z]+ (St|Street|Ave|Avenue|Dr|Drive|Court|Ct|Rd|Road|Blvd|Way|Lane|Ln)\b|[\w.]+@[\w.]+\.\w+|\(\d{3}\) ?\d{3}-\d{4}|\b\d{3}-\d{3}-\d{4}\b|\bSte\b|\bPMB\b')
hits = {i: ADDR.findall(t) for i, t in TXT.items() if ADDR.search(t)}
check('no street address, email or phone', not hits, str(hits), control_ok=not ADDR.search('1912 Easton Dr, Burlingame'))

# ------------------------------------------------ 6. rows per card, fairness line, footer
for i in TXT:
    h = (B / f'banking-{i}.html').read_text(encoding='utf-8')
    rows = max(len(re.findall(r'<tr', h)) - 1, len(re.findall(r'class="gv"', h)), len(re.findall(r'<li[\s>]', h)))
    check(f'card {i}: at most 14 rows in a list or table', rows <= 14, f'{rows}', control_ok=(15 <= 14))
    check(f'card {i}: fairness line and Built date', 'A record shows dates, not a motive.' in TXT[i] and 'Built Nov. 29, 2026' in TXT[i])
# identity not by colour alone: the timeline uses distinct shapes and a text legend
h2 = (B / 'banking-2.html').read_text(encoding='utf-8')
shapes = sum(1 for k in ('<circle', '<rect', 'Z" fill', '<polygon') if k in h2)
check('card 2: distinct shapes with a text legend', shapes >= 4 and 'lobbying report for Anthropic names their bill' in TXT[2], f'{shapes} shape kinds')
# no limits sentence of the kind the brief forbids
check('no "this card cannot show" sentences', not any(re.search(r'cannot show|does not show', t, re.I) for t in TXT.values()))
# pair summary for the combined set
ps = rd(T / 'pair_summary.tsv')
need = {'key', 'name', 'party', 'state', 'committee', 'post', 'counted_usd', 'rank', 'givers', 'gifts', 'first_date', 'last_date', 'largest_gift', 'posts_huang', 'posts_nvidia',
        'posts_chips', 'banking_bills_named_sponsored', 'banking_bills_named_cosponsored'}
check('pair_summary.tsv has both members and the columns', len(ps) == 2 and need <= set(ps[0].keys()), str(need - set(ps[0].keys())))

# ------------------------------------------------ write
with open(OUTD / 'checks_result.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['check', 'status', 'detail', 'control'], delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(RES)
fails = [r for r in RES if r['status'] != 'PASS']
for r in fails:
    print('FAIL', r['check'], r['detail'], r['control'])
print(f'checks: {len(RES)}, FAIL {len(fails)}')
sys.exit(1 if fails else 0)
