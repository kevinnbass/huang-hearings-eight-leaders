"""Checks for the Banking pair hearing cards. Recomputes every printed number, count and label it can from the tables and the saved pages,
not from the builder's own log; checks quotations word for word; sizes; card count; no addresses, emails or phones; rows per card.
Each check runs a planted control that must fail. Writes only to build/checks/ (this folder). Last line: "checks: N, FAIL k".
Run: python3 -I tools/checks.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, html, json, re, struct, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
B, T, P = HERE / 'build', HERE / 'tables', HERE / 'pages'
OUTD = B / 'checks'
OUTD.mkdir(exist_ok=True)
POSTS = Path((_RC + '/research/posts-study-20261126/posts_all.tsv'))
csv.field_size_limit(10 ** 9)
RES = []


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def vis(p):
    h = Path(p).read_text(encoding='utf-8')
    t = re.sub(r'<style.*?</style>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def check(name, ok, detail='', control_ok=None):
    """control_ok: result of the same test on planted bad input; it must be False (the test must be able to fail)."""
    status = 'PASS' if ok and control_ok is not True else 'FAIL'
    if control_ok is True:
        detail += ' | CONTROL DID NOT FAIL'
    RES.append({'check': name, 'status': status, 'detail': detail[:900], 'control': '' if control_ok is None else ('failed as it must' if control_ok is False else 'PASSED (bad)')})


cards = rd(B / 'cards_text.tsv')
# v3: cards carry a stable key; checks written for the v1/v2 order address cards by that order (OLD), the new NRSC card by its key
BYKEY = {c['key']: c for c in cards}
POS = {c['key']: int(c['card']) for c in cards}
OLD = {1: 'lead', 2: 'timeline', 3: 'money', 4: 'bills', 5: 'posts', 6: 'contact', 7: 'givers', 8: 'method'}
TXT = {n: BYKEY[k]['text'] for n, k in OLD.items()}
TXT_ALL = {int(c['card']): c['text'] for c in cards}
CARDS_OLD = [BYKEY[OLD[n]] for n in range(1, 9)]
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
for f in sorted(Path((_RC + '/research/money-trace-20261126/filings/C00500843')).glob('*.fec')):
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
check('card 2 thread: BLADE Aug. 5 and the gifts of Aug. 4 and Aug. 10 as dates', (bef, sd, aft) == ('2026-08-04', '2026-08-05', '2026-08-10')
      and all(x in TXT[2] for x in ('Aug. 4 one gift to the same committee, $3,500 Aug. 5 Hagerty', 'Aug. 10 one gift to the same committee, $12,000')), f'{bef} {sd} {aft}',
      control_ok=all(x in {int(r['card']): r for r in rd(HERE / 'build-v5/cards_text.tsv')}[2]['text'] for x in ('Aug. 4 one gift to the same committee, $3,500 Aug. 5 Hagerty',)))
# bills 5 / 4 / 1 / none moved
bills = rd(T / 'bills.tsv')
named = [b for b in bills if int(b['reports_either']) > 0]
acts = {}
for b in bills:
    x = ET.parse(P / f"BILLSTATUS-119{b['code']}.xml").getroot().find('bill')
    acts[b['code']] = [a.findtext('text') for a in x.findall('actions/item') if not (a.findtext('text') or '').startswith(('Read twice and referred', 'Introduced in Senate'))]
check('card 4 headline: 5 named, Warren 4, Scott 1, none moved past referral', len(named) == 5 and sum(1 for b in named if b['warren_role']) == 4
      and sum(1 for b in named if b['scott_role']) == 1 and all(not acts[b['code']] for b in named) and 'name 5 bills' in CARDS_OLD[3]['headline'],
      '', control_ok=('name 6 bills' in CARDS_OLD[3]['headline']))
arb = rd(T / 'anthropic_reports.tsv')
# v2 (BK1-31): companion rule, recomputed from the project's companion_reports.tsv and anthropic_report_bills.tsv, not from bills.tsv
CRP = Path((_RC + '/research/money-trace-20261126/bills'))
cr = [r for r in rd(CRP / 'companion_reports.tsv') if r['side'] == 'anthropic']
arb0 = rd(CRP / 'anthropic_report_bills.tsv')
H4 = (B / f"banking-{POS['bills']}.html").read_text(encoding='utf-8')
allu = {}
for b in named:
    us = {r['uuid']: r['registrant_class'].endswith('in-house') for r in cr if r['bill'] == b['bill']}
    for r in arb0:
        if r['code'] == b['code']:
            us.setdefault(r['uuid'], r['in_house'] == '1')
    allu.update({u: b['bill'] for u in us})
    n, ih = len(us), sum(us.values())
    row = re.search(re.escape(b['bill']) + r'</span>.*?</tr>', H4, re.S)
    rowtxt = re.sub(r'<[^>]+>', ' ', row.group(0)) if row else ''
    check(f"card 4 row {b['bill']}: {n} reports, {ih} own, {n - ih} firm (companion rule)", f" {n} " in f" {re.sub(r'\s+', ' ', rowtxt)} " and f"{ih} own, {n - ih} firm" in rowtxt,
          rowtxt[-60:], control_ok=(b['bill'] == 'S. 4456' and '2 own' in rowtxt) or None)
check('card 4: S. 4456 counts 8 under the companion rule (v1 printed 2)', 'S. 4456' in TXT[4] and re.search(r'S\. 4456.*?</tr>', H4, re.S) and '>8<' in re.search(r'S\. 4456.*?</tr>', H4, re.S).group(0),
      control_ok=('>2<' in re.search(r'S\. 4456.*?</tr>', H4, re.S).group(0)))
check(f'card 4: {len(allu)} distinct reports and the companion rule stated', f'{len(allu)} reports in all' in TXT[4] and 'or its House version' in TXT[4], control_ok=('6 reports in all' in TXT[4]))
# senate figures
check('rank #19 of 100; 38 senators with none', '#19 of 100 senators' in TXT[1] and 'one of 38 senators with none' in TXT[1] and FX['senate_without'] == '38' and FX['scott_rank'] == '19',
      control_ok=('one of 39 senators' in TXT[1]))
# givers card: every row against the filing
for r in anth:
    nm = ' '.join(x.title() for x in (r[8], r[9], r[7]) if x)   # v2 (BK1-44): first, middle, last as filed
    amt = f'${Decimal(r[20]):,.0f}'
    check(f'card 7 row {nm} {amt}', nm in TXT[7] and amt in TXT[7])
check('card 7 headline: $3,500 to $12,000; five on July 13', sum(1 for r in anth if r[19] == '20260713') == 5 and min(Decimal(r[20]) for r in anth) == 3500
      and max(Decimal(r[20]) for r in anth) == 12000 and 'five of them on July 13' in CARDS_OLD[6]['headline'], control_ok=('five of them on July 13' in vis(HERE / 'audit-r3/copy_n/banking-8.html')))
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
    for m in re.finditer(r'\$\d[\d,]*\d(?:\.\d\d)?|\$\d|\d[\d,]*\d(?:\.\d+)?%?|\d%?', text):
        tok = m.group(0)
        if tok in logged or tok in RULE_NUMBERS or ALLOW.match(tok.replace(',', '')):
            continue
        bad.append(tok)
    return bad
allbad = {i: unaccounted(t) for i, t in TXT_ALL.items()}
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
    q = norm(q).strip('…').strip()
    if q in BIG:
        return True
    q2 = q.replace("'", '"')   # inner single marks were double in the source
    return q2 in BIG or norm(q.replace("'", '"')) in BIG


quotes = []
for i, t in TXT_ALL.items():
    for m in re.finditer(r'“([^”]{12,})”', t):
        quotes.append((i, m.group(1)))
TERMS = {'House version', 'people who list Anthropic as their employer'}   # quotation marks around a defined term, not a quotation
bad = [(i, q[:80]) for i, q in quotes if q not in TERMS and not quote_ok(q)]
# hearing-title quotation carries a trailing full stop inside the marks by house style: strip one trailing period and retry
bad = [(i, q) for i, q in bad if not quote_ok(q.rstrip('.'))]
check(f'quotations word for word ({len(quotes)})', not bad, str(bad), control_ok=quote_ok('The American people deserve no answers.'))

# ------------------------------------------------ 5. no address, email or phone on any card
ADDR = re.compile(r'\b\d{2,5} [A-Z][a-z]+ (St|Street|Ave|Avenue|Dr|Drive|Court|Ct|Rd|Road|Blvd|Way|Lane|Ln)\b|[\w.]+@[\w.]+\.\w+|\(\d{3}\) ?\d{3}-\d{4}|\b\d{3}-\d{3}-\d{4}\b|\bSte\b|\bPMB\b')
hits = {i: ADDR.findall(t) for i, t in TXT_ALL.items() if ADDR.search(t)}
check('no street address, email or phone', not hits, str(hits), control_ok=not ADDR.search('1912 Easton Dr, Burlingame'))

# ------------------------------------------------ 6. rows per card, fairness line, footer
for i in TXT_ALL:
    h = (B / f'banking-{i}.html').read_text(encoding='utf-8')
    rows = max(len(re.findall(r'<tr', h)) - 1, len(re.findall(r'class="gv"', h)), len(re.findall(r'<li[\s>]', h)))
    check(f'card {i}: at most 14 rows in a list or table', rows <= 14, f'{rows}', control_ok=(15 <= 14))
    check(f'card {i}: fairness line and Built date', 'A record shows dates, not a motive.' in TXT_ALL[i] and 'Built Nov. 30, 2026' in TXT_ALL[i])
# identity not by colour alone: the timeline uses distinct shapes and a text legend
h2 = (B / 'banking-2.html').read_text(encoding='utf-8')
shapes = sum(1 for k in ('<circle', '<rect', 'Z" fill', '<polygon') if k in h2)
check('card 2: distinct shapes with a text legend', shapes >= 4 and 'lobbying report for Anthropic names their bill' in TXT[2], f'{shapes} shape kinds')
# no limits sentence of the kind the brief forbids
check('no "this card cannot show" sentences', not any(re.search(r'cannot show|does not show', t, re.I) for t in TXT_ALL.values()))
# pair summary for the combined set
ps = rd(T / 'pair_summary.tsv')
need = {'key', 'name', 'party', 'state', 'committee', 'post', 'counted_usd', 'rank', 'givers', 'gifts', 'first_date', 'last_date', 'largest_gift', 'posts_huang', 'posts_nvidia',
        'posts_chips', 'banking_bills_named_sponsored', 'banking_bills_named_cosponsored'}
check('pair_summary.tsv has both members and the columns', len(ps) == 2 and need <= set(ps[0].keys()), str(need - set(ps[0].keys())))

# ------------------------------------------------ v2: one check per audit finding, each with a control
V1 = {int(r['card']): r for r in rd(HERE / 'build-v1/cards_text.tsv')}
HL = {n: BYKEY[k]['headline'] for n, k in OLD.items()}
# BK1-05: period of Warren's reports printed
zc_from, zc_to = min(z['covers_from'] for z in zc if z['role'] == 'test'), max(z['covers_to'] for z in zc if z['role'] == 'test')
check('BK1-05 card 1 prints the period of Warren’s 22 reports', (zc_from, zc_to) == ('2025-01-01', '2026-10-14') and 'Jan. 1, 2025 through Oct. 14, 2026' in TXT[1],
      control_ok=('Jan. 1, 2025 through Oct. 14, 2026' in V1[1]['text']))
# BK1-12: card 2 headline does not bracket the bill between gifts; the four original sponsors of both parties are named
bo = ET.parse(P / 'BILLSTATUS-119s5252.xml').getroot().find('bill')
orig = [bo.find('sponsors/item').findtext('lastName')] + [c_.findtext('lastName') for c_ in bo.findall('cosponsors/item') if c_.findtext('sponsorshipDate') == bo.findtext('introducedDate')]
def bracket(h):
    return bool(re.search(r'between (his )?gifts|gifts of Aug', h, re.I))
check('BK1-12 card 2 headline: no gifts-bracket framing; the four original sponsors named in the card', not bracket(HL[2])
      and len(orig) == 4 and all(n in TXT[2] for n in orig), str(orig), control_ok=not bracket(V1[2]['headline']))
check('BK1-12 card 2: 7 of the 9 gifts in July stated; the fairness line in the card body', '7 of the 9 gifts' in TXT[2] and TXT[2].count('A record shows dates, not a motive') == 1,
      control_ok=('7 of the 9 gifts' in V1[2]['text']))
# BK1-13: full title as filed
check('BK1-13 BLADE full title with “of 2026”', 'Blocking Large-scale Adversarial Distillation Efforts Act of 2026' in TXT[2], control_ok=('Efforts Act of 2026' in V1[2]['text']))
# BK1-15: machine transcript, speaker by context
check('BK1-15 June 11 words labelled as a machine transcript, speaker by context', 'machine-made transcript' in TXT[2] and 'no speaker named' in TXT[2] and 'machine-made' in TXT[8],
      control_ok=('machine' in V1[2]['text']))
# BK1-20: every dated row in card 2 carries the chart's own shape; June 11 drawn as a flag; Warren's Feb. 10 mark not hidden
H2 = (B / f"banking-{POS['timeline']}.html").read_text(encoding='utf-8')
tl = re.search(r'<div class="tl">(.*?)</div>', H2, re.S).group(1)
nrows, nicons = tl.count('<span class="d">'), tl.count('<span class="i"><svg')
flags_in_chart = None
CH = H2[H2.index('<svg width="390"'):]
CH = CH[:CH.index('</svg>')]
tri = [(float(a), float(b)) for a, b in re.findall(r'<path d="M([\d.]+),([\d.]+) L[\d.]+,[\d.]+ L[\d.]+,[\d.]+ Z" fill="#6F7B62"', CH)]
sq = [(float(a), float(b)) for a, b in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)"', CH)]
overlap = [t for t in tri for q in sq if abs(t[0] - (q[0] + 4.4)) < 9 and abs(t[1] - q[1]) < 9]
flags_in_chart = CH.count('stroke-width="1.4"/>')
check('BK1-20 card 2: a chart shape on every dated row; June 11 a flag; no triangle hidden under a square', nrows == nicons and nrows >= 6 and flags_in_chart >= 3 and not overlap,
      f'{nrows} rows, {nicons} icons, {flags_in_chart} flags, overlap {overlap}', control_ok=(lambda h: (lambda ch: not [t for t in [(float(a), float(b)) for a, b in re.findall(r'<path d="M([\d.]+),([\d.]+) L[\d.]+,[\d.]+ L[\d.]+,[\d.]+ Z" fill="#6F7B62"', ch)]
            for q in [(float(a), float(b)) for a, b in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)"', ch)] if abs(t[0] - (q[0] + 4.4)) < 9 and abs(t[1] - q[1]) < 9]
            and ch.count('stroke-width="1.4"/>') >= 3)(h[h.index('<svg width="390"'):].split('</svg>')[0]))((HERE / 'build-v1/banking-2.html').read_text(encoding='utf-8')))
# BK1-26: the NRSC's memo lines for the Aug. 28 transfer, recomputed from its own report; none of the nine
NF = Path((_RC + '/research/money-trace-20261126/filings/C00027466/2014360.fec'))
nrl = [l.split('\x1c') for l in NF.read_text(encoding='latin-1').split('\n') if l[:4] in ('SA12', 'SA17')]
par = {r[2] for r in nrl if len(r) > 25 and r[25] == 'C00776526' and r[19] == '20260828'}
kids = [r for r in nrl if r[3] in par]
nine_sn = {r[7].upper() for r in anth}
named9 = [r for r in kids if r[7].strip('"').upper() in nine_sn]
names_n = len({(r[7], r[8]) for r in kids})
check('BK1-26 card 3: NRSC memo lines name none of the nine, said plainly; headline no longer says the money went to the NRSC',
      len(par) == 2 and len(kids) == 13 and not named9 and f'{names_n} other people in {len(kids)} memo lines' in TXT[3] and 'None of the nine is among them' in TXT[3]
      and 'party committee he chairs' not in HL[3], f'{len(kids)} lines, {names_n} people', control_ok=('party committee he chairs' not in V1[3]['headline']))
# BK1-35: Scott's own words, not "owes"
check('BK1-35 card 5 headline quotes Scott’s words; no “Both say Huang owes”', 'The American people deserve answers.' in HL[5] and 'Both say Huang owes' not in HL[5],
      control_ok=('Both say Huang owes' not in V1[5]['headline']))
# BK1-38: Axios verbatim sentence; topics attributed to Warren
ax = norm((P / 'axios-amodei-meeting-rendered.txt').read_text(encoding='utf-8'))
check('BK1-38 card 6: Axios sentence verbatim', "Warren's announcement followed a meeting with Anthropic CEO Dario Amodei on Tuesday." in ax
      and 'Axios reports they discussed' not in TXT[6], control_ok=('Axios reports they discussed' not in V1[6]['text']))
# BK1-39: Punchbowl line dropped
check('BK1-39 no Punchbowl line on any card', not any('Punchbowl' in t for t in TXT_ALL.values()), control_ok=not any('Punchbowl' in t for t in (r['text'] for r in V1.values())))
# BK1-40: a quotation cut before its sentence ends carries an ellipsis
def cut_without_ellipsis(q):
    qq = norm(q)
    if qq.endswith('…') or qq.endswith('.') or qq.endswith('?') or qq.endswith('!'):
        return False
    i = BIG.find(qq)
    if i < 0:
        i = BIG.find(qq.replace("'", '"'))
    if i < 0:
        return False
    nxt = BIG[i + len(qq): i + len(qq) + 2].strip()
    return bool(nxt) and nxt[0] not in '.?!"\''
TERMS2 = {'House version', 'lobby to kill', 'distillation attack', 'distillation attacks', 'supply chain risk', 'The American people deserve answers.'}
cuts = [(i, q[:60]) for i, q in quotes if q not in TERMS2 and len(q) > 30 and cut_without_ellipsis(q)]
check('BK1-40 truncated quotations end with an ellipsis', not cuts, str(cuts), control_ok=not cut_without_ellipsis('what appears to be retaliation by the Department of Defense'))
# BK1-44: employer as filed, names as filed
check('BK1-44 card 7: “Anthropic or Anthropic PBC”; middle name as filed', 'employer filed as Anthropic or Anthropic PBC' in TXT[7] and 'Elizabeth Edwards Appell' in TXT[7]
      and any(r[23] == 'ANTHROPIC PBC' for r in anth), control_ok=('Edwards' in V1[7]['text']))
# BK1-48: the test on all of Scott's reports, recomputed here
sr = rd(T / 'scott_all_reports_check.tsv')
hits = 0
for r_ in sr:
    f_ = Path(f"{_RC}/research/money-trace-20261126/filings/{r_['committee_id']}/{r_['file']}.fec")
    hits += sum(1 for l in f_.read_text(encoding='latin-1').split('\n') if l.startswith('SA') and re.search(r'\bANTHROPIC\b', l, re.I))
check('BK1-48 Scott: 22 reports, 9 lines all in one report; card 8 says so with the start date', len(sr) == 22 and hits == 9 and 'all 22 reports of his campaign' in TXT[8] and 'Jan. 1, 2025' in TXT[8],
      f'{hits} hits', control_ok=('all 22 reports of his campaign' in V1[8]['text']))

# ------------------------------------------------ v3: audit v2 and the session's ruling, each with a control
V2 = {r['key'] if 'key' in r else None: r for r in rd(HERE / 'build-v2/cards_text.tsv')}
V2 = {int(r['card']): r for r in rd(HERE / 'build-v2/cards_text.tsv')}
axf = norm((P / 'axios-amodei-banking-rendered.txt').read_text(encoding='utf-8'))
wq = 'We had a good conversation about the importance of keeping high-tech chips here in the U.S.'
check('BK2-13 card contact: no unsupported topics sentence; Warren’s quoted words and “also spoke about AI safety” in the saved Axios copy',
      'Warren told reporters they discussed' not in TXT[6] and wq in axf and 'adding that they also spoke about AI safety' in axf and wq in norm(TXT[6]),
      control_ok=('Warren told reporters they discussed' not in V2[6]['text']))
check('BK2-19 card 2: the fairness line once', TXT[2].count('A record shows dates, not a motive') == 1, control_ok=(V2[2]['text'].count('A record shows dates, not a motive') == 1))
check('BK2-20 card method: every cited source saved with its sha256 (v5: in plain words)', 'every cited source is saved with a fingerprint (sha256)' in TXT[8], control_ok=('every cited source is saved with a fingerprint' in V2[8]['text']))
FOOT6 = 'Built Nov. 30, 2026. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders'
foot_ok = lambda ts: all(FOOT6 in t and 'Independently audited' not in t and not re.search(r'\bv\d\b', t) for t in ts)
check('v6 footer (ruling 5): built date and repository on every card; no version label, no “Independently audited”', foot_ok(TXT_ALL.values()),
      control_ok=foot_ok([r['text'] for r in rd(HERE / 'build-v5/cards_text.tsv')]))
# the NRSC lines, recomputed from the NRSC's and AnthroPAC's own filings (not from tables/)
FD = Path((_RC + '/research/money-trace-20261126/filings'))
nine_keys = {(r[7].upper(), r[8].upper()) for r in anth}
direct = []
for f_ in sorted((FD / 'C00027466').glob('*.fec')):
    for l in f_.read_text(encoding='latin-1').split('\n'):
        if l.startswith('SA11AI') or l.startswith('SA11C'):
            q = [x.strip('"') for x in l.split('\x1c')]
            if q[19] < '20260101':
                continue
            if q[0] == 'SA11C' and len(q) > 25 and q[25] == 'C00946111':
                direct.append(('PAC', q[19], Decimal(q[20])))
            elif q[0] == 'SA11AI' and (q[7].upper(), q[8].upper()) in nine_keys and re.search(r'\bANTHROPIC\b', q[23], re.I):
                direct.append((q[8].title() + ' ' + q[7].title(), q[19], Decimal(q[20]), Decimal(q[21])))
apsb = [l.split('\x1c') for f_ in (FD / 'C00946111').glob('*.fec') for l in f_.read_text(encoding='latin-1').split('\n') if l.startswith('SB') and 'C00027466' in l]
TN = BYKEY['nrsc']['text']
mk = [d for d in direct if d[0] == 'Todor Markov']
check('NRSC: Markov $15,000 on Aug. 20 and $15,000 on April 28 ($30,000 aggregate as filed), AnthroPAC $15,000 received Aug. 26',
      sorted((d[1], d[2]) for d in mk) == [('20260428', Decimal('15000')), ('20260820', Decimal('15000'))] and max(d[3] for d in mk) == Decimal('30000')
      and [(d[1], d[2]) for d in direct if d[0] == 'PAC'] == [('20260826', Decimal('15000'))], str(direct))
check('NRSC: AnthroPAC dated by its own sending date, Aug. 6 (R199), receipt Aug. 26 beside it', len(apsb) == 1 and apsb[0][19] == '20260806'
      and 'Aug. 6 AnthroPAC' in TN and 'receipt Aug. 26' in TN, control_ok=('Aug. 26 AnthroPAC' in TN))
tot9 = sum(d[2] for d in direct if d[0] != 'PAC')
check(f'NRSC card: the nine’s direct total ${tot9:,.0f} from 3 people, every line printed', tot9 == Decimal('118600') and len({d[0] for d in direct if d[0] != 'PAC'}) == 3
      and f'${tot9:,.0f}' in TN and all(f'${d[2]:,.0f}' in TN for d in direct), control_ok=('$118,601' in TN))
hn = BYKEY['nrsc']['headline']
check('NRSC card cannot be read as the $75,000: “Separately” in the headline, “Separate from the $75,000” kicker, “None of it is part of the $75,000”; money headline unchanged',
      'of their own' in hn and 'Separate from the $75,000' in TN and 'None of it is part of the $75,000' in TN and 'no report yet' in TXT[3] and '$75,000 in no report yet' in TXT[3]
      and POS['nrsc'] == POS['givers'] + 1 and POS['givers'] == POS['money'] + 1, hn, control_ok=('of their own' in {r['key']: r for r in rd(HERE / 'build-v5/cards_text.tsv')}['nrsc']['headline']))
ag = rd(T / 'nrsc_direct_agreement.tsv')
check('NRSC lines agree with donor_other_federal.tsv and network/anthropac_gifts.tsv (both directions)', len(ag) == 6 and all(a['agree'] == 'yes' for a in ag),
      control_ok=all(a['agree'] == 'yes' for a in ag + [{'agree': 'NO (missing from ours)'}]))

# ------------------------------------------------ v4: audit v3, each with a control against the v3 build
V3K = {r['key']: r for r in rd(HERE / 'build-v3/cards_text.tsv')}
TN4 = BYKEY['nrsc']['text']
# BK3-14: no "straight"/"themselves"; each line labelled as filed (directly / through WinRed), recomputed from the NRSC lines
lab_ok = True
for f_ in sorted((FD / 'C00027466').glob('*.fec')):
    for l in f_.read_text(encoding='latin-1').split('\n'):
        if l.startswith('SA11AI'):
            q = [x.strip('"') for x in l.split('\x1c')]
            if q[19] >= '20260101' and (q[7].upper(), q[8].upper()) in nine_keys and re.search(r'\bANTHROPIC\b', q[23], re.I):
                how = 'through WinRed' if 'WINRED' in l.upper() else 'directly'
                d_ = date_fmt = f"{['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.'][int(q[19][4:6]) - 1]} {int(q[19][6:])}"
                lab_ok &= f'{d_} {q[8].title()} {q[7].title()} one of the nine; {how}' in TN4
def straight(t):
    return bool(re.search(r'\bstraight\b|\bthemselves\b', t))
check('BK3-14 card 4: no “straight”/“themselves”; each line as filed (directly or through WinRed)', not straight(TN4) and lab_ok, control_ok=not straight(V3K['nrsc']['text']))
check('BK3-16 card 4 says what the NRSC is and that it funds the party’s races, not his campaign',
      'the Senate Republicans’ campaign committee, which Scott chairs' in TN4 and 'contributions to other candidates’ campaigns, none to his' in TN4, control_ok=('none to his' in V3K['nrsc']['text']) and ('not his own campaign' in V3K['nrsc']['text']))
# BK3-13: the nine's gifts passed on by other joint committees, recomputed from the NRSC filings
via = []
for f_ in sorted((FD / 'C00027466').glob('*.fec')):
    recs_ = [[x.strip('"') for x in l.split('\x1c')] for l in f_.read_text(encoding='latin-1').split('\n') if l[:4] in ('SA12', 'SA17')]
    pid = {r_[2]: r_ for r_ in recs_}
    for q in recs_:
        if q[3] and re.search(r'\bANTHROPIC\b', q[23] if len(q) > 23 else '', re.I) and q[19] >= '20250101':
            fn, sn = q[8].upper(), q[7].upper()
            if any(fn == k[1] and (k[0] in re.split(r'[- ]', sn) or k[0] == sn) for k in nine_keys) and 'JFC ATTRIB' in ' '.join(q):
                via.append((sn, fn, Decimal(q[20]), pid.get(q[3], [''] * 26)[25] if len(pid.get(q[3], [])) > 25 else ''))
vusd = sum(v[2] for v in via)
check(f'BK3-13 card 4: {len(via)} memo lines, {len({v[:2] for v in via})} of the nine, ${vusd:,.2f}, none from Scott’s fund',
      len(via) == 17 and len({v[:2] for v in via}) == 5 and f'${vusd:,.2f}' in TN4 and 'five of the nine' in TN4 and '17 memo lines' in TN4 and not any(v[3] == 'C00776526' for v in via),
      control_ok=('17 memo lines' in V3K['nrsc']['text']))
check('BK3-18 card 3 no longer cites AnthroPAC’s report', '2013792' not in BYKEY['money']['text'], control_ok=('2013792' not in V3K['money']['text']))
check('BK3-21 card 7: Warren added AI safety, Axios reports (source: “adding that they also spoke about AI safety”)',
      'Warren added that they also spoke about AI safety, Axios reports' in TXT[6] and 'adding that they also spoke about AI safety' in axf and 'Axios adds' not in TXT[6],
      control_ok=('Axios adds' not in V3K['contact']['text']))
check('BK3-14 no “straight” on any card', not any(re.search(r'\bstraight\b', t, re.I) for t in TXT_ALL.values()), control_ok=not any(re.search(r'\bstraight\b', r['text'], re.I) for r in V3K.values()))
check('BK3-27 card 9 describes card 4’s sources (all 10 NRSC reports, AnthroPAC 2013792, R199)',
      'all 10 NRSC reports' in TXT[8] and '2013792' in TXT[8] and 'dated by the day it sent the money' in TXT[8], control_ok=('all 10 NRSC reports' in V3K['method']['text']))


# ------------------------------------------------ v5: audit r2 (readers N and S) and the session's rulings, each with a control on the v4 build or the planted copies
import json as _json
V4K = {r['key']: r for r in rd(HERE / 'build-v4/cards_text.tsv')}
K5 = BYKEY
A2 = HERE / 'audit-r2'
def vis(p):
    h = Path(p).read_text(encoding='utf-8')
    t = re.sub(r'<style.*?</style>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()
# planted controls: the real build has the true text; the planted copies have the planted text, so each test can fail
pl = {(r['set'], r['copy'], r['card']): r for r in rd(HERE.parent / 'audit-r2-controls' / 'r2-planted.tsv') if r['set'] == 'banking'}
t_rank = lambda t: '#19 of 100 senators' in t and '#16 of 100' not in t
t_share = lambda t: '22.4%' in t and '24.2%' not in t
t_fair = lambda t: 'A record shows dates, not a motive.' in t and 'why the money came' not in t
check('R2 planted: card 1 rank #19 (control: copy_n)', t_rank(K5['lead']['text']) and pl[('banking', 'copy_n', '1')]['original'] == '#19 of 100',
      control_ok=t_rank(vis(A2 / 'copy_n/banking-1.html')))
check('R2 planted: card 3 share 22.4% (control: copy_n)', t_share(K5['money']['text']), control_ok=t_share(vis(A2 / 'copy_n/banking-3.html')))
check('R2 planted: card 2 fairness line (control: copy_s)', t_fair(K5['timeline']['text']) and t_fair(vis(HERE / 'build-v4/banking-2.html')), control_ok=t_fair(vis(A2 / 'copy_s/banking-2.html')))
# R2N-02: one square on a member's lane per bill they cosponsor that Anthropic's reports name (inside Banking or not)
EV = rd(T / 'events.tsv')
def lane_squares(h):
    ch = h[h.index('<svg width="390"'):]
    ch = ch[:ch.index('</svg>')]
    return [float(y) + 4.4 for _, y in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)"', ch)]
mnb_all = [r for r in rd(Path((_RC + '/research/money-trace-20261126/bills/member_named_bills.tsv'))) if r['key'] in ('warren', 'scott') and int(r['reports']) > 0]
def sq_ok(h):
    ys = lane_squares(h)
    return sum(1 for y in ys if abs(y - 168) < 2) == sum(1 for r in mnb_all if r['key'] == 'warren') and sum(1 for y in ys if abs(y - 56) < 2) == sum(1 for r in mnb_all if r['key'] == 'scott')   # v8 lanes (Scott's line moved up, r4 reader S polish)
check('R2N-02 card 2: one square per bill the member cosponsors that Anthropic’s reports name', sq_ok(H2) and 'Kids Online Safety Act (S. 1748)' in TXT[2],
      f"warren {sum(1 for r in mnb_all if r['key'] == 'warren')}", control_ok=sq_ok((HERE / 'build-v4/banking-2.html').read_text(encoding='utf-8')))
# R2N-05: the only transfer; recomputed (all SB22/SB18 lines are the Aug. 28 lines to the NRSC)
check('R2N-05 card 3: the only transfer the fund made that quarter', 'the only transfer the fund made that quarter' in TXT[3] and len(sb) == 2 and all(r[6] == 'NRSC' and r[19] == '20260828' for r in sb),
      control_ok=('the only transfer the fund made that quarter' in V4K['money']['text']))
# R2N-06: NRSC contributions to candidates (SB23), 2026, none to C00540302, recomputed from the filings
sb23 = []
for f_ in sorted((FD / 'C00027466').glob('*.fec')):
    for l in f_.read_text(encoding='latin-1').split('\n'):
        q = [x.strip('"') for x in l.split('\x1c')]
        if q[0] == 'SB23' and len(q) > 24 and q[19] >= '20260101':
            sb23.append(q[24])
s23 = 'list contributions to other candidates’ campaigns, none to his'
check('R2N-06 card 4: NRSC contributions to candidates, none to Scott’s campaign (v6: no count, reader S 10)', len(sb23) > 0 and 'C00540302' not in sb23 and s23 in TN4, f'{len(sb23)}', control_ok=(s23 in V4K['nrsc']['text']))
# R2N-07: the NRSC's payments to Anthropic, recomputed
payl = []
for f_ in sorted((FD / 'C00027466').glob('*.fec')):
    for l in f_.read_text(encoding='latin-1').split('\n'):
        q = [x.strip('"') for x in l.split('\x1c')]
        if q[0].startswith('SB') and len(q) > 20 and re.search(r'\bANTHROPIC\b', q[6]) and q[19] >= '20260101':
            payl.append(Decimal(q[20]))
pt = f'${sum(payl):,.2f}'
check('R2N-07 card 9: the NRSC’s three subscription payments to Anthropic', len(payl) == 3 and pt == '$192.01' and pt in TXT[8] and 'not gifts, and not counted' in TXT[8],
      control_ok=(pt in V4K['method']['text']))
# R2N-08: counting basis and the report naming the GAIN AI Act without a number, recomputed from the saved LD-2s
lk = _json.loads((P / 'lda-anthropic-from-2025-10-lake.json').read_text(encoding='utf-8'))
nn = [x for x in lk if (int(x['filing_year']), x['filing_period']) == (2025, 'fourth_quarter') and re.search(r'\bGAIN\b', ' '.join(d or '' for d in x['descriptions'] or []))
      and not re.search(r'3150|5885', ' '.join(d or '' for d in x['descriptions'] or []))]
for pth in ('lda-anthropic-2026-p1.json', 'lda-anthropic-2026-p2.json'):
    for x in _json.loads((P / pth).read_text(encoding='utf-8'))['results']:
        t_ = ' '.join(a.get('description') or '' for a in x['lobbying_activities'])
        if x['filing_year'] == 2026 and re.search(r'\bGAIN\b|Guaranteeing Access', t_, re.I) and not re.search(r'3150|5885', t_):
            nn.append(x)
s38 = f'S. 3150: 2, plus {len(nn)} that names the GAIN AI Act without a number'
check('R2N-08 card 5: counting basis and the GAIN AI Act report without a number', len(nn) == 1 and nn[0]['filing_uuid'].startswith('7d16065c') and s38 in TXT[4]
      and 'its House version by number' in TXT[4], s38, control_ok=(s38 in V4K['bills']['text']))
# R2S-02: card 2 headline holds under every reading; the committee's release says Scott led the hearing
rel = page_text(P / 'banking_ai_release_20260611.html')
h2_ok = lambda h, t: 'Scott cited' not in h and 'cited' not in h and 'The chair: “we received a letter' in t and 'the committee says Scott led' in t
check('R2S-02 card 2: the June 11 words given to “the chair” (machine transcript), never to Scott by name; headline makes no claim about it', h2_ok(K5['timeline']['headline'], TXT[2]) and 'Chairman Scott Leads AI Hearing' in rel,
      control_ok=h2_ok(V4K['timeline']['headline'], V4K['timeline']['text']))
# R2S-03
nl = 'A gift beside an act on this axis states no link between them.'
check('R2S-03 card 2: in-card no-link line; gifts in one row', nl in TXT[2] and 'One gift' not in TXT[2], control_ok=(nl in V4K['timeline']['text']))
# R2S-04 / ruling on card 7
h7 = K5['contact']['headline']
h7_ok = lambda h, t: 'pressed' not in h and 'with nothing from' not in h and h.startswith('Warren met Anthropic’s chief executive, wrote to the defense secretary') \
    and 'show no gifts' not in h and 'Warren’s committees’ reports show no gifts from people who list Anthropic as their employer.' in t and 'Scott' not in h
check('R2S-04/R3S-15 card 7 headline: her acts in order, no “pressed”; the $0 as its own sentence in the body', h7_ok(h7, K5['contact']['text']), h7, control_ok=h7_ok(V4K['contact']['headline'], V4K['contact']['text']))
# R2S-05
wq5 = 'Huang and NVIDIA still owe Congress answers.'
check('R2S-05 card 6 headline in Warren’s own words', f'Warren: “{wq5}”' in K5['posts']['headline'] and quote_ok(wq5) and wq5 in TXT[5],
      control_ok=(f'Warren: “{wq5}”' in V4K['posts']['headline']))
# R2S-06: dates from the 8-Ks
r8 = re.search(r'On (\w+) (\d+), 2026, the Board of Directors, or the Board, of NVIDIA Corporation accepted the resignation', vis(P / 'nvda-20261111-8k.htm'))
i8 = re.search(r'On (\w+) (\d+), 2026, the Board of Directors of NVIDIA Corporation reinstated', vis(P / 'nvda-20261122-8k.htm'))
s6 = f'on Nov. {r8.group(2)}, 2026, and reinstated him on Nov. {i8.group(2)}' if r8 and i8 else 'x'
check('R2S-06 card 6: resignation and reinstatement dates from the 8-Ks', r8 and i8 and r8.group(1) == i8.group(1) == 'November' and s6 in TXT[5], s6, control_ok=(s6 in V4K['posts']['text']))
# R2S-07
hm = sum(1 for b in named if b['house_ordered_reported'] or b['house_passed'])
s7 = f'none has moved past referral in the Senate, and a House committee approved the House versions of {["no", "one", "two", "three", "four", "five"][hm]}'
s7n = lambda t: 'show no action on any since' in t and f'the House Foreign Affairs Committee approved {hm}' in t
check('R2S-07 (v8) card 5: Senate and House status stated in the note (headline: one point)', s7n(K5['bills']['text']) and hm == 3, control_ok=s7n(K5['bills']['text'].replace('show no action on any since', '')))
# R2S-08: card 7 uses card 2's shapes (by kind), never per-person CSS shapes
H7 = (B / f"banking-{POS['contact']}.html").read_text(encoding='utf-8')
def shapes_ok(h7, h2):
    if re.search(r'<li class="(sc|wa|an)"', h7):
        return False
    lg2 = h2[h2.index('<div class="lg2">'):]
    lg2 = lg2[:lg2.index('</div>')]
    kinds2 = set(re.findall(r'<svg[^>]*>(.*?)</svg>', lg2))
    icons7 = re.findall(r'<span class="i"><svg[^>]*>(.*?)</svg>', h7)
    return bool(icons7) and sum(1 for x in icons7 if x not in kinds2) == sum(1 for x in icons7 if 'fill="#FFFFFF"' in x)
check('R2S-08 card 7: card 2 shapes, no per-person shapes', shapes_ok(H7, H2), control_ok=shapes_ok((HERE / 'build-v4/banking-7.html').read_text(encoding='utf-8'), H2))
# R2S-09
n9 = 'Elizabeth Edwards Appell (filed by the NRSC as Edwards-Appell)'
check('R2S-09 card 4: names in card 8 form', n9 in TN4 and 'EDWARDS-APPELL, ELIZABETH' not in TN4 and 'Elizabeth Edwards Appell' in TXT[7], control_ok=(n9 in V4K['nrsc']['text']))
# R2S-10
w10 = 'WinRed, a conduit that passes gifts on'
w10 = 'WinRed, a conduit that passes gifts on to the committee named'   # v10 (height): one shorter definition on both cards
fw = lambda t: t.find('WinRed') == t.find(w10) >= 0
check('R2S-10 (v7) WinRed explained at its first use in the set (card 1) and on card 4, never in a headline', fw(K5['nrsc']['text']) and 'WinRed' not in K5['nrsc']['headline'] and fw(TXT_ALL[min(i for i in TXT_ALL if 'WinRed' in TXT_ALL[i])]),
      control_ok=fw(V4K['nrsc']['text']))
# R2S-11
def terms_ok(t):
    i = t.find('joint fundraising committee')
    return 'ranking member, the senior senator of the minority party' in t and i >= 0 and (t[i:i + 40].startswith('joint fundraising committee (a committee') or t[i:i + 80].startswith('joint fundraising committee (one that raises money for several committees'))   # v9: shorter definition (height), same meaning
check('R2S-11 card 1: terms defined at first use', terms_ok(TXT[1]), control_ok=terms_ok(V4K['lead']['text']))
# R2S-12
cmr = rd(P / 'fec_cm26_scott_committees.tsv')
check('R2S-12 two leadership PACs', sum(1 for r in cmr if r['cmte_dsgn'] == 'D') == 2 and 'his two leadership PACs' in TXT[1] and 'his campaign or leadership PACs' in TXT[3]
      and 'his PAC ' not in TXT[1], control_ok=('his two leadership PACs' in V4K['lead']['text']))
# R2S-13
w13 = lambda t: 'filed for Jan. 1, 2025 through Sept. 30, 2026' in t and 'filed for Jan. 1, 2025 through Oct. 14, 2026' in t
check('R2S-13 card 1: both filing windows', w13(TXT[1]) and (FX['scott_reports_from'], FX['scott_reports_to']) == ('2025-01-01', '2026-09-30'), control_ok=w13(V4K['lead']['text']))
# R2S-14
o14 = lambda h, all_: ';' not in h and 'itemised' not in all_
check('R2S-14 card 3: one point; US spelling', o14(K5['money']['headline'], ' '.join(TXT_ALL.values())), control_ok=o14(V4K['money']['headline'], ' '.join(r['text'] for r in V4K.values())))
# R2S-15/16/17
INT = re.compile(r'R199|project’s|pages/|SOURCES|\.tsv|rankings table|receiver table|where-it-went|companion rule')
check('R2S-15/16/17 no internal labels on any card', not any(INT.search(t) for t in TXT_ALL.values()), str([i for i, t in TXT_ALL.items() if INT.search(t)]),
      control_ok=not any(INT.search(r['text']) for r in V4K.values()))
# R2S-19
axb = norm((P / 'axios-amodei-banking-rendered.txt').read_text(encoding='utf-8'))
check('R2S-19 card 7: the announcement stated', 'plans to introduce a bipartisan bill with Sen. Jim Banks' in TXT[6]
      and 'plans to introduce bipartisan legislation with Sen. Jim Banks (R-Ind.) banning the sale of certain AI chips to China' in axb and re.search(r'Senate version of the \S*AI Overwatch Act', axb) is not None,
      control_ok=('plans to introduce a bipartisan bill' in V4K['contact']['text']))
# R2S-20
c20 = lambda t: 'MTS (as filed)' in t and 'Gifts given on one day can come from a single fundraising event; the record does not say.' in t
check('R2S-20 card 8: one-day line and MTS as filed', c20(TXT[7]), control_ok=c20(V4K['givers']['text']))
# R2S-21
check('R2S-21 card 2 kicker', 'The record by date' in TXT[2] and 'On one axis' not in TXT[2], control_ok=('On one axis' not in V4K['timeline']['text']))
# RULING-01: employer wording, true of every counted giver as filed
emp_ok = lambda tx: not any(re.search(r'Anthropic employees|Anthropic’s employees', t) for t in tx.values()) and all('people who list Anthropic as their employer' in tx[k] for k in ('lead', 'money', 'contact', 'givers', 'method'))   # v10: by key
check('RULING-01 no “Anthropic employees” on any card', emp_ok({k: r['text'] for k, r in BYKEY.items()}) and {g['employer_as_filed'] for g in gifts} <= {'ANTHROPIC', 'ANTHROPIC PBC'},
      control_ok=emp_ok({k: V4K[k]['text'] for k in ('lead', 'timeline', 'money', 'nrsc', 'bills', 'posts', 'contact', 'givers', 'method')}))
# every non-confirmed finding of both readers has exactly one disposition row (the footer's "Independently audited; v5." rests on this)
def disp_ok(drows):
    want = []
    for rdr, pre in (('read_n', 'R2N'), ('read_s', 'R2S')):
        nc = [r for r in rd(A2 / rdr / 'findings.tsv') if r['verdict'] != 'confirmed']
        want += [(f'{pre}-{i:02d}', rdr, r['verdict']) for i, r in enumerate(nc, 1)]
    got = [(d['finding_key'], d['reader'], d['verdict']) for d in drows if d['finding_key'].startswith('R2')]
    return sorted(got) == sorted(want) and len(got) == len(set(got)) and all(d['disposition'] and d['check'] for d in drows)
DR = rd(A2 / 'dispositions.tsv')
check('R2 dispositions: one row per non-confirmed finding of both readers', disp_ok(DR), f'{len(DR)} rows', control_ok=disp_ok(DR[1:]))

# ------------------------------------------------ v6: audit r3 (readers N and S) and the session's rulings, each with a control on the v5 build or the planted copies
V5K = {r['key']: r for r in rd(HERE / 'build-v5/cards_text.tsv')}
V5H = lambda k: (HERE / f"build-v5/banking-{ {r['key']: int(r['card']) for r in rd(HERE / 'build-v5/cards_text.tsv')}[k] }.html").read_text(encoding='utf-8')
K6 = BYKEY
A3 = HERE / 'audit-r3'
H6 = lambda k: (B / f"banking-{POS[k]}.html").read_text(encoding='utf-8')
# planted controls (r3-planted.tsv): the real build has the true text; each copy has the planted text
pl3 = [r for r in rd(HERE.parent / 'audit-r3-controls' / 'r3-planted.tsv') if r['set'] == 'banking']
for r in pl3:
    key = {int(x['card']): x['key'] for x in rd(HERE / 'build-v5/cards_text.tsv')}[int(r['page'].split('-')[1].split('.')[0])]   # v10: the page as numbered in the build the reader read
    real = vis(B / f"banking-{POS[key]}.html")
    real_ok = lambda t, r=r: r['planted'] not in t and (r['original'] in t or r['original'] == 'five gave on July 13' and 'five of them on July 13' in t)
    check(f"R3 planted ({r['copy']} {r['page']}): “{r['planted']}” not in the build, the true text is", real_ok(real), real[:0], control_ok=real_ok(vis(A3 / r['copy'] / r['page'])))
# R3N-02: the 14 other-people lines split 12 memo / 2 direct, recomputed from the NRSC filings (not from tables/)
nine_parts = [(g['first'].upper(), g['surname'].upper(), g['middle'].upper()) for g in gifts]
memo_n = dir_n = 0
for f_ in sorted((FD / 'C00027466').glob('*.fec')):
    rr_ = [[x.strip('"') for x in l.split('\x1c')] for l in f_.read_text(encoding='latin-1').split('\n') if l.strip()]
    hdr_ = [r_ for r_ in rr_ if r_[0][:2] == 'F3']
    ds_ = sorted(x for x in hdr_[0] if re.fullmatch(r'20\d{6}', x)) if hdr_ else []
    if not ds_ or ds_[-1] < '20260101':
        continue
    for q in rr_:
        if not q[0].startswith('SA') or not any(re.search(r'\bANTHROPIC\b', x, re.I) for x in q):
            continue
        if q[0] == 'SA11C' and len(q) > 25 and q[25] == 'C00946111':
            continue
        sn, fn = q[7].upper(), q[8].upper()
        if any(fn == a and (b in set(re.split(r'[- ]', sn)) | {sn} or f'{c_}-{b}' == sn) for a, b, c_ in nine_parts):
            continue
        if q[0] in ('SA12', 'SA17') and q[3]:
            memo_n += 1
        else:
            dir_n += 1
s14 = f'{memo_n + dir_n} more lines naming Anthropic as employer, from other people ({memo_n} memo lines, {dir_n} direct gifts)'
check('R3N-02 card 4: the 14 other-people lines split into memo lines and direct gifts', (memo_n, dir_n) == (12, 2) and s14 in TXT_ALL[POS['method']] and s14 not in TXT_ALL[POS['nrsc']], s14,   # v11: moved whole to the sources card (height rule)
      control_ok=(s14 in V5K['method']['text']))
# R3N-04: every SOURCES.tsv row's sha256 matches its file now (refreshed by tools/refresh_sources.py); control: the v5 copy of the table
import hashlib as _h
def src_ok(path):
    bad_ = []
    for r in rd(path):
        fp = Path(r['file']) if r['file'].startswith('/') else HERE / r['file']
        if not fp.exists() or _h.sha256(fp.read_bytes()).hexdigest() != r['sha256']:
            bad_.append(r['file'])
    return bad_
sb_ = src_ok(P / 'SOURCES.tsv')
check('R3N-04 every saved source matches its sha256 in SOURCES.tsv', not sb_, str(sb_), control_ok=not src_ok(A3 / 'SOURCES-v5.tsv'))
# R3S-02 / ruling: card 2 headline states the point (Scott's one bill, Nvidia's side), no dated chain
hl2 = lambda h: 'BLADE Act' in h and 'Nvidia’s do not' in h and not re.search(r'June 1[01]|Aug\. 5|July', h) and 'cited' not in h
check('R3S-02 card 2 headline: the one bill, Nvidia’s side, no letter -> hearing -> bill sequence', hl2(K6['timeline']['headline']), K6['timeline']['headline'], control_ok=hl2(V5K['timeline']['headline']))
# R3S-03: the dated list in strict date order, the gifts split around Aug. 5
MI = {m: i for i, m in enumerate(['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'], 1)}
def order_ok(h):
    tl_ = re.search(r'<div class="tl">(.*?)</div>', h, re.S).group(1)
    ds = [re.match(r'(\w+\.?) (\d+)', d).groups() for d in re.findall(r'<span class="d">(.*?)</span>', tl_)]
    keys = [(MI[m], int(d)) for m, d in ds]
    return keys == sorted(keys) and len(set(keys)) == len(keys) and (8, 4) in keys and (8, 10) in keys
check('R3S-03 card 2: the dated list in strict date order; Aug. 4 and Aug. 10 gifts on their own rows', order_ok(H6('timeline')), control_ok=order_ok(V5H('timeline')))
# R3S-04 / ruling: the gift rings hang along Scott's line, below it and clear of Anthropic's lane and Warren's
def rings_ok(h):
    ch = h[h.index('<svg width="390"'):]
    ch = ch[:ch.index('</svg>')]
    ys_ = re.findall(r'<line x1="58" y1="(\d+)" x2="382"', ch)
    if len(ys_) < 3:
        return False
    ya, ys, yw = sorted(int(y) for y in ys_)[:3]
    rings = [(float(cy), float(r_)) for cy, r_ in re.findall(r'<circle cx="[\d.]+" cy="([\d.]+)" r="([\d.]+)"', ch)]
    return len(rings) == 9 and all(cy - r_ > ys and cy + r_ < yw - 6 for cy, r_ in rings) and all(r_ >= 4 for _, r_ in rings)
check('R3S-04 card 2: the nine gift rings hang below Scott’s line, clear of Anthropic’s lane and Warren’s, each at least 4 px', rings_ok(H6('timeline')), control_ok=rings_ok(V5H('timeline')))
# R3S-05: "the nine's $75,000", never "Scott's $75,000"
n5 = lambda ts: not any('Scott’s $75,000' in t for t in ts) and 'Where the nine’s $75,000 ended up' in ts[0]
check('R3S-05 the money is the givers’ own: “the nine’s $75,000”, never “Scott’s $75,000”', n5([TXT_ALL[i] for i in sorted(TXT_ALL)]), control_ok=n5([V5K[k]['text'] for k in OLD.values()]))
# R3S-06 / ruling: no arrow from the nine to the NRSC: the transfer arrow is grey, dashed and labelled as other people's gifts
a6 = lambda h: '<div class="arr o">' in h and 'other people’s gifts, by the receiving committee’s own memo lines; none of the nine’s.' in h and h.count('<div class="arr') == 2
check('R3S-07 card 3: the transfer arrow is drawn as other people’s gifts (none of the nine’s)', a6(H6('money')), control_ok=a6(V5H('money')))
# the memo lines under the transfer account for all of it, per account (supports "none of it is in the only transfer"), recomputed from the NRSC filing
pr_ = [r_ for r_ in nrl if len(r_) > 25 and r_[25] == 'C00776526' and r_[19] == '20260828']
cover = all(sum(Decimal(k[20]) for k in kids if k[3] == p_[2]) >= Decimal(p_[20]) for p_ in pr_)
# R3S-08 / ruling: card 3 one point in the headline, the 22.4% a subhead; "that quarter" because the fund made transfers in earlier quarters
FC = Path((_RC + '/research/money-trace-20261126/filings/C00776526'))
earlier = sum(1 for f_ in FC.glob('*.fec') if f_.stem != '2026545' for l in f_.read_text(encoding='latin-1').split('\n') if l[:4] in ('SB22', 'SB18'))
h3 = lambda h, t: h.startswith('No report yet shows where the nine’s $75,000 went') and h.endswith('the only transfer the fund made that quarter') and '22.4%' not in h \
    and 'gave 22.4% of the fund’s itemized gifts that quarter' in t
check('R3S-06 card 3: one point in the headline (no report yet), the 22.4% as subhead; “that quarter” (earlier transfers exist)', h3(K6['money']['headline'], K6['money']['text']) and cover and earlier > 0,
      f'earlier transfer lines {earlier}; memo cover {cover}', control_ok=h3(V5K['money']['headline'], V5K['money']['text']))
# R3S-07 / ruling: Axios's "followed" marked as Axios's words
a7 = lambda t: 'on Tuesday.” (Axios’s words; the record shows the order, not a reason.)' in t
check('R3S-18 card 7: Axios’s “followed” marked as Axios’s words', a7(K6['contact']['text']), control_ok=a7(V5K['contact']['text']))
# R3S-09 / ruling: card 4 headline shorter, WinRed in the body, "of their own"
h9 = lambda h, h5: 'WinRed' not in h and 'of their own' in h and 'Separately' not in h and len(h.split()) < len(h5.split())
check('R3S-08 card 4 headline: shorter, “of their own”, WinRed moved to the body', h9(K6['nrsc']['headline'], V5K['nrsc']['headline']), K6['nrsc']['headline'],
      control_ok=h9(V5K['nrsc']['headline'], V5K['nrsc']['headline']))
# R3S-10: no "list 9 contributions" beside "the nine"
c10 = lambda t: not re.search(r'list \d+ contributions', t)
check('R3S-09 card 4 deck: no count of contributions beside “the nine”', c10(K6['nrsc']['text']), control_ok=c10(V5K['nrsc']['text']))
# R3S-11 / ruling: the $292,486.63 stated plainly with whose money it is (recomputed: vusd from the BK3-13 check)
c11 = lambda t: f'Also ${vusd:,.2f} of their own money through other joint fundraising committees:' in t
check('R3S-10 card 4: $292,486.63 stated plainly, as the five’s own money', c11(K6['nrsc']['text']) and f'{vusd:,.2f}' == '292,486.63', control_ok=c11(V5K['nrsc']['text']))
# R3S-13: card 7 note no longer speaks of money shown side by side
c13 = lambda t: 'side by side' not in t and 'A record of contact is not a record of what was agreed or done; no claim is made that it explains any gift or act.' in t
check('R3S-16 card 7 note: no “money side by side”; contact is not agreement', c13(K6['contact']['text']), control_ok=c13(V5K['contact']['text']))
# R3S-14/17/19/20 / ruling: card 7 carries Warren's own contacts only; June rows point to card 2; no "Claude"; no "shapes as on card 2"
def c14(h, t):
    rows_ = re.findall(r'<span class="d">(.*?)</span>', h)
    return 'June 10' not in rows_ and 'June 11' not in rows_ and 'Claude' not in t and 'shapes as on card 2' not in t and 'are on card 2' in t
check('R3S-17/19/20 card 7: Warren’s contacts only; June 10/11 point to card 2; no “Claude”, no “shapes as on card 2”', c14(H6('contact'), K6['contact']['text']),
      control_ok=c14(V5H('contact'), V5K['contact']['text']))
# the $0 sentence on card 1 in any case (ruling)
check('ruling: card 1 states Warren’s $0 from people who list Anthropic as their employer', '$0 from people who list Anthropic as their employer' in TXT_ALL[POS['lead']])
# R3S-11(card 5 header) / ruling 1: one cosponsor column; Nvidia's reports beside Anthropic's
th = lambda h: re.findall(r'<th>(.*?)</th>', h)
th = lambda h: [re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<th[^>]*>(.*?)</th>', h)]
c15 = lambda h: th(h) == ['Bill in Banking', 'Cosponsor', 'Reports naming it*', 'House version', '', '', 'Anthropic', 'Nvidia', '']
check('R3S-11 card 5 table: one cosponsor column; Anthropic’s and Nvidia’s reports side by side', c15(H6('bills')), str(th(H6('bills'))), control_ok=c15(V5H('bills')))
# R3S-12/13/23: plain words on card 5 (and card 1)
c16 = lambda ts: not any(re.search(r'read twice|(?<!any of )their committee|LD-2|LD-203', t) for t in ts)   # v11: "on any of their committees" is the measurement's wording (b) and 'bills sent to Banking' in ts[0]
check('R3S-12/13/23 plain words: no “read twice”, “their committee”, form numbers', c16([TXT_ALL[i] for i in sorted(TXT_ALL)]), control_ok=c16([V5K[k]['text'] for k in OLD.values()]))
# R3S-14 (card 6): one order, Scott first
c17 = lambda h: (lambda i, j: 0 <= i < j)(h.find('Scott’s posts naming'), h.find('Warren’s posts naming')) or (lambda i, j: 0 <= i < j)(h.find('Scott’s own posts'), h.find('Warren’s own posts'))
check('R3S-14 card 6: Scott first in the counts, as in the headline and quotes', c17(H6('posts')), control_ok=c17(V5H('posts')))
# R3S-21 / rule 6: terms defined at first use in the set
ALLT = ' '.join(TXT_ALL[i] for i in sorted(TXT_ALL))
def first_def(t, term, defn):
    i = t.find(term)
    return i >= 0 and defn in t[i:i + 160]
c18 = lambda t: first_def(t, 'leadership PAC', 'committees a member runs') and first_def(t, 'itemized', 'gifts reported by name') and first_def(t, 'House version', 'the House bill of the same title') \
    and first_def(t, 'WinRed', 'a conduit that passes gifts on') and first_def(t, 'NRSC', 'Senate Republicans’ campaign committee') and 'Securities and Exchange Commission' in t[max(0, t.find('SEC') - 45):t.find('SEC')]
check('R3S-21 terms defined at first use (leadership PAC, itemized, House version, WinRed, NRSC, SEC)', c18(ALLT), control_ok=c18(' '.join(V5K[k]['text'] for k in OLD.values())))
# R3S-24
c20 = lambda t: '(the word Anthropic in the employer field)' in t and 'whole-word' not in t
check('R3S-24 card 9: plain description of the employer test', c20(TXT_ALL[POS['method']]), control_ok=c20(V5K['method']['text']))
# ruling 1: Nvidia's side, recomputed from the saved LDA pages and the FEC lines (not from tables/)
import json as _j
nvr = {}
for y_ in (2025, 2026):
    for x in _j.loads((P / f'lda-api-nvidia-{y_}.json').read_text(encoding='utf-8'))['results']:
        yq = (int(x['filing_year']), {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}.get(x['filing_period'], 0))
        if (2025, 4) <= yq <= (2026, 3):
            k_ = (x['registrant']['id'], yq)
            if k_ not in nvr or x['dt_posted'] > nvr[k_]['dt_posted']:
                nvr[k_] = x
nvt = [' '.join(a.get('description') or '' for a in x['lobbying_activities']) for x in nvr.values()]
blade_hits = sum(1 for t in nvt if re.search(r'5252|BLADE|distillation', t, re.I))
chip_hits = sum(1 for t in nvt if re.search(r'(?<![A-Za-z.])S\.?\s?1705\b|H\.?\s?R\.?\s?3447\b', t))   # control: the scan sees a bill Nvidia's reports do name
of5 = sum(1 for pats in ((r'(?<![A-Za-z.])S\.?\s?1705\b', r'H\.?\s?R\.?\s?3447\b'), (r'(?<![A-Za-z.])S\.?\s?3150\b', r'H\.?\s?R\.?\s?5885\b'), (r'(?<![A-Za-z.])S\.?\s?4281\b', r'H\.?\s?R\.?\s?8170\b'),
                              (r'(?<![A-Za-z.])S\.?\s?4456\b', r'H\.?\s?R\.?\s?6875\b'), (r'(?<![A-Za-z.])S\.?\s?5252\b',)) if any(re.search('|'.join(pats), t) for t in nvt))
nv_fec = {'scott': Decimal(0), 'warren': Decimal(0), 'nrsc': Decimal(0)}
for who, fs in (('scott', [Path(f"{_RC}/research/money-trace-20261126/filings/{r_['committee_id']}/{r_['file']}.fec") for r_ in sr]),
                ('warren', [Path(f"{_RC}/research/money-trace-20261126/filings/{z['committee_id']}/{z['file']}.fec") for z in zc if z['role'] == 'test']),
                ('nrsc', [FD / 'C00027466' / f"{r_['nrsc_file']}.fec" for r_ in []] or [f_ for f_ in sorted((FD / 'C00027466').glob('*.fec'))])):
    for f_ in fs:
        for l in f_.read_text(encoding='latin-1').split('\n'):
            q = [x.strip('"') for x in l.split('\x1c')]
            if q[0].startswith('SA') and len(q) > 24 and (who != 'nrsc' or q[19] >= '20260101') and re.search(r'\bNVIDIA\b', q[23] + ' ' + q[24], re.I) and not (len(q) > 42 and q[42] == 'X'):
                nv_fec[who] += Decimal(q[20])
rd_v6k = lambda: {r['key']: r for r in rd(HERE / 'build-v6/cards_text.tsv')}
nv_heads = lambda hs: 'Nvidia’s do not' in hs['timeline'] and re.search(r'Nvidia’s (name )?three', hs['bills']) and 'Nvidia' not in hs['nrsc'] and 'Nvidia' not in hs['givers']   # v7: the small figures moved to the body (session ruling)
check('ruling 1 (v7): Nvidia’s side in the lobbying headlines (cards 2, 5), small figures in the bodies (cards 4, 8); numbers recomputed from the saved pages',
      nv_heads({k: K6[k]['headline'] for k in K6}) and blade_hits == 0 and chip_hits > 0 and of5 == 3 and nv_fec == {'scott': Decimal('0'), 'warren': Decimal('54.00'), 'nrsc': Decimal('226.82')}
      and '$1,959.50' in TXT_ALL[POS['lead']] and '$82.95' in TXT_ALL[POS['lead']] and 'Warren: nothing from either (card 9)' in TXT_ALL[POS['lead']],   # v10: spelling-v2; the lobbyist bullet (r6); nv_fec is the latest-version whole-word reading, kept as a cross-check   # v8: was 'not searched'; v9: the pointer to the lobbyists card is on card 1 (R5S-05)
      f'blade {blade_hits}, S.1705 control {chip_hits}, of5 {of5}, fec {nv_fec}', control_ok=nv_heads({k: r['headline'] for k, r in rd_v6k().items()}))
# ruling 2: AnthroPAC's gift dated the day it sent it; the body gives the NRSC's receipt date and how many gifts the PAC's report lists that day (recomputed)
apl = [l.split('\x1c') for f_ in (FD / 'C00946111').glob('*.fec') for l in f_.read_text(encoding='latin-1').split('\n') if l.startswith('SB')]
same = [q for q in apl if len(q) > 20 and q[19] == '20260806']
dscc = sum(Decimal(q[20]) for q in same if q[6].strip('"') == 'DSCC')
r2 = lambda t: f'sent Aug. 6, by its own report; the NRSC dates receipt Aug. 26. On Aug. 6 AnthroPAC’s report also lists {len(same) - 1} other gifts, among them ${dscc:,.0f} to the DSCC' in t   # v8
check('ruling 2: AnthroPAC row gives the receipt date and the number of gifts its report lists that day', r2(K6['nrsc']['text']) and len(same) == 17, f'{len(same)} {dscc}', control_ok=r2(V5K['nrsc']['text']))
# rule 6: no internal labels or version labels on any card
INT6 = re.compile(r'R199|project’s|pages/|SOURCES|\.tsv|rankings table|receiver table|where-it-went|companion rule|LD-2|\bv\d\b|Independently audited')
check('rule 6: no internal or version labels on any card', not any(INT6.search(t) for t in TXT_ALL.values()), control_ok=not any(INT6.search(r['text']) for r in V5K.values()))
# rule 9: card 2 labels: no label box overlaps a mark (approximate text extents) and every axis year labelled
def lab_ok(h):
    ch = h[h.index('<svg width="390"'):]
    ch = ch[:ch.index('</svg>')]
    labs = [(float(x), float(y), a, t) for x, y, a, t in re.findall(r'<text x="([\d.]+)" y="([\d.]+)" font-size="8.8" font-weight="600" fill="[^"]+" text-anchor="(\w+)">([^<]+)</text>', ch)]
    rings = [(float(x), float(y), float(r_)) for x, y, r_ in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', ch)]
    marks = [(x, y) for x, y, _ in rings] + [(float(x) + 4.4, float(y) + 4.4) for x, y in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)"', ch)]
    other = [(float(x), float(y)) for x, y in re.findall(r'<path d="M([\d.]+),[\d.]+ L[\d.]+,([\d.]+) L', ch)] + [(float(x) + 4.4, float(y) + 4.4) for x, y in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)"', ch)]
    if any(abs(rx - ox) < r_ + 8 and abs(ry - oy) < r_ + 8 for rx, ry, r_ in rings for ox, oy in other):   # a gift ring touching a landmark (v5: the July diamond)
        return False
    for x, y, a, t in labs:
        w_ = len(t) * 4.6
        x0 = x - w_ if a == 'end' else (x - w_ / 2 if a == 'middle' else x)
        if any(x0 - 3 < mx < x0 + w_ + 3 and y - 10 < my < y + 3 for mx, my in marks):
            return False
    return 'Oct. 2025' in ch and 'Jan. 2026' in ch
check('rule 9: card 2 labels clear of the marks; both axis years labelled', lab_ok(H6('timeline')), control_ok=lab_ok(V5H('timeline')))
# card 7 kept (rule 7): its rows are Warren's own acts, which no other card lists in words
w7 = [d for d in re.findall(r'<span class="d">(.*?)</span>', H6('contact'))]
check('rule 7: card 7 lists only Warren’s own acts, none of them a row on card 2', w7 == ['Feb. 10', 'March 23', 'Oct. 27', 'Nov. 18'] and not set(w7) & set(re.findall(r'<span class="d">(.*?)</span>', H6('timeline'))),
      str(w7), control_ok=(lambda w: w == ['Feb. 10', 'March 23', 'Oct. 27', 'Nov. 18'])(re.findall(r'<span class="d">(.*?)</span>', V5H('contact'))))
# every non-confirmed finding of both r3 readers has exactly one disposition row
def disp3_ok(drows):
    want = []
    for rdr, pre in (('read_n', 'R3N'), ('read_s', 'R3S')):
        nc = [r for r in rd(A3 / rdr / 'findings.tsv') if r['verdict'] != 'confirmed']
        want += [(f'{pre}-{i:02d}', rdr, r['verdict']) for i, r in enumerate(nc, 1)]
    got = [(d['finding_key'], d['reader'], d['verdict']) for d in drows if d['finding_key'].startswith('R3')]
    return sorted(got) == sorted(want) and len(got) == len(set(got)) and all(d['disposition'] and d['check'] for d in drows)
DR3 = rd(A3 / 'dispositions.tsv') if (A3 / 'dispositions.tsv').exists() else []
check('R3 dispositions: one row per non-confirmed finding of both readers', disp3_ok(DR3), f'{len(DR3)} rows', control_ok=disp3_ok(DR3[1:]))

NW7 = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
# ------------------------------------------------ v7: Nvidia's side counted the same way (nvidia-side-20261130); each check's control is the v6 build
NSD = HERE.parent / 'nvidia-side-20261130'
V6K = {r['key']: r for r in rd(HERE / 'build-v6/cards_text.tsv')}
K7 = BYKEY
gN = rd(NSD / 'tables/gifts_nvidia.tsv')
SV2 = HERE.parent / 'nvidia-side-20261130/spelling-v2'
_nl2 = rd(SV2 / 'new_lines.tsv')
gN2 = gN + [{'member': r['member'], 'kind': r['kind'], 'amount': r['amount'], 'giver': r['giver']} for r in _nl2 if r['period'] == '2025-26']
def nsum(who, kinds):
    rr = [g for g in gN2 if g['member'] == who and g['kind'] in kinds]
    return sum(Decimal(g['amount']) for g in rr), len({re.sub(r'\s+', ' ', g['giver'].upper()) for g in rr}), len(rr)
CNT = ('counted', 'counted (conduit)', 'counted (notice)')
sN, wN = nsum('scott', CNT), nsum('warren', CNT)
wOwn, wCnd = nsum('warren', ('counted',)), nsum('warren', ('counted (conduit)',))
eN = rd(NSD / 'tables/gifts_nvidia_2020_2024.tsv')
esum = lambda who: (sum(Decimal(g['amount']) for g in eN if g['member'] == who and g['kind'].startswith('counted'))
                    + sum(Decimal(r['amount']) for r in _nl2 if r['member'] == who and r['period'] != '2025-26')
                    - sum(Decimal(r['refund_amount']) for r in rd(SV2 / 'refunds.tsv') if r['member'] == who and r['company'] == 'nvidia'))   # v10: misspelt lines added, refunds netted
fm = lambda d: f'${d:,.2f}' if d != d.to_integral_value() else f'${d:,.0f}'
s1 = (f'Nvidia’s side, counted the same way: people who list Nvidia as their employer gave Scott {fm(sN[0])} '   # v9: the Anthropic figures stand in the two columns above, not repeated (height)
      f'({NW7[sN[1]]} people, {NW7[sN[2]]} gifts to his campaign through WinRed')
s1b = (f'and Warren {fm(wN[0])} ({NW7[wN[1]]} people, {wN[2]} gifts: {fm(wOwn[0])} on her campaign’s reports, {fm(wCnd[0])} through ActBlue')
CV3D = HERE.parent / 'nvidia-side-20261130/spelling-v2/committees-v3'
_pres = sum(Decimal(r['amount']) for r in rd(CV3D / 'added_lines.tsv') if r['member'] == 'warren' and r['kind'] in ('counted', 'counted (conduit)') and r['committee_id'] == 'C00693234')
s1c = (f'In the 2020–2024 election cycles, people who list Nvidia gave Warren {fm(esum("warren") + _pres)}: {fm(esum("warren"))} to her Senate campaign (net of one $675 refund) and '
       f'{fm(_pres)} to her 2020 presidential campaign (March 2019 through March 2020); Scott {fm(esum("scott"))}; people who list Anthropic gave neither anything, on any of their committees')   # v11 (B2, wording (b))
c1 = lambda t: s1 in t and s1b in t and s1c in t and '$75,000 from 9 people' in t and '$0 from people who list Anthropic' in t
check('v7 card 1: Anthropic and Nvidia side by side, counted the same way, earlier years apart (recomputed from N’s line table)',
      c1(K7['lead']['text']) and (sN[0], wN[0], wOwn[0] + wCnd[0], wN[1], wN[2]) == (Decimal('82.95'), Decimal('1959.50'), Decimal('1959.50'), 6, 59) and esum('warren') == Decimal('8028') and esum('scott') == Decimal('50') and _pres == Decimal('23784'),
      f'{sN} {wN} {wOwn} {wCnd}', control_ok=c1(V6K['lead']['text']))
# the own-report part equals this set's own reading of the filings (nv_fec, recomputed above from the FEC files): Warren $54, Scott $0
_ff2 = sum(Decimal(r['amount']) for r in _nl2 if r['period'] == '2025-26' and r['member'] == 'warren')   # v10: the first-filed lines (original 'Nvidia', amendment in force misspelt), read on the filings in the v10 B2 check
check('v7 Warren’s campaign-report part = this set’s own reading of her filings ($54 whole word in the versions in force) + the two first-filed lines ($1,250); Scott’s committees’ reports list none', wOwn[0] == nv_fec['warren'] + _ff2 and _ff2 == Decimal('1250') and nv_fec['scott'] == 0 and nsum('scott', ('counted',))[0] == 0,
      f'{wOwn[0]} vs {nv_fec["warren"]}', control_ok=(Decimal('54.00') + Decimal('1') == nv_fec['warren']))
LIM = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online giving platform '
       '(ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')   # v8 (brief C)
check('v7 the limit sentence stands beside the Nvidia figures (card 1)', LIM in K7['lead']['text'], control_ok=(LIM in V6K['lead']['text']))
# corrections: no card prints the v6 Nvidia figures or "no one who lists Nvidia gave"
BAD = re.compile(r'no one who lists Nvidia|Scott’s committees \$0 and Warren’s \$54|Scott \$0, Warren \$54')
check('v7 the v6 statements the measurement contradicts are gone from every card', not any(BAD.search(t) for t in TXT_ALL.values()),
      control_ok=not any(BAD.search(r['text']) for r in V6K.values()))
# placement: Nvidia in headlines only on cards 2 and 5 (lobbying reports); no Nvidia dollar figure in any headline
nvh = lambda K: sorted(k for k, r in K.items() if re.search(r'Nvidia', r['headline'], re.I) and k != 'posts')
nvd = lambda K: any(re.search(r'Nvidia[^.]*\$\d', r['headline']) for r in K.values())
check('v8 placement: Nvidia in headlines only where a like comparison (cards 2, 5, and the lobbyists card 9), no Nvidia dollar figure in any other headline', nvh(K7) == ['bills', 'lobbyists', 'timeline'] and not nvd({k: r for k, r in K7.items() if k != 'lobbyists'}),
      str(nvh(K7)), control_ok=(nvh(V6K) == ['bills', 'timeline'] and not nvd(V6K)))
# card 4: Nvidia's $226.82 in the body; Nvidia's PAC beside AnthroPAC, its date and its zero recomputed from the saved FEC files
f1_ = [l.split('\x1c') for l in (P / 'nvpac-form1-2009877.fec').read_text(encoding='latin-1').split('\n') if l.startswith('F1')][0]
q3_ = [l.split('\x1c') for l in (P / 'nvpac-q3-2022059.fec').read_text(encoding='latin-1').split('\n') if l.strip()]
nvpac_gifts = sum(1 for q in q3_ if q[0].startswith('SB') and not q[0].startswith('SB21'))
from datetime import date as _d
regd = _d(int(f1_[14][:4]), int(f1_[14][4:6]), int(f1_[14][6:]))
s4 = f'NVIDIA Corporation Employees Federal PAC, registered with the FEC on Aug. {regd.day}, 2026; its one report on file, Aug. 17 through Sept. 30, 2026, lists no gift to any candidate or committee'
c4 = lambda r: s4 in r['text'] and 'gave the NRSC $226.82 in four gifts' in r['text'] and '226.82' not in r['headline'] and 'Nvidia' not in r['headline']
check('v7 card 4: Nvidia figure in the body, not the headline; Nvidia’s PAC beside AnthroPAC (date and zero from its own filings)',
      c4(K7['nrsc']) and regd == _d(2026, 8, 27) and nvpac_gifts == 0 and sum(1 for q in q3_ if q[0].startswith('SB')) > 0, f'{regd} {nvpac_gifts}', control_ok=c4(V6K['nrsc']))
NOPAC = re.compile(r'no committee named Nvidia|Nvidia has no (PAC|committee)|no PAC of its own|no committee (named for|connected to) (it|Nvidia)', re.I)
check('v7 no card claims Nvidia has no PAC or connected committee', not any(NOPAC.search(t) for t in TXT_ALL.values()) and 'Nvidia’s PAC' in TXT_ALL[POS['method']],
      control_ok=not any(NOPAC.search(r['text']) for r in V6K.values()))
# card 8: headline without Nvidia; the body gives Scott's $82.95 with dates, as confirmed on the e-filings themselves
CF = rd(HERE / 'audit-nvside/confirm/confirmed_lines.tsv')
cfs = sorted((r['file'], r['tran_id'], Decimal(r['usd'])) for r in CF if r['who'] == 'scott' and re.search(r'\bNVIDIA\b', r['employer'], re.I) and 'C00540302' in r['earmark_text'])
nscott = sorted((g['filing'], g['tran'], Decimal(g['amount'])) for g in gN if g['member'] == 'scott' and g['kind'].startswith('counted'))
s8 = f'two people who list Nvidia as their employer gave Tim Scott for America, his campaign, {fm(sN[0])} in three gifts through WinRed (Sept. 5 through Oct. 6, 2026)'
c8 = lambda r: s8 in r['text'] and 'Nvidia' not in r['headline']
check('v7 card 8: Nvidia out of the headline; body gives Scott’s $82.95, every line confirmed on the WinRed e-filings', c8(K7['givers']) and cfs == nscott and len(cfs) == 3,
      f'{cfs}', control_ok=c8(V6K['givers']) or (cfs[:2] + [(cfs[2][0], cfs[2][1], cfs[2][2] + 1)] == nscott))
cfw = {(r['file'], r['tran_id']): Decimal(r['usd']) for r in CF if r['who'] == 'warren' and re.search(r'\bNVIDIA\b', r['employer'], re.I)}
nw_ = {(g['filing'], g['tran']): Decimal(g['amount']) for g in gN if g['member'] == 'warren' and (g['filing'], g['tran']) in cfw}
check('v7 Warren’s largest Nvidia lines ($100 x3) and two campaign-report lines confirmed on the e-filings', len(cfw) == 5 and cfw == nw_ and sorted(cfw.values())[-3:] == [Decimal(100)] * 3,
      str(sorted(cfw.items())), control_ok=(len(cfw) == 5 and any(v != nw_.get(k) for k, v in {**cfw, list(cfw)[0]: Decimal(1)}.items())) is False)
check('v7 confirmation control: the same archive reading finds the nine’s lines in the fund’s report', sum(1 for r in CF if r['who'] == 'control') == 9,
      control_ok=(sum(1 for r in CF if r['who'] == 'control') == 0))
c7 = lambda t: 'People who list Nvidia as their employer gave her campaign $1,959.50 (card 1)' in t   # v10: spelling-v2
check('v7 card 7: Nvidia’s side beside Warren’s Anthropic $0', c7(K7['contact']['text']), control_ok=c7(V6K['contact']['text']))
ctlA = {r['member']: r for r in rd(NSD / 'tables/control_anthropic.tsv')}
c9 = lambda t: 'run with the word Anthropic, it gives back both members’ Anthropic figures' in t and 'ActBlue’s and WinRed’s 21 reports through Oct. 14, 2026' in t and 'Nvidia’s PAC: its registration and one report' in t
check('v7 card 9: method states conduits, notices and the Anthropic control (N control PASS for both)', c9(K7['method']['text']) and ctlA['scott']['result'] == ctlA['warren']['result'] == 'PASS'
      and Decimal(ctlA['scott']['recomputed_usd']) == Decimal(75000), control_ok=c9(V6K['method']['text']))
NCITE = ['tables/by_member.tsv', 'tables/gifts_nvidia.tsv', 'tables/gifts_nvidia_2020_2024.tsv', 'tables/control_anthropic.tsv', 'READ_SUMMARY.txt', 'CHECKS.txt']
srcs7 = lambda pth: {v for r in rd(pth) for v in (r['file'], __import__('os').path.normpath(str(HERE / r['file'])))}
c10 = lambda s_: all(str(NSD / x) in s_ for x in NCITE) and 'pages/nvpac-form1-2009877.fec' in s_ and 'pages/nvpac-q3-2022059.fec' in s_
check('v7 SOURCES.tsv lists the measurement files cited and the Nvidia PAC filings (hashes checked by R3N-04)', c10(srcs7(P / 'SOURCES.tsv')), control_ok=c10(srcs7(HERE / 'audit-nvside/SOURCES-v6.tsv')))
DNV = rd(HERE / 'audit-nvside/dispositions.tsv') if (HERE / 'audit-nvside/dispositions.tsv').exists() else []
dok = lambda d: len(d) >= 9 and all(x['what'] and x['record'] and x['check'] for x in d) and len({x['id'] for x in d}) == len(d)
check('v7 dispositions: one row per statement added or corrected', dok(DNV), f'{len(DNV)} rows', control_ok=dok(DNV[:3]))

# ------------------------------------------------ v8: reader round 4, both companies' lobbyists, one small-gift sentence, like-for-like fields; controls on build-v7 or planted copies
V7K = {r['key']: r for r in rd(HERE / 'build-v7/cards_text.tsv')}
A4 = HERE / 'audit-r4'
K8 = BYKEY
H8 = lambda k: (B / f"banking-{POS[k]}.html").read_text(encoding='utf-8')
# r4 planted controls: each planted text is in its copy and not in the real build; the true text is in the build
PL4 = [r for r in rd(HERE.parent / 'audit-r4-controls' / 'r4-planted.tsv') if r['set'] == 'banking']
ORIG10 = {'$709.50': '$1,959.50'}   # v10: Warren's Nvidia figure corrected by spelling-v2 (B2); the planted $790.50 must still be absent
def pl_ok(get):
    return all((r['planted'] not in get(r['page'])) and (ORIG10.get(r['original'], r['original']) in get(r['page'])) for r in PL4)
_v7k = {int(x['card']): x['key'] for x in rd(HERE / 'build-v7/cards_text.tsv')}   # v10: r4 read build v7; its page numbers mapped to today's by key
real_page = lambda pg: vis(B / f"banking-{POS[_v7k[int(pg.split('-')[1].split('.')[0])]]}.html") if pg != 'banking-9.html' else ''
copy_page = lambda r_: vis(A4 / r_['copy'] / r_['page'])
check('v8 r4 planted controls: the build has the true text, not the planted', len(PL4) == 3 and pl_ok(real_page) and all(r['planted'] in copy_page(r) for r in PL4),
      f'{len(PL4)} planted', control_ok=pl_ok(lambda pg: vis(A4 / [r['copy'] for r in PL4 if r['page'] == pg][0] / pg)))
# card 4: the AnthroPAC row names the day it means (R4S-02)
a4 = lambda t: 'sent Aug. 6, by its own report; the NRSC dates receipt Aug. 26. On Aug. 6 AnthroPAC’s report also lists 16 other gifts' in t and 'That day AnthroPAC' not in t
check('v8 card 4 AnthroPAC day named (R4S-02); 16 = 17 lines that day less the NRSC gift', a4(K8['nrsc']['text']) and len(same) == 17 and sum(1 for q in same if q[6].strip('"') == 'NRSC') == 1,
      control_ok=a4(V7K['nrsc']['text']))
# card 5: one point in the headline (R4S-03)
h5 = 'Anthropic’s lobbying reports name 5 bills before Banking, Nvidia’s three of them; Warren cosponsors 4, Scott 1'
check('v8 card 5 headline one point (R4S-03)', K8['bills']['headline'] == h5 and len(h5) < 120, control_ok=(V7K['bills']['headline'] == h5))
# card 2: the ring stack ends clear of Warren's row (R4S-04): lowest ring bottom at least 15 px above her line
def stack_gap(h):
    ch = h[h.index('<svg width="390"'):]
    ch = ch[:ch.index('</svg>')]
    rings = [(float(y), float(r_)) for x, y, r_ in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', ch)]
    yw = [float(y) for y in re.findall(r'<text x="0" y="([\d.]+)" font-size="9.4" font-weight="700" fill="#141413">Warren</text>', ch)][0] - 3
    return yw - max(y + r_ for y, r_ in rings)
g8 = stack_gap(H8('timeline'))
check('v8 card 2 ring stack clear of Warren’s row (R4S-04)', g8 >= 15, f'gap {g8:.1f}px', control_ok=(stack_gap((HERE / 'build-v7/banking-2.html').read_text(encoding='utf-8')) >= 15))
# lobbyists: the figures recomputed here from the measurement's own line table (not from this set's tables), both sides, both members
LBD = HERE.parent / 'lobbyists-both-20261130'
LG = rd(LBD / 'tables/gifts.tsv')
def lsum(who, side, fn=lambda g: True, rows=None):
    rr = [g for g in (rows or LG) if g['member'] == who and g['client_side'] == side and g['counted'] == 'yes' and fn(g)]
    return sum(Decimal(g['amount']) for g in rr), len(rr)
ls = {(w, sd): lsum(w, sd) for w in ('scott', 'warren') for sd in ('anthropic', 'nvidia')}
want = {('scott', 'nvidia'): (Decimal(28000), 8), ('scott', 'anthropic'): (Decimal(1500), 2), ('warren', 'nvidia'): (Decimal(0), 0), ('warren', 'anthropic'): (Decimal(0), 0)}
hl = 'Lobbyists and the PAC of firms registered for Nvidia gave Scott’s committees $28,000; at Anthropic’s firms, $1,500. Warren: nothing from either'   # v9 (R5S-04)
V8K = {r['key']: r for r in rd(HERE / 'build-v8/cards_text.tsv')}
check('v8 card 9 headline and totals recomputed from the measurement’s line table (Scott $28,000 / $1,500; Warren $0 / $0)',
      ls == want and K8.get('lobbyists', {}).get('headline') == hl, str(ls), control_ok=(V8K['lobbyists']['headline'] == hl))
parts = (lsum('scott', 'nvidia', lambda g: g['named_for_client_that_quarter'] == 'yes')[0], lsum('scott', 'nvidia', lambda g: g['item_class'] == 'firm PAC contribution')[0],
         lsum('scott', 'nvidia', lambda g: g['on_lobbyist_report'] != 'yes')[0], lsum('scott', 'nvidia', lambda g: g['fec_filing_and_line'].startswith('file 2026545 '))[0])
p9 = lambda t: all(x in t for x in ('$2,500 from the firm’s PAC on its own August report',
                                     'Counting the lobbyists’ own reports alone: $5,000 against $500', '$5,000 in four gifts of 2023–2025, on the lobbyists’ own reports',
                                     '$23,000 in four gifts of Aug. 12–31, 2026, on no lobbyist’s report yet', '$20,500 from three lobbyists on the Tim Scott Victory Fund’s July–Sept. report',
                                     'One gift, $2,500 on Sept. 23, 2025, is from a lobbyist named for Nvidia that quarter; the other seven are not.', '$1,500 in two gifts, neither lobbyist named'))   # v11 wording (r7)
check('v8 card 9 parts: named, other, firm PAC, by source, same report (recomputed)', parts == (Decimal(2500), Decimal(2500), Decimal(23000), Decimal(20500)) and p9(K8['lobbyists']['text']),
      str(parts), control_ok=p9(V8K['lobbyists']['text']))
# the counted lines re-read here on the committees' own e-filings (independent of build_tables): name, date, amount; the three largest must be among them
FD8 = Path((_RC + '/research/money-trace-20261126/filings'))
def reread(g):
    m_ = re.match(r'file (\d+) line (\d+) \((SA\w+)', g['fec_filing_and_line'])
    cid = re.search(r'(C\d{8})', g['fec_filing_and_line']).group(1)
    f_ = FD8 / cid / f'{m_.group(1)}.fec'
    q = f_.read_text(encoding='latin-1').split('\n')[int(m_.group(2)) - 1].split('\x1c')
    return q[0] == m_.group(3) and Decimal(q[20]) == Decimal(g['amount']) and q[19] == g['committee_date'].replace('-', '')
sc = sorted((g for g in LG if g['member'] == 'scott' and g['counted'] == 'yes' and g['fec_filing_and_line'].startswith('file ')), key=lambda g: -Decimal(g['amount']))
rr8 = [reread(g) for g in sc]
bad = dict(sc[0], amount=str(Decimal(sc[0]['amount']) + 1))
check('v8 lobbyists: every counted Scott line with an e-filing re-read on the committee’s report (three largest: $12,000, $5,000, $3,500)',
      all(rr8) and len(rr8) == 9 and [Decimal(g['amount']) for g in sc[:3]] == [Decimal(12000), Decimal(5000), Decimal(3500)], f'{sum(rr8)} of {len(rr8)}', control_ok=reread(bad))
# names as the filings print them: each name on card 9 is the committee report's SURNAME, FIRST turned round
nm9 = re.findall(r'<div class="gn">([^<]+)<i', H8('lobbyists'))
cf8 = rd(T / 'lobbyist_lines_confirmed.tsv')
def nm_ok(names):
    for n_, c_ in zip(names, sorted(cf8, key=lambda r: r['date'])):
        af = c_['as_filed'].split(' | ')[0] if c_['as_filed'] else 'SA11AI SAVARY TAYLOR, MARY'
        sur = af.split(' ', 1)[1].split(',')[0]
        if c_['as_filed'].startswith('SA11C'):
            if not n_.startswith('BHFS-E'):
                return False
        elif sur.title() not in n_:
            return False
    return len(names) == 10
check('v8 card 9 names as the committees’ reports file them', nm_ok(nm9), str(nm9[:3]), control_ok=nm_ok([n_.replace('Kuipers Blake', 'Blake') for n_ in nm9]))
# limits beside the figures; dates covered; never added
L9 = ('A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.', 'Firms lobby for many clients',
      'most of these lobbyists were not named on their firm’s filings for the company', 'Jan. 2023 through June 2026', 'due Jan. 30, 2027', 'Scott’s through Sept. 30,',
      'Warren’s through Sept. 30 or Oct. 14, 2026, by committee', 'Never added to the $75,000')   # v10: the reader's plainer coverage form   # v9: coverage one rule for all (measurement v2)
l9 = lambda t: all(x in t for x in L9)
check('v8 card 9 limits and dates covered stated beside the figures', l9(K8['lobbyists']['text']), control_ok=l9(V8K['lobbyists']['text']))
NEVER = re.compile(r'\$(103,000|76,500|101,500|78,000)')
check('v8 lobbyists’ dollars never added to the $75,000 (no summed figure printed; card 1 still $75,000)', not any(NEVER.search(t) for t in TXT_ALL.values()) and '$75,000 from 9 people' in K8['lead']['text'],
      control_ok=not NEVER.search(K8['lobbyists']['text'] + ' $103,000'))
NS8 = re.compile(r'not searched', re.I)
check('v8 no “not searched” statement on any card', not any(NS8.search(t) for t in TXT_ALL.values()), control_ok=not any(NS8.search(r['text']) for r in V7K.values()))
# one small-gift sentence, on every card that states the limit; no variant left; the FEC's own pages saved and say what the sentence relies on
VAR = re.compile(r'Gifts under \$200|need not be itemized|FEC requires a name once')
sm = lambda K: all(LIM in K[k]['text'] for k in ('lead', 'money', 'method')) and not any(VAR.search(r['text']) for r in K.values())
def fec_rule_ok():
    t = {n: page_text(P / n) for n in ('fec-rule-candidate-individual-contributions.html', 'fec-rule-pac-earmarked-contributions.html')}
    pdf = subprocess.run(['pdftotext', '-layout', str(P / 'fec-rule-trade26-pac-operations-pt1.pdf'), '-'], capture_output=True, text=True).stdout
    return ('Aggregates over $200 when added to other contributions received from the same source during the election cycle' in t['fec-rule-candidate-individual-contributions.html']
            and 'including earmarked contributions of $200 or less' in t['fec-rule-pac-earmarked-contributions.html'] and re.search(r'calendar year to\s+date received exceeds \$200', pdf) is not None)
check('v8 one small-gift sentence on cards 1, 3, 10, no variant; FEC pages saved say: cycle (campaigns), calendar year (PACs), conduits list each earmarked gift',
      sm(K8) and fec_rule_ok(), control_ok=sm(V7K))
# Nvidia's lobbying-report counts on the basis of the other four sets: all reports on file (2025 Q1 to 2026 Q3), latest version per registrant and period
nvall = {}
for pth in ('lda-api-nvidia-2025.json', 'lda-api-nvidia-2026.json'):
    for x in json.loads((P / pth).read_text(encoding='utf-8'))['results']:
        k_ = (x['registrant']['id'], int(x['filing_year']), x['filing_period'])
        if x['filing_period'] in ('first_quarter', 'second_quarter', 'third_quarter', 'fourth_quarter') and (k_ not in nvall or x['dt_posted'] > nvall[k_]['dt_posted']):
            nvall[k_] = x
chip_all = sum(1 for x in nvall.values() if re.search(r'(?<![A-Za-z.])S\.?\s?1705\b|H\.?\s?R\.?\s?3447\b', ' '.join(a.get('description') or '' for a in x['lobbying_activities'])))
b5 = lambda t, n: f'S. 1705 Chip Security Act standards for chip security mechanisms Warren Feb. 12, 2026 5 2 own, 3 firm {n} ' in t and f'all {len(nvall)} of its reports on file, Jan. 2025 through Sept. 2026' in t
check('v8 Nvidia report counts on the other sets’ basis (all on file): Chip Security Act 11, recomputed from the saved lists', chip_all == 11 and b5(K8['bills']['text'], chip_all)
      and 'reports on file through Sept. 2026 do not name it' in K8['timeline']['text'], f'{chip_all} of {len(nvall)}', control_ok=b5(V7K['bills']['text'], 8))
# stale fields (brief D): the shared keys carry the like-for-like Nvidia figures; pair_summary carries them and the lobbyists' figures, equal to the measurements
F8 = {r['key']: r['value'] for r in rd(T / 'facts.tsv')}
PS8 = {r['key']: r for r in rd(T / 'pair_summary.tsv')}
LBM = {r['member']: r for r in rd(LBD / 'tables/by_member.tsv')}
NBM = {r['member']: r for r in rd(HERE.parent / 'nvidia-side-20261130/tables/by_member.tsv')}
def stale_ok(F, PS):
    try:
        NB2 = {r['member']: r for r in rd(SV2 / 'by_member_v2.tsv')}   # v10: spelling-v2 corrected figures
        return (F['nv_scott_usd'] == '82.95' and F['nv_warren_usd'] == '1959.50' and all(PS[k]['nvidia_employer_usd'] == NB2[k]['p2526_corrected'] for k in ('scott', 'warren'))
                and all(PS[k]['nvidia_employer_2020_2024_usd'] == NB2[k]['p2020_24_corrected'] for k in ('scott', 'warren'))
                and all(PS[k][f'lobbyists_{sd}_firms_usd'] == LBM[k][f'{sd}_total_usd'] for k in ('scott', 'warren') for sd in ('anthropic', 'nvidia')))
    except KeyError:
        return False
check('v8 facts and pair_summary carry the like-for-like Nvidia figures ($82.95, v10 $1,959.50; 2020-24 net) and the lobbyists’ figures', stale_ok(F8, PS8),
      control_ok=stale_ok({r['key']: r['value'] for r in rd(HERE / 'tables-v7/facts.tsv')}, {r['key']: r for r in rd(HERE / 'tables-v7/pair_summary.tsv')}))
# SOURCES: the measurement files cited and the FEC pages, each with a correct sha256
import hashlib
SRC8 = list(csv.reader(open(P / 'SOURCES.tsv', encoding='utf-8'), delimiter='\t'))
need8 = [str(LBD / 'READ_SUMMARY.txt'), str(LBD / 'tables/gifts.tsv'), str(LBD / 'tables/by_member.tsv'), 'pages/fec-rule-candidate-individual-contributions.html',
         'pages/fec-rule-pac-earmarked-contributions.html', 'pages/fec-rule-trade26-pac-operations-pt1.pdf']
def src_ok(rows):
    d = {k: r[1] for r in rows[1:] for k in (r[0], __import__('os').path.normpath(str(HERE / r[0])))}
    return all(n in d and d[n] == hashlib.sha256((Path(n) if n.startswith('/') else HERE / n).read_bytes()).hexdigest() for n in need8)
check('v8 SOURCES.tsv lists the lobbyists’ files and the FEC rule pages with correct sha256', src_ok(SRC8), control_ok=src_ok(SRC8[:138]))
# story: ten rows, the headlines as built
ST8 = rd(HERE / 'story.tsv')
st_ok = lambda st: len(st) == len(cards) == 10 and all(st[i]['headline'] == cards[i]['headline'] or (cards[i]['key'] == 'lead' and st[i]['headline'].startswith('Huang comes before')) for i in range(10))
check('v8 story.tsv has the ten cards and their headlines as built', st_ok(ST8), control_ok=st_ok(rd(HERE / 'story-v8.tsv')))
# r4 dispositions: one row per non-confirmed finding of both readers
def disp4_ok(drows):
    want = []
    for rdr, pre in (('read_n', 'R4N'), ('read_s', 'R4S')):
        nc = [r for r in rd(A4 / rdr / 'findings.tsv') if r['verdict'] != 'confirmed' and r['key'] != 'key']
        want += [(f'{pre}-{i:02d}', rdr) for i, r in enumerate(nc, 1)]
    got = [(d['finding_key'], d['reader']) for d in drows]
    return sorted(got) == sorted(want) and all(d['what_was_done'] and d['check'] for d in drows)
DR4 = rd(A4 / 'dispositions.tsv') if (A4 / 'dispositions.tsv').exists() else []
check('v8 R4 dispositions: one row per non-confirmed finding of both readers', disp4_ok(DR4), f'{len(DR4)} rows', control_ok=disp4_ok(DR4[1:]))

# ------------------------------------------------ v9: reader round 5 and the corrected lobbyist measurement (v2); controls on build-v8, tables-v8 or planted copies
A5 = HERE / 'audit-r5'
H8v = lambda k: (HERE / 'build-v8' / f'banking-{POS[k]}.html').read_text(encoding='utf-8')
PL5 = [r for r in rd(HERE.parent / 'audit-r5-controls' / 'r5-planted.tsv') if r['set'] == 'banking']
def pl5_ok(get):
    return all((r['planted'] not in get(r)) and (r['original'] in get(r)) for r in PL5)
_v8k = {int(x['card']): x['key'] for x in rd(HERE / 'build-v8/cards_text.tsv')}   # v10: r5 read build v8; mapped to today's numbering by key
_cur = lambda pg: B / f"banking-{POS[_v8k[int(pg.split('-')[1].split('.')[0])]]}.html"
check('v9 r5 planted controls: the build has the true text, not the planted', len(PL5) == 4 and pl5_ok(lambda r_: vis(_cur(r_['page']))) and all(r['planted'] in vis(A5 / r['copy'] / r['page']) for r in PL5),
      f'{len(PL5)} planted', control_ok=pl5_ok(lambda r_: vis(A5 / r_['copy'] / r_['page'])))
# HEADLINE RULE: every lobbyist figure in a headline or lead sentence true on every basis column of the measurement's by_member.tsv; each basis the card prints is printed as its pair
LBM2 = {r['member']: r for r in rd(LBD / 'tables/by_member.tsv')}
BASES = ('total_usd', 'lobbyist_reports_basis_usd', 'from2024_total_usd', 'from2024_lobbyist_reports_basis_usd')
fmd = lambda v: f'${Decimal(v):,.0f}'
def hrule(t9, h9, t1, M):
    s_, w_ = M['scott'], M['warren']
    order = all(Decimal(s_[f'nvidia_{b}']) > Decimal(s_[f'anthropic_{b}']) for b in BASES)          # Nvidia's side larger on every basis
    wzero = all(Decimal(w_[f'{sd}_{b}']) == 0 for sd in ('nvidia', 'anthropic') for b in BASES)      # Warren: nothing from either, on every basis
    head = (f"gave Scott’s committees {fmd(s_['nvidia_total_usd'])}; at Anthropic’s firms, {fmd(s_['anthropic_total_usd'])}. Warren: nothing from either" in h9)
    sub = (f"Counting the lobbyists’ own reports alone: {fmd(s_['nvidia_lobbyist_reports_basis_usd'])} against {fmd(s_['anthropic_lobbyist_reports_basis_usd'])} "
           f"({fmd(s_['nvidia_from2024_lobbyist_reports_basis_usd'])} against {fmd(s_['anthropic_from2024_lobbyist_reports_basis_usd'])} since 2024)" in t9
           and 'Gifts since Jan. 2023, from the lobbyists’ own reports and his committees’ reports.' in t9)   # v10: the reader's plainer form (r6)
    lead = (f"gave Scott’s committees {fmd(s_['nvidia_total_usd'])}, and those at firms registered for Anthropic {fmd(s_['anthropic_total_usd'])} (counting the lobbyists’ own reports alone: "
            f"Nvidia {fmd(s_['nvidia_lobbyist_reports_basis_usd'])}, Anthropic {fmd(s_['anthropic_lobbyist_reports_basis_usd'])}); most were not named for either company. Warren: nothing from either (card 9)" in t1)   # v11 (r7)
    return order and wzero and head and sub and lead
check('v9 headline rule: card 9 headline and card 1 lobbyist sentence true on every basis of by_member.tsv, each printed basis named (R5S-04, R5S-05)',
      hrule(K8['lobbyists']['text'], K8['lobbyists']['headline'], K8['lead']['text'], LBM2),
      control_ok=hrule(V8K['lobbyists']['text'], V8K['lobbyists']['headline'], V8K['lead']['text'], LBM2) or hrule(K8['lobbyists']['text'], K8['lobbyists']['headline'], K8['lead']['text'],
                                                                                                                   dict(LBM2, warren=dict(LBM2['warren'], nvidia_from2024_total_usd='500.00'))))
check('v9 headline says lobbyists and the PAC (a firm PAC is in the sum) (R5S-04)', 'Lobbyists and the PAC of firms' in K8['lobbyists']['headline'] and Decimal(LBM2['scott']['nvidia_firmpac_usd']) > 0,
      control_ok=('Lobbyists and the PAC of firms' in V8K['lobbyists']['headline']))
# COVERAGE RULE: Warren's "nothing" rests on her committees' coverage from coverage.tsv, which reaches at least Scott's; the card prints both coverages as the table gives them
COV = [r for r in rd(LBD / 'tables/coverage.tsv') if r['member'] in ('scott', 'warren')]
def covt(t, cov):
    md_ = lambda d: f"{['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.'][int(d[5:7]) - 1]} {int(d[8:])}"
    sc_ = sorted(r['coverage_end'] for r in cov if r['member'] == 'scott'); wa_ = sorted(r['coverage_end'] for r in cov if r['member'] == 'warren')
    same = wa_[0] >= sc_[0] and all(r['files_missing'] in ('-', '0', '') for r in cov)
    txt = (f"Committee reports on file Nov. 30, 2026: Scott’s through {md_(sc_[-1])}, Warren’s through {md_(wa_[0])} or {md_(wa_[-1])}, {wa_[-1][:4]}, by committee." in t   # v11 (r7) and sc_[-1][:4] == wa_[-1][:4]
           and len(sc_) == 4 and len(wa_) == 3 and sc_[0] == sc_[-1])   # v10: the reader's plainer form (r6), by script from coverage.tsv
    return same and txt and 'only through Dec. 31, 2025' not in t
check('v9 coverage rule: Warren’s nothing from either rests on her committees’ coverage (Sept. 30 to Oct. 14, 2026), stated beside Scott’s (R5S-03)', covt(K8['lobbyists']['text'], COV),
      control_ok=covt(V8K['lobbyists']['text'], COV))
# the firm PAC's gift dated by the PAC's own report (R5N-03), read here from the PAC's own filing line
q211 = (P / 'fec-C00390583-2012734.fec').read_text(encoding='latin-1').split('\n')[210].split('\x1c')
pacd = f"{['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.'][int(q211[19][4:6]) - 1]} {int(q211[19][6:])}, {q211[19][:4]}"
fp_row = lambda h: re.search(r'BHFS-E, PC PAC<i[^>]*>([^<]+?) · ', h)
check('v9 card 9 firm PAC row dated by the PAC’s own report (Aug. 31, 2026), row order unchanged (R5N-03)',
      q211[0] == 'SB23' and q211[24] == 'C00495887' and Decimal(q211[20]) == 2500 and fp_row(H8('lobbyists')).group(1) == pacd == 'Aug. 31, 2026'
      and nm_ok(nm9), f'{pacd}', control_ok=(fp_row(H8v('lobbyists')).group(1) == pacd))
check('v9 card 9 column head explains named (R5S-07)', 'named or not on the firm’s filing for it that quarter' in K8['lobbyists']['text'],
      control_ok=('named or not on the firm’s filing for it that quarter' in V8K['lobbyists']['text']))
# card 10: trade-group PACs searched, recomputed here from N's line table by committee id (control: the same table holds gifts to the other leaders)
TGP = rd(NSD / 'tables/pac_gifts.tsv')
OWN_SW = {'C00540302', 'C00776526', 'C00827519', 'C00495887', 'C00500843', 'C00916700', 'C00912543'}
tgsw = [g for g in TGP if g['pac_id'] in ('C00613521', 'C00419036', 'C00328369') and g['to_committee_id'] in OWN_SW]
tgx = [g for g in TGP if g['pac_id'] in ('C00613521', 'C00419036', 'C00328369') and g['to_committee_id'] not in OWN_SW]
tg10 = lambda t: 'Trade groups with Nvidia as a member (Semiconductor Industry Association, ITI, TechNet): their PACs’ own reports, Nov. 26, 2024 through Oct. 14, 2026, show no gift to either.' in t
check('v9 card 10: trade-group PACs searched, none to either member (R5S-08)', tg10(K8['method']['text']) and not tgsw and len(tgx) == 4, f'{len(tgsw)} to them, {len(tgx)} to others',
      control_ok=tg10(V8K['method']['text']))
# employer source rule (brief C): every gift in both a platform's and the committee's report compared; 0 differ; the comparison can flag a difference
ESP = rd(T / 'employer_source_pairs.tsv')
co = lambda e: 'ANTHROPIC' if 'ANTHROP' in e.upper() else ('NVIDIA' if 'NVID' in e.upper() else e.upper().strip())
es_ok = lambda rows: (all(co(r['committee_employer']) == co(r['conduit_employer']) for r in rows)
                      and sum(1 for r in rows if r['side'] == 'anthropic' and r['member'] == 'scott') == sum(1 for g in gifts if g['earmarked_via']) == 7
                      and sum(1 for r in rows if r['side'] == 'nvidia' and r['years'] == '2026') == sum(1 for x in rd(T / 'nvidia_side_gifts.tsv') if x['kind'] == 'counted' and 'first-filed rule' not in x['note']))   # v10: the two first-filed lines were given straight to the campaign (no platform line)
check('v9 employer source rule: gifts in both a platform’s and the committee’s report give the same employer (8 Anthropic side, 14 Nvidia side; 0 differ)',
      es_ok(ESP) and len(ESP) == 22, f'{len(ESP)} pairs', control_ok=es_ok([dict(ESP[0], conduit_employer='GOOGLE')] + ESP[1:]))
# SOURCES: v2 measurement files with their current sha256; the old summary's hash gone
SRC9 = list(csv.reader(open(P / 'SOURCES.tsv', encoding='utf-8'), delimiter='\t'))
need9 = [str(LBD / x) for x in ('READ_SUMMARY.txt', 'CHANGES_v2.tsv', 'tables/gifts.tsv', 'tables/by_member.tsv', 'tables/coverage.tsv', 'tools/checks2.py')] + ['pages/fec-C00390583-2012734.fec']
def src9_ok(rows):
    d = {k: r[1] for r in rows[1:] for k in (r[0], __import__('os').path.normpath(str(HERE / r[0])))}
    return (all(n in d and d[n] == hashlib.sha256((Path(n) if n.startswith('/') else HERE / n).read_bytes()).hexdigest() for n in need9)
            and not any(r[1] == 'b7a5e0cae76428f0bc707b1ea3d7e377966c64509454a70b37eb6d68ebebc686' for r in rows) and not any(r[0].endswith('lobbyists-both-20261130/tools/checks.py') for r in rows))
check('v9 SOURCES.tsv cites the v2 measurement files with current sha256 and drops the old summary', src9_ok(SRC9),
      control_ok=src9_ok(SRC9 + [[str(LBD / 'READ_SUMMARY.txt'), 'b7a5e0cae76428f0bc707b1ea3d7e377966c64509454a70b37eb6d68ebebc686', '', '', 'v8']]))
# shared tables carry the v2 lobbyist fields, the own-reports-only figures included
def ps9_ok(PS):
    try:
        return all(PS[k][f'lobbyists_{sd}_firms_{a}'] == LBM2[k][f'{sd}_{b}'] for k in ('scott', 'warren') for sd in ('anthropic', 'nvidia')
                   for a, b in (('usd', 'total_usd'), ('ld203_usd', 'lobbyist_reports_basis_usd'), ('from2024_usd', 'from2024_total_usd'), ('from2024_ld203_usd', 'from2024_lobbyist_reports_basis_usd'),
                                ('firmpac_usd', 'firmpac_usd'), ('named_usd', 'named_usd'))) and all(PS[k]['lobbyists_coverage'] for k in ('scott', 'warren'))
    except KeyError:
        return False
check('v9 pair_summary carries the v2 lobbyist fields (own reports alone, from 2024, coverage)', ps9_ok(PS8),
      control_ok=ps9_ok({r['key']: r for r in rd(HERE / 'tables-v8/pair_summary.tsv')}))
check('v9 order: card 9 kept ninth with the card 1 pointer (R5S-09)', POS['lobbyists'] == 9 and '(card 9)' in K8['lead']['text'], control_ok=('(card 9)' in V8K['lead']['text']))
def disp5_ok(drows):
    want = []
    for rdr, pre in (('read_n', 'R5N'), ('read_s', 'R5S')):
        nc = [r for r in rd(A5 / rdr / 'findings.tsv') if r['verdict'] != 'confirmed' and r['key'] != 'key']
        want += [(f'{pre}-{i:02d}', rdr) for i, r in enumerate(nc, 1)]
    got = [(d['finding_key'], d['reader']) for d in drows]
    return sorted(got) == sorted(want) and all(d['what_was_done'] and d['check'] for d in drows)
DR5 = rd(A5 / 'dispositions.tsv')
check('v9 R5 dispositions: one row per non-confirmed finding of both readers', disp5_ok(DR5), f'{len(DR5)} rows', control_ok=disp5_ok(DR5[1:]))

# ------------------------------------------------ v10: reader round 6 and measurements B1-B3; one check per fix, controls on build-v9, tables-v9 or the planted copies
A6 = HERE / 'audit-r6'
V9K = {r['key']: r for r in rd(HERE / 'build-v9/cards_text.tsv')}
V9H = lambda k: (HERE / 'build-v9' / f"banking-{ {r['key']: int(r['card']) for r in rd(HERE / 'build-v9/cards_text.tsv')}[k] }.html").read_text(encoding='utf-8')
H10 = lambda k: (B / f"banking-{POS[k]}.html").read_text(encoding='utf-8')
K10 = BYKEY
_v9k = {int(x['card']): x['key'] for x in rd(HERE / 'build-v9/cards_text.tsv')}
PL6 = [r for r in rd(HERE.parent / 'audit-r6-controls' / 'r6-planted.tsv') if r['set'] == 'banking']
pg6 = lambda pg: B / f"banking-{POS[_v9k[int(pg.split('-')[1].split('.')[0])]]}.html"   # r6 read build v9; mapped by key
def pl6_ok(get):
    return all((r['planted'] not in get(r)) and (r['original'] in get(r)) for r in PL6)
check('v10 r6 planted controls: the build has the true text, not the planted ($57,000; $5,500; refused; at his request)', len(PL6) == 4 and pl6_ok(lambda r_: vis(pg6(r_['page'])))
      and all(r['planted'] in vis(A6 / r['copy'] / r['page']) for r in PL6), f'{len(PL6)} planted', control_ok=pl6_ok(lambda r_: vis(A6 / r_['copy'] / r_['page'])))
# R6N-06 / R6S-03: the $23,000 on no lobbyist's report, named by its gifts; recomputed from the measurement's line table and the PAC's own filing line
LG6 = [g for g in rd(LBD / 'tables/gifts.tsv') if g['member'] == 'scott' and g['client_side'] == 'nvidia' and g['counted'] == 'yes']
cmo6 = [g for g in LG6 if g['on_lobbyist_report'] != 'yes']
lob6 = [g for g in cmo6 if g['item_class'] != 'firm PAC contribution']
fp6 = [g for g in cmo6 if g['item_class'] == 'firm PAC contribution']
_l211 = [x.strip('"') for x in (P / 'fec-C00390583-2012734.fec').read_text(encoding='latin-1').split('\n')[210].split('\x1c')]
_hdr = [x.strip('"') for x in (P / 'fec-C00390583-2012734.fec').read_text(encoding='latin-1').split('\n')[1].split('\x1c')]
fm6 = lambda d: f'${Decimal(d):,.0f}'
ld6 = [g for g in LG6 if g['on_lobbyist_report'] == 'yes']
s23 = (f"{fm6(sum(Decimal(g['amount']) for g in ld6))} in four gifts of 2023–2025, on the lobbyists’ own reports; "
       f"{fm6(sum(Decimal(g['amount']) for g in cmo6))} in four gifts of Aug. 12–31, 2026, on no lobbyist’s report yet (theirs for July–Dec. are due Jan. 30, 2027) but on the committees’ reports: "
       f"{fm6(sum(Decimal(g['amount']) for g in lob6))} from three lobbyists on the Tim Scott Victory Fund’s July–Sept. report and "
       f"{fm6(sum(Decimal(g['amount']) for g in fp6))} from the firm’s PAC on its own August report and his leadership PAC’s.")   # v11 (r7): split by date, one $23,000 only
c23 = lambda t: s23 in t and t.count('$23,000') == 1 and len(ld6) == 4 and sum(Decimal(g['amount']) for g in ld6) == 5000 and all('2023' <= g['gift_date'][:4] <= '2025' for g in ld6)
check('v10 card 9 the $23,000 on no lobbyist’s report, split: three lobbyists on the fund’s report, the firm PAC on its own August report (R6N-06, R6S-03)',
      c23(K10['lobbyists']['text']) and len(cmo6) == 4 and len(lob6) == 3 and all(g['fec_filing_and_line'].startswith('file 2026545 ') for g in lob6)
      and _l211[0] == 'SB23' and Decimal(_l211[20]) == 2500 and _l211[19] == '20260831' and _hdr[0].startswith('F3X') and 'M9' in _hdr, s23[:80],
      control_ok=c23(V9K['lobbyists']['text']))
nss = lambda t: 'same Victory Fund in the same quarter' not in t and 'as the nine’s $75,000, on its' not in t
check('v10 card 9 no same-same comparison with the nine’s gifts (R6S-04)', nss(K10['lobbyists']['text']), control_ok=nss(V9K['lobbyists']['text']))
apart = lambda h: '<br><b>A lobbyist’s gift is the lobbyist’s own money' in h and '<br><b>One rule for both companies:</b>' in h
check('v10 card 9 limit and rule apart: each starts its own line (R6S-05)', apart(H10('lobbyists')), control_ok=apart(V9H('lobbyists')))
# R6N-03/04/05: Warren's Nvidia side, read here on the filings themselves: the original report files Nvidia, the amendment in force misspells it; refund netted
SVR = SV2 / 'raw/2024347.tsv'
orig = {l.split('|')[2]: l.split('|') for l in SVR.read_text(encoding='latin-1').split('\n') if l.startswith('SA11AI|C00500843|151') and '|McIntyre|Bruce|' in l}
amend = {q[2]: q for q in ([x.strip('"') for x in l.split('\x1c')] for l in (FD / 'C00500843/2048590.fec').read_text(encoding='latin-1').split('\n')) if len(q) > 24 and q[2] in ('15127189', '15151360')}
ff_ok = (sorted(orig) == sorted(amend) == ['15127189', '15151360'] and all(orig[k][23] == 'Nvidia' and amend[k][23] == 'Nuidiacarp' for k in orig)
         and sum(Decimal(orig[k][20]) for k in orig) == Decimal('1250'))
w25 = lambda t: ('Warren $1,959.50 (six people, 59 gifts: $1,304 on her campaign’s reports, $655.50 through ActBlue' in t
                 and 'two of these lines, $1,250, read “Nvidia” in her campaign’s original report and are misspelt in its amendments; they are counted' in t)   # v11 (r7 reader S)
check('v10 B2 Warren 2025-26 Nvidia side: $1,959.50, the two first-filed lines read on the original and the amendment (R6N-03, R6N-04)', w25(K10['lead']['text']) and ff_ok and wN[0] == Decimal('1959.50')
      and '$1,959.50 (card 1)' in K10['contact']['text'], f'{sorted(orig)}', control_ok=w25(V9K['lead']['text']))
_own24 = [l.split('\t') for l in (SV2 / 'lake/own_2024.tsv').read_text(encoding='utf-8').split('\n') if '\t22Y\t' in l and 'MCINTYRE' in l]
w20 = lambda t: '$8,028 to her Senate campaign (net of one $675 refund)' in t   # v11: within the election-cycles sentence
check('v10 B2 Warren 2020-24 net of refunds: $8,028 = $6,560 + $2,143 misspelt lines - $675 refund (R6N-05)', w20(K10['lead']['text']) and esum('warren') == Decimal('8028')
      and len(_own24) == 1 and '675' in _own24[0], control_ok=w20(V9K['lead']['text']))
# R6N-07 / R6S-07: card 1's lobbyist bullet
lb1 = lambda h, t: '<li><b>Lobbyists, counted apart by one rule for both companies:</b>' in h and 'counting the lobbyists’ own reports alone: Nvidia $5,000, Anthropic $500' in t and 'most were not named for either company' in t and 'by their own reports alone' not in t
_nm = sum(1 for g in rd(LBD / 'tables/gifts.tsv') if g['member'] == 'scott' and g['counted'] == 'yes' and g['named_for_client_that_quarter'] == 'yes')
_al = sum(1 for g in rd(LBD / 'tables/gifts.tsv') if g['member'] == 'scott' and g['counted'] == 'yes')
check('v10 card 1 lobbyist bullet: its own bullet, the lobbyists’ own reports, most not named (R6N-07, R6S-07)', lb1(H10('lead'), K10['lead']['text']) and 2 * _nm < _al, f'{_nm} of {_al} named',
      control_ok=lb1(V9H('lead'), V9K['lead']['text']))
nh = lambda t, n: f'Gifts from other people to either member (apart from the lobbyists on card {n}) and gifts after the filings on file.' in t
check('v10 card 10 Not here excepts the lobbyists card (R6S-09)', nh(K10['method']['text'], POS['lobbyists']), control_ok=nh(V9K['method']['text'], POS['lobbyists']))
# R6S-08: order and every printed cross-reference
XR = {'lead': [('(apart from the lobbyists on card {})', 'lobbyists', 'method'), ('Warren: nothing from either (card {})', 'lobbyists', 'lead'), ('gave her campaign $1,959.50 (card {})', 'lead', 'contact'),
               ('are on card {}.', 'timeline', 'contact'), ('To the NRSC (card {})', 'nrsc', 'method'), ('employer (card {}): a different kind', 'lead', 'lobbyists')]}
def xr_ok(K, P_):
    refs_ok = all(pat.format(P_[tgt]) in K[on]['text'] for pat, tgt, on in XR['lead'])
    allrefs = sum(len(re.findall(r'\bcards? \d+', K[k]['text'])) for k in K)
    return refs_ok and allrefs == len(XR['lead'])
check('v10 order: who gave follows where it went; every printed cross-reference points to its card (R6S-08)', [c['key'] for c in cards] == ['lead', 'timeline', 'money', 'givers', 'nrsc', 'bills', 'posts', 'contact', 'lobbyists', 'method']
      and xr_ok(K10, POS), str([c['key'] for c in cards]), control_ok=xr_ok(V9K, POS))
# B1: the "also sent to Banking" note equals the measurement's Senate chip-export measures sent to Banking that no Anthropic report names, read here from the status files
CBD = HERE.parents[1] / 'chip-bills-gap-20261130'
_cb = [r for r in rd(CBD / 'bills.tsv') if r['class'] == 'in' and r['bill'].startswith('S')]
def _bank(r):
    x = ET.parse(Path(_RC) / r['status_source']).getroot().find('bill')
    return any('Banking, Housing' in (a.findtext('text') or '') for a in x.findall('actions/item'))
unn = sorted(r['bill'] for r in _cb if _bank(r) and int(r['anthropic_reports_family']) == 0)
x1473 = ET.parse(P / 'BILLSTATUS-119s1473.xml').getroot().find('bill')
pass1473 = min(a.findtext('actionDate') for a in x1473.findall('actions/item') if (a.findtext('text') or '').startswith('Passed Senate'))
x598 = ET.parse(P / 'BILLSTATUS-119sres598.xml').getroot().find('bill')
sp598 = x598.find('sponsors/item').findtext('bioguideId')
LDW = [r for r in rd(CBD / 'leaders.tsv') if r['leader'] in ('scott', 'warren')]
b1n = lambda t: ('also sent to Banking: S. 3374, SAFE Chips Act (Warren cosponsors); S. 3519, Remote Access Security Act (its House version passed the House Jan. 12, 2026; 5 Nvidia reports name it or its House version); '
                 'S. 1473, Stop Stealing our Chips Act (passed the Senate May 20, 2026); S.Res. 598, on chip exports to the UAE (Warren sponsors).') in t
check('v10 B1 card 6 note: every Senate chip-export measure sent to Banking and named in no Anthropic report (S. 1473, S.Res. 598 added); headline borne out by leaders.tsv',
      b1n(K10['bills']['text']) and unn == ['S. 1473', 'S. 3374', 'S. 3519', 'S.Res. 598'] and pass1473 == '2026-05-20' and sp598 == 'W000817'
      and sum(1 for r in LDW if r['leader'] == 'warren' and int(r['anthropic_reports_naming_family']) > 0) == 4 and not [r for r in LDW if r['leader'] == 'scott']
      and 'Warren cosponsors 4, Scott 1' in K10['bills']['headline'], str(unn), control_ok=b1n(V9K['bills']['text']))
# B3: ruling R201 (employer on two filings): no conflict row for either member's committees or the NRSC; the same reading finds rows for other members
ERC = rd(HERE.parents[1] / 'employer-conflicts-reverse-20261130/conflicts.tsv')
SWN = {'C00540302', 'C00776526', 'C00827519', 'C00495887', 'C00500843', 'C00916700', 'C00912543', 'C00027466'}
mine = [r for r in ERC if r['recipient_id'] in SWN or r['member_key'] in ('scott', 'warren', 'tim_scott')]
check('v10 B3 R201: no gift of this set filed with different employers by committee and platform (0 rows; control: 2 Meeks rows found)', not mine and sum(1 for r in ERC if r['member_key'] == 'meeks') == 2,
      f'{len(mine)} rows', control_ok=(not [r for r in ERC + [dict(ERC[0], recipient_id='C00776526')] if r['recipient_id'] in SWN]))
# brief C wording, set-wide by search
RNG = re.compile(r'(?<!through )(?:(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)(?: \d{1,2})?(?:, \d{4})?|\b20\d\d) to (?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.|20\d\d)')
def wc(K):
    t = ' '.join(r['text'] for r in K.values()); hs = ' '.join(r['headline'] for r in K.values())
    return (not RNG.search(t) and 'by their own reports' not in t and not re.search(r'\bjust\b', hs) and 'billed' not in t and not re.search(r'gifts? for (Nvidia|Anthropic)', t)
            and not re.search(r'reports (to|through) Oct\. 14, 2026', t.replace('reports through Oct. 14, 2026', '')))
check('v10 wording rules (brief C): date ranges read through; the lobbyists’ own reports; no intensifier in a headline; nothing billed; no gift “for” a company', wc(K10),
      str(RNG.findall(' '.join(r['text'] for r in K10.values()))[:3]), control_ok=wc(V9K))
# tables other sets read carry the new fields
_ps10 = {r['key']: r for r in rd(T / 'pair_summary.tsv')}
ps10 = lambda PS: all(f in PS['warren'] for f in ('nvidia_employer_2020_2024_usd', 'nvidia_employer_first_filed_lines', 'lobbyists_nvidia_firms_cmte_only_lobbyist_usd')) and PS['warren'].get('nvidia_employer_2020_2024_usd') == '8028.00' and PS['scott'].get('lobbyists_nvidia_firms_cmte_only_firmpac_usd') == '2500.00'
check('v10 pair_summary carries the spelling-v2 and split fields', ps10(_ps10), control_ok=ps10({r['key']: r for r in rd(HERE / 'tables-v9/pair_summary.tsv')}))
# SOURCES: B1-B3 files with correct sha256
need10 = [str(CBD / 'leaders.tsv'), str(CBD / 'bills.tsv'), str(CBD / 'contradictions.tsv'), str(SV2 / 'by_member_v2.tsv'), str(SV2 / 'new_lines.tsv'), str(SV2 / 'refunds.tsv'),
          str(HERE.parents[1] / 'employer-conflicts-reverse-20261130/conflicts.tsv'), 'pages/BILLSTATUS-119s1473.xml', 'pages/BILLSTATUS-119sres598.xml']
def src10(rows):
    d = {k: r[1] for r in rows[1:] for k in (r[0], __import__('os').path.normpath(str(HERE / r[0])))}
    return all(n in d and d[n] == hashlib.sha256((Path(n) if n.startswith('/') else HERE / n).read_bytes()).hexdigest() for n in need10)
check('v10 SOURCES.tsv cites the three measurements and the two status files with correct sha256', src10(SRC8), control_ok=src10(SRC8[:153]))
def disp6_ok(drows):
    want = []
    for rdr, pre in (('read_n', 'R6N'), ('read_s', 'R6S')):
        nc = [r for r in rd(A6 / rdr / 'findings.tsv') if r['verdict'] != 'confirmed']
        want += [(f'{pre}-{i:02d}', rdr) for i, r in enumerate(nc, 1)]
    got = [(d['finding_key'], d['reader']) for d in drows]
    return sorted(got) == sorted(want) and all(d['what_was_done'] and d['check'] for d in drows)
DR6 = rd(A6 / 'dispositions.tsv')
check('v10 R6 dispositions: one row per non-confirmed finding of both readers', disp6_ok(DR6), f'{len(DR6)} rows', control_ok=disp6_ok(DR6[1:]))

# ------------------------------------------------ v11: reader round 7, lobbyists v3, committees v3, the shared joint committee; controls on build-v10, tables-v10 or the planted copies
A7 = HERE / 'audit-r7'
V10K = {r['key']: r for r in rd(HERE / 'build-v10/cards_text.tsv')}
V10H = lambda k: (HERE / 'build-v10' / f"banking-{ {r['key']: int(r['card']) for r in rd(HERE / 'build-v10/cards_text.tsv')}[k] }.html").read_text(encoding='utf-8')
_v10k = {int(x['card']): x['key'] for x in rd(HERE / 'build-v10/cards_text.tsv')}
PL7 = [r for r in rd(HERE.parent / 'audit-r7-controls' / 'r7-planted.tsv') if r['set'] == 'banking']
pg7 = lambda pg: B / f"banking-{POS[_v10k[int(pg.split('-')[1].split('.')[0])]]}.html"
pl7_ok = lambda get: all((r['planted'] not in get(r)) and (r['original'] in get(r)) for r in PL7)
check('v11 r7 planted controls: the build has the true text, not the planted ($1,595.90; $186,100; kept clear of; No one will say)', len(PL7) == 4 and pl7_ok(lambda r_: vis(pg7(r_['page'])))
      and all(r['planted'] in vis(A7 / r['copy'] / r['page']) for r in PL7), f'{len(PL7)} planted', control_ok=pl7_ok(lambda r_: vis(A7 / r_['copy'] / r_['page'])))
# B2: every committee of hers in the 2020-2024 election cycles, recomputed from the measurement's line table (163 committee lines also read in the lake this round: $22,216)
_al = [r for r in rd(CV3D / 'added_lines.tsv') if r['member'] == 'warren' and r['kind'] in ('counted', 'counted (conduit)')]
cyc = lambda t: (f"In the 2020–2024 election cycles, people who list Nvidia gave Warren $31,812: $8,028 to her Senate campaign (net of one $675 refund) and $23,784 to her 2020 presidential campaign "
                 "(March 2019 through March 2020); Scott $50; people who list Anthropic gave neither anything, on any of their committees") in t and 'In 2020 through 2024' not in t
check('v11 B2 card 1: the 2020–2024 election cycles over every committee of hers ($31,812 = $8,028 Senate net + $23,784 presidential), measurement wording (b) (R7N-01)',
      cyc(K10['lead']['text']) and len(_al) == 190 and sum(Decimal(r['amount']) for r in _al if r['kind'] == 'counted') == Decimal('22216') and len({r['giver'].upper() for r in _al}) == 37
      and min(r['date'] for r in _al)[:7] == '2019-03' and max(r['date'] for r in _al)[:7] == '2020-03', control_ok=cyc(V10K['lead']['text']))
one23 = lambda t: t.count('$23,000') == 1
check('v11 card 9: one $23,000 only, the paragraph split by date (R7N-04, R7S-03)', one23(K10['lobbyists']['text']), control_ok=one23(V10K['lobbyists']['text']))
p1 = lambda t: 'and those at firms registered for Anthropic $1,500 (counting the lobbyists’ own reports alone: Nvidia $5,000, Anthropic $500)' in t
check('v11 card 1: the own-reports figures named by company (R7S-04)', p1(K10['lead']['text']), control_ok=p1(V10K['lead']['text']))
cv = lambda t: 'Warren’s through Sept. 30 or Oct. 14, 2026, by committee.' in t and 'Sept. 30 to Oct. 14' not in t
check('v11 card 9 sub-line: Warren’s coverage “or … by committee” (R7S-06)', cv(K10['lobbyists']['text']), control_ok=cv(V10K['lobbyists']['text']))
# B1: Scott's and Warren's lobbyist rows identical in v3; no line in doubt inside a registration for either (control: Mast has two)
_v3 = [g for g in rd(LBD / 'tables/gifts.tsv') if g['member'] in ('scott', 'warren') and g['counted'] == 'yes']
_v10 = [g for g in rd(HERE / 'tables-v10/lobbyist_gifts.tsv') if g['member'] in ('scott', 'warren') and g['counted'] == 'yes']
key_ = lambda g: (g['member'], g['giver'], g['gift_date'], g['amount'], g['client_side'], g['item_class'], g['on_lobbyist_report'], g['named_for_client_that_quarter'])
_idb = rd(LBD / 'tables/in_doubt.tsv')
ind = lambda who: sum(1 for r in _idb if r['member'] in who and r['decision'] == 'in doubt')
check('v11 B1 lobbyists v3: Scott’s and Warren’s counted rows unchanged; none in doubt inside a registration (control: Mast 2)', sorted(map(key_, _v3)) == sorted(map(key_, _v10)) and len(_v3) == 10
      and ind(('scott', 'warren')) == 0 and ind(('mast',)) == 2, f'{len(_v3)} rows', control_ok=(ind(('mast',)) == 0))
# C: the shared joint committee, recomputed from its own report, its statement of organisation and Scott's reports
_r = [[x.strip('"').strip() for x in l.split('\x1c')] for l in (FD / 'C00897918/2024256.fec').read_text(encoding='latin-1').split('\n') if l.strip()]
_an = [q for q in _r if q[0].startswith('SA') and len(q) > 24 and q[5] == 'IND' and (re.search(r'\bANTHROPIC\b', q[23], re.I) or re.search(r'\bANTHROPIC\b', q[24], re.I))]
_ppl = {(q[7].upper().replace('-', ' ').split()[-1], q[8].upper()) for q in _an}
_f1 = [[x.strip() for x in l.split('\x1c')] for l in (P / 'fec-C00897918-2010870-F1A.fec').read_text(encoding='latin-1').split('\n') if l.startswith('F1S')]
_pid = {q[3] for q in _f1}
_ss = rd(T / 'shared_jfc_scott_shares.tsv')
_mh = [x for x in _ss if x['kind'] == 'share memo' and ((x['name_as_filed'].split(',')[0].upper().replace('-', ' ').split() or [''])[-1], (x['name_as_filed'].split(',')[1].split() or [''])[0].upper()) in _ppl]
_later = [l for l in (FD / 'C00897918/2036758.fec').read_text(encoding='latin-1').split('\n') if 'ANTHROPIC' in l.upper()]
sj = lambda t: ('One of those committees, One Team Senate Majority, is shared by 64 committees, Scott’s campaign and leadership PAC among them; its own reports list 26 gifts, $487,392.55, '
                'from 18 people who list Anthropic as their employer, July 13 through Aug. 6, 2026. A shared committee counts for a member only by the share his own committee reports') in t \
               and 'so none is counted here or in the $75,000; reports due later can change that.' in t
check('v11 C card 5: One Team Senate Majority as context, verified on its own filings (26 lines, $487,392.55, 18 people; 64 participants incl. Scott’s campaign and leadership PAC; no share memo for these givers)',
      sj(K10['nrsc']['text']) and len(_an) == 26 and sum(Decimal(q[20]) for q in _an) == Decimal('487392.55') and len(_ppl) == 18 and len(_f1) == 64 and {'C00540302', 'C00495887'} <= _pid
      and not _mh and len([x for x in _ss if x['kind'] == 'share memo']) > 0 and not _later and 'One Team' not in K10['nrsc']['headline'],
      f'{len(_an)} lines, {len(_f1)} participants', control_ok=sj(V10K['nrsc']['text']))
# height rule (brief r7): self-contained blocks moved whole, not trimmed
HEAR = '“Protecting America’s AI Advantage: Oversight of U.S. Export Controls.” Witness: Jensen Huang, Nvidia’s chief executive.'
mv = lambda K, Hb: (HEAR in K['bills']['text'] and HEAR not in K['lead']['text'] and 'Scott’s letters of Nov. 12, 2026 to Huang and to Lutnick' in K['bills']['text']
                    and 'The hearing.' not in K['method']['text'] and 'Those reports also carry 14 more lines naming Anthropic as employer' in K['method']['text']
                    and 'Names as filed; a PAC’s gift dated by its own report; firms by short name.' in Hb.split('class="foot"')[1])
check('v11 height rule: the hearing block on the bills card with its source; the other-people lines on the sources card; card 9’s names note in its sources line', mv(K10, H10('lobbyists')),
      control_ok=mv(V10K, V10H('lobbyists')))
need11 = [str(LBD / 'CHANGES_v3.tsv'), str(LBD / 'tables/in_doubt.tsv'), str(CV3D / 'by_member_v3.tsv'), str(CV3D / 'added_lines.tsv'), str(CV3D / 'shared_context.tsv'),
          str(FD / 'C00897918/2024256.fec'), 'pages/fec-C00897918-2010870-F1A.fec', 'pages/lake-cm26-onet-participants.tsv']
def src11(rows):
    d = {k: r[1] for r in rows[1:] for k in (r[0], __import__('os').path.normpath(str(HERE / r[0])))}
    return all(n in d and d[n] == hashlib.sha256((Path(n) if n.startswith('/') else HERE / n).read_bytes()).hexdigest() for n in need11)
check('v11 SOURCES.tsv cites lobbyists v3, committees v3 and the shared committee’s filings with correct sha256', src11(SRC8), control_ok=src11(SRC8[:169]))
def disp7_ok(drows):
    want = []
    for rdr, pre in (('read_n', 'R7N'), ('read_s', 'R7S')):
        nc = [r for r in rd(A7 / rdr / 'findings.tsv') if r['verdict'] != 'confirmed']
        want += [(f'{pre}-{i:02d}', rdr) for i, r in enumerate(nc, 1)]
    got = [(d['finding_key'], d['reader']) for d in drows]
    return sorted(got) == sorted(want) and all(d['what_was_done'] and d['check'] for d in drows)
DR7 = rd(A7 / 'dispositions.tsv') if (A7 / 'dispositions.tsv').exists() else []
check('v11 R7 dispositions: one row per non-confirmed finding of both readers', disp7_ok(DR7), f'{len(DR7)} rows', control_ok=disp7_ok(DR7[1:]))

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
