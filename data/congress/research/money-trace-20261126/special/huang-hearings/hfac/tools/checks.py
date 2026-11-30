"""Checks for the hfac card set, each with a planted control that must fail. Reads build/ and tables/; writes only to --out (default build/checks).
Run: python3 -I tools/checks.py [--out DIR]     last line: "checks: N, FAIL k"
C1  facts.tsv equals a fresh compute; money facts recomputed a second way (gifts.tsv sums vs ranks.tsv counted; where_ended sums vs totals)
C2  every number token on every card is registered for that card; every registered fact/cell re-derives to the printed text; 'page:' literals appear on their page
C3  every quotation (text in curly quotes, 4+ words) appears word for word in a saved page or in posts_all.tsv
C4  no street address, email or phone number on any card
C5  card count <= 10 and every PNG 1290 px wide and <= 3300 px tall
C6  headlines equal story.tsv
C7  dots on the timeline: one per gift, sums equal each member's total; rings only on joint-committee gifts
C8  bar labels equal where_ended.tsv
C9  every landmark passage appears on its page
C10 tools never read the posts study's stance column
C11 this script wrote nothing outside its output folder"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import argparse, csv, html, os, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; B = HERE / 'build'; PG = HERE / 'pages'
sys.path.insert(0, str(HERE / 'tools'))
ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(B / 'checks')); A = ap.parse_args()
OUT = Path(A.out).resolve(); OUT.mkdir(parents=True, exist_ok=True)
csv.field_size_limit(10 ** 9)
POSTS = HERE.parents[4] / 'research' / 'posts-study-20261126' / 'posts_all.tsv'
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def norm(s): return re.sub(r'\s+', ' ', html.unescape(s).replace(' ', ' ').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')).strip()
RES = []
def check(cid, what, fn, control):
    """fn(data) -> list of problems; control() -> data planted with an error, which fn must catch."""
    real = fn(None); planted = fn(control())
    ok = (not real) and bool(planted)
    RES.append((cid, what, 'PASS' if ok else 'FAIL', len(real), 'caught' if planted else 'NOT CAUGHT', '; '.join(map(str, real[:5]))))
t_start = time.time()
before = {p: p.stat().st_mtime for p in HERE.rglob('*') if p.is_file() and OUT not in p.parents}
import facts as FX
from numfmt import FMT, MON
from datetime import date
F, _ = FX.compute()
cards = rd(B / 'cards_text.tsv'); nums = rd(B / 'card_numbers.tsv')

# C1
def c1(planted):
    ff = {r['key']: r['value'] for r in rd(T / 'facts.tsv')}
    if planted: ff = dict(ff); ff['mast_usd'] = '57500.0'
    p = [k for k, v in F.items() if str(v) != ff.get(k)]
    g = rd(T / 'gifts.tsv'); rk = {r['member']: r for r in rd(T / 'ranks.tsv')}; we = rd(T / 'where_ended.tsv')
    for m in ('mast', 'meeks'):
        s1 = sum(float(x['usd']) for x in g if x['member'] == m); s2 = float(rk[m]['counted']); s3 = sum(float(x['usd']) for x in we if x['member'] == m)
        s4 = float(ff[f'{m}_usd'])
        if not (abs(s1 - s2) < .01 and abs(s1 - s3) < .01 and abs(s1 - s4) < .01): p.append((m, s1, s2, s3, s4))
        if int(rk[m]['people']) != len({x['person_key'] for x in g if x['member'] == m}): p.append((m, 'people'))
        if int(rk[m]['gifts']) != sum(1 for x in g if x['member'] == m): p.append((m, 'gifts'))
    return p
check('C1', 'facts fresh; totals agree three ways', c1, lambda: True)

# C2 numbers
FMT2 = dict(FMT); FMT2['dlong'] = lambda s: f'{MON[date.fromisoformat(str(s)).month - 1]} {date.fromisoformat(str(s)).day}, {date.fromisoformat(str(s)).year}'
FMT2['dshort'] = lambda s: f'{MON[date.fromisoformat(str(s)).month - 1]} {date.fromisoformat(str(s)).day}'; FMT2['vote'] = str
FMT2['word'] = lambda v: ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][int(v)]
DATE_RX = re.compile(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.|January|February|August|September|October|November|December)'
                     r'(?:\s+\d{1,2}(?!\d)(?:\s*(?:[–-]|&)\s*(?:[A-Z][a-z]+\.?\s+)?\d{1,2}(?!\d))?)?(?:(?:st|nd|rd|th))?(?:,?\s+\d{4}(?!\d))?')
SKIP_RX = re.compile(r'H\.R\.\s*\d+|S\.\s*\d+|\bQ\d\b|\bcard \d+|\d+ / \d+|FL-21|NY-5|C00\d+|x\.com/\S+|\bH\d{3}s?\b|\b(?:19|20)\d\d\b|\d+(?:st|nd|rd|th)\b')
TOKEN_RX = re.compile(r'(?<![A-Za-z\d])\d+–\d+|(?<![A-Za-z\d])[$−-]?\d[\d,]*(?:\.\d+)?(?:%| million\b)?')
def tokens(text):
    t = re.sub(r'“[^”]*”', ' ', text); t = DATE_RX.sub(' ', t); t = SKIP_RX.sub(' ', t)
    return [m.group(0).rstrip(',.') for m in TOKEN_RX.finditer(t)]
def rederive(r):
    k, ref, fmt = r['kind'], r['ref'], r['fmt']
    if k == 'fact': return FMT2[fmt](F[ref])
    if k == 'cell':
        if ' :: first :: ' in ref or ' :: last :: ' in ref:
            rows = rd(T / ref.split(' :: ')[0]); v = rows[0 if ' :: first :: ' in ref else -1][ref.split(' :: ')[-1]]; return FMT2[fmt](v)
        tb, wh, col = ref.split(' :: '); w = dict(x.split('=', 1) for x in wh.split(' && '))
        rows = [x for x in rd(T / tb) if all(x[a] == b for a, b in w.items())]
        return FMT2[fmt](rows[0][col]) if len(rows) == 1 else None
    if k == 'date':
        tb = ref.split(' :: ')[0]; v = re.search(r'(\d{4}-\d\d-\d\d)', ref)
        if v: return FMT2[fmt](v.group(1)) if any(v.group(1) in x.values() for x in rd(T / tb)) else None
        m = re.search(r'row (\d+)', ref)
        if m: return FMT2[fmt](rd(T / tb)[int(m.group(1))]['date'])
        m = re.search(r'n=(\d+)', ref)
        if m: return FMT2[fmt](next(x for x in rd(T / tb) if x['n'] == m.group(1))['date'])
        return None
    return r['printed']
def c2(planted):
    p = []
    cs = [dict(c) for c in cards]; ns = [dict(n) for n in nums]
    if planted: cs[0]['text'] = cs[0]['text'] + ' 4,321 more'; ns[0] = dict(ns[0], printed='$110,500')
    for n in ns:
        if n['kind'] in ('fact', 'cell', 'date') and rederive(n) != n['printed']: p.append(('rederive', n['card'], n['printed'], n['ref']))
        if n['kind'] == 'literal' and n['ref'].startswith('page:'):
            if norm(n['printed']) not in norm((PG / 'txt' / (n['ref'][5:] + '.txt')).read_text()): p.append(('page literal', n['printed'], n['ref']))
    for c in cs:
        reg = {n['printed'] for n in ns if n['card'] == c['card']} | {re.sub(r'^\$', '', n['printed']) for n in ns if n['card'] == c['card']}
        for tk in tokens(c['text']):
            if tk not in reg and tk.lstrip('$') not in reg: p.append(('unregistered', c['card'], tk))
    return p
check('C2', 'every printed number registered and re-derived', c2, lambda: True)

# C3 quotations
PT = {}
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in ('M001199', 'M001137'): PT[r['url']] = r['text']
CORPUS = norm(' '.join((PG / 'txt' / f).read_text(errors='replace') for f in os.listdir(PG / 'txt')) + ' ' + ' '.join(PT.values()))
def quotes_of(text): return [q for q in re.findall(r'“([^”]+)”', text) if len(q.split()) >= 4]
def c3(planted):
    p = []; texts = [c['text'] for c in cards]
    if planted: texts = texts + ['“Huang agreed to testify in public on Dec. 1”']
    for t in texts:
        for q in quotes_of(t):
            qq = norm(q.replace('[W]e', 'we')).rstrip('.,')
            if qq not in CORPUS: p.append(q[:60])
    return p
check('C3', 'quotations word for word in saved pages or posts', c3, lambda: True)

# C4 personal detail
ADDR = re.compile(r'\b\d{2,5}\s+[A-Z][a-z]+\s+(?:Street|St\.|Avenue|Ave\.|Road|Rd\.|Boulevard|Blvd\.|Lane|Drive|Dr\.)|[\w.]+@[\w.]+\.\w+|\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}')
def c4(planted):
    texts = [c['text'] for c in cards] + (['Write to 535 Mission Street or call 415-555-0100'] if planted else [])
    return [m.group(0) for t in texts for m in ADDR.finditer(t)]
check('C4', 'no street address, email or phone', c4, lambda: True)

# C5 sizes
from PIL import Image
def c5(planted):
    pngs = sorted(B.glob('hfac-*.png')); p = []
    sizes = [Image.open(x).size for x in pngs]
    if planted: sizes = sizes + [(1290, 3420)]
    if not (1 <= len(cards) <= 10) or len(pngs) != len(cards): p.append(('count', len(cards), len(pngs)))
    p += [s for s in sizes if s[0] != 1290 or s[1] > 3300]
    for x in pngs:
        if x.stat().st_mtime < (B / f'{x.stem}.html').stat().st_mtime - 1: p.append(('png older than html', x.name))
    return p
check('C5', 'card count <= 10; PNGs 1290 wide, <= 3300 tall, newer than their HTML', c5, lambda: True)

# C6 headlines
def c6(planted):
    st = rd(HERE / 'story.tsv'); hs = [c['headline'] for c in cards]
    if planted: hs = hs[:-1] + ['Sources']
    return [(a['card'], a['headline'][:40]) for a, b in zip(st, hs) if a['headline'] != b] + ([('n', len(st), len(hs))] if len(st) != len(hs) else [])
check('C6', 'headlines equal story.tsv', c6, lambda: True)

# C7 dots
def c7(planted):
    d = rd(B / 'dots.tsv'); g = rd(T / 'gifts.tsv'); p = []
    if planted: d = d[1:]
    for m in ('mast', 'meeks'):
        s = sum(float(x['usd']) for x in d if x['member'] == m)
        if abs(s - F[f'{m}_usd']) > .01 or sum(1 for x in d if x['member'] == m) != F[f'{m}_gifts']: p.append((m, s))
    jt = {x['filing_tran'] for x in g if x['joint'] == '1'}
    p += [x['filing_tran'] for x in d if (x['shape'] == 'ring') != (x['filing_tran'] in jt)]
    svg = (B / 'hfac-2.html').read_text(); n_svg = len(re.findall(r'data-tran="', svg))
    if n_svg != len(g): p.append(('svg dots', n_svg))
    return p
check('C7', 'timeline dots: one per gift, sums equal totals, rings = joint', c7, lambda: True)

# C8 bar labels
def c8(planted):
    bl = rd(B / 'bar_labels.tsv'); we = {(r['member'], {'his campaign': 'campaign', 'his leadership PAC': 'lpac', 'party committee': 'party'}[r['recipient_kind']]): float(r['usd']) for r in rd(T / 'where_ended.tsv')}
    if planted: bl = [dict(bl[0], label='$48,000')] + bl[1:]
    p = []
    for b in bl:
        m, k = b['bar'].split()
        if abs(we[(m, k)] - float(b['value_usd'])) > .01 or b['label'] != f'${we[(m, k)]:,.0f}': p.append(b['bar'])
    if len(bl) != len(we): p.append(('n', len(bl), len(we)))
    return p
check('C8', 'where-it-ended-up bars equal where_ended.tsv', c8, lambda: True)

# C9 landmarks on pages
def c9(planted):
    lm = rd(T / 'landmarks.tsv'); p = []
    if planted: lm = lm + [dict(lm[0], passage='Chairman Mast hosted a public hearing with Jensen Huang')]
    for r in lm:
        if not r['page']: continue
        raw = (PG / r['page']).read_text(errors='replace'); tx = (PG / 'txt' / (r['page'] + '.txt')).read_text(errors='replace')
        if norm(r['passage']) not in norm(tx) and r['passage'] not in raw: p.append(r['n'])
    return p
check('C9', 'landmark passages on their pages', c9, lambda: True)

# C10 stance column
def c10(planted):
    srcs = {p.name: p.read_text() for p in (HERE / 'tools').glob('*.py') if p.name != 'checks.py'}
    if planted: srcs['x.py'] = "r['stance']"
    return [n for n, s in srcs.items() if re.search(r"\[['\"]stance(_basis)?['\"]\]", s)]
check('C10', 'the posts stance column is never read', c10, lambda: True)


# ---- v2 checks (audit dispositions; each with a planted control)
TX = {c['card']: c['text'] for c in cards}
def unq(t): return re.sub(r'“[^”]*”', ' ', t)
def c12(planted):
    texts = dict(TX)
    if planted: texts['1'] = texts['1'] + ' Huang’s Dec. 1 hearing before the committee.'
    p = []
    for k, t in texts.items():
        u = unq(t)
        for m in re.finditer(r'Dec\. 1\b|December 1\b', u):
            win = u[max(0, m.start() - 60): m.end() + 60]
            if re.search(r'\bhearing', win) and 'public hearing' not in win and 'Dec. 3' not in win: p.append((k, win))
    if re.search(r'hearing', unq(rd(B / 'cards_text.tsv')[0]['headline'])) or (planted and False): p.append('card 1 headline')
    return p
check('C12', 'Dec. 1 is never called a hearing (audit A001, A002)', c12, lambda: True)
def c13(planted):
    texts = dict(TX)
    if planted: texts['4'] = texts['4'] + ' Nvidia reports 11'
    return [k for k, t in texts.items() if re.search(r'Nvidia reports|Nvidia’s reports|reports filed for Nvidia', t)]
check('C13', 'no Nvidia report counts printed (audit A060)', c13, lambda: True)
def c14(planted):
    pac = rd(T / 'anthropac.tsv')
    if planted: pac = [dict(pac[0], date=pac[0]['receipt_date'])] + pac[1:]
    p = []
    for r in pac:
        if r['date'] == r['receipt_date']: p.append((r['member'], 'PAC date equals the receipt date, not the PAC report date (R199)'))
        d = FMT2['dlong'](r['date'])
        if d not in TX['1'] or (r['member'] == 'meeks' and d not in TX['3']): p.append((r['member'], d, 'PAC report date not printed'))
    rule = 'PAC gifts are dated the day the PAC reported sending them; individuals’ gifts the day the committee reported receiving them'
    if rule not in TX['3'] or rule not in TX['8']: p.append('date rule not stated (R199)')
    if 'the day Anthropic’s PAC gave him' in TX['3'] and 'A record shows dates, not a motive.' not in TX['3']: p.append('same-day line without the fairness line')
    return p
check('C14', 'PAC gifts dated by the PAC report (R199), rule stated (A012, A034, A053)', c14, lambda: True)
def c15(planted):
    texts = dict(TX)
    if planted: texts['8'] = texts['8'] + ' The repository gives Mast $43,000 from 5 people.'
    return [k for k, t in texts.items() if '$43,000' in t or 'three-chairmen repository' in t and 'gives Mast' in t]
check('C15', 'no superseded repository figure (A089)', c15, lambda: True)
def c16(planted):
    t6 = TX['6'] if not planted else TX['6'].replace('cannot be used to influence', 'may be used')
    p = []
    if 'cannot be used to influence the election of any candidate' not in t6: p.append('Anthropic restriction missing (A079)')
    if 'so we won that.' not in t6 or 'We didn’t win.' not in t6: p.append('Hudson quote cut (A076)')
    if planted is None and re.search(r'\d+ days before', TX['6']): p.append('days-before construction (A072)')
    if 'gift to either man' not in t6: p.append('to either man (A072)')
    return p
check('C16', 'card 6: restriction line, full Hudson quote, dated meeting, "to either man"', c16, lambda: True)
def c17(planted):
    t = TX['1'] if not planted else TX['1'].replace('to confirm by Nov. 13 “or a subpoena', 'to appear “or a subpoena')
    p = [] if 'to confirm by Nov. 13 “or a subpoena will be issued.”' in t else ['subpoena line (A013)']
    h2 = rd(B / 'cards_text.tsv')[1]['headline'] if not planted else 'his committee had invited tech firms to a May 4 gathering'
    if 'invitation, reported by Axios on May 1, set a May 4 gathering' not in h2 or 'had invited' in h2: p.append('card 2 headline: invitation as reported (A020, V24)')
    t7 = TX['7'] if not planted else TX['7'].replace('employer or occupation field', 'employer')
    if 'employer or occupation field' not in t7: p.append('employer as filed (A086)')
    t1 = TX['1'] if not planted else TX['1'].replace('not reported by his committees; attributed to the NRCC', 'to the NRCC')
    if 'not reported by his committees; attributed to the NRCC' not in t1: p.append('NRCC as derived (A008)')
    return p
check('C17', 'subpoena line, gathering as invited, employer field, NRCC as derived', c17, lambda: True)
def c18(planted):
    pg = (PG / 'txt' / 'banking-huang-hearing-notice.html.txt').read_text(errors='replace')
    if planted: pg = pg.replace('December 3, 2026', 'December 4, 2026')
    return [] if ('December 3, 2026' in pg and 'Jensen Huang' in pg and 'Dec. 3' in TX['7']) else ['Banking notice does not give Dec. 3 (A087)']
check('C18', 'Senate Banking Dec. 3 from the committee notice (A087)', c18, lambda: True)


# ---- v3 checks (audit-v2 dispositions)
def c19(planted):
    texts = dict(TX)
    if planted: texts['3'] = texts['3'] + ' A record shows dates, not a motive.'
    return [(k, t.count('A record shows dates, not a motive')) for k, t in texts.items() if t.count('A record shows dates, not a motive') != 1]
check('C19', 'the fairness line once per card (V26)', c19, lambda: True)
def c20(planted):
    wm = rd(T / 'window_members.tsv'); p = []
    if planted: wm = wm[:1] + [dict(wm[1], usd='53000.00')] + wm[2:]
    g = rd(T / 'gifts.tsv'); mw = sum(float(x['usd']) for x in g if x['member'] == 'mast' and '2026-04-29' <= x['date'] <= '2026-05-11')
    if max(wm, key=lambda r: float(r['usd']))['member'] != 'mast' or abs(float(wm[0]['usd']) - mw) > .01: p.append('Mast not the largest in the window')
    want = f"Of the {len(wm)} members with Anthropic-employee gifts dated April 29 to May 11, 2026, Mast’s ${mw:,.0f} is the most; next, {wm[1]['name']}, ${float(wm[1]['usd']):,.0f}."
    if want not in TX['2']: p.append('window sentence differs from window_members.tsv')
    return p
check('C20', 'card 2: Mast largest of the window members, by script (V24)', c20, lambda: True)
def c21(planted):
    svg = (B / 'hfac-2.html').read_text()
    sq = [(float(x), float(y)) for x, y in re.findall(r'data-pac="[^"]+"><rect x="([\d.]+)" y="([\d.]+)"', svg)]
    if planted: sq = [sq[0], (sq[0][0] + 2, sq[0][1])]
    if len(sq) != 2: return [('pac markers', len(sq))]
    (x1, y1), (x2, y2) = sq
    return [] if (abs(x1 - x2) > 7 or abs(y1 - y2) > 7) else [('pac markers overlap', sq)]
check('C21', 'card 2: the two PAC markers do not merge', c21, lambda: True)
def c22(planted):
    t7 = TX['7'] if not planted else TX['7'].replace('job title as filed', 'occupation as filed')
    p = [] if 'Giver, job title as filed' in t7 else ['card 7 head (V14)']
    if 'Names and job titles as filed (on four of Mast’s lines the title is in the employer field)' not in TX['8']: p.append('card 8 givers line (V14)')
    return p
check('C22', 'job title as filed, swapped lines marked (V14)', c22, lambda: True)
def c23(planted):
    fd = rd(T / 'anthropac_first_day.tsv'); cz = rd(T / 'anthropac_dates_census.tsv')[0]
    if planted: fd = fd[:-1]
    words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    want = (f"{FMT2['dlong'](cz['first_date'])} is the first date AnthroPAC reported sending any gift; it reported {words[len(fd)]} that day, to "
            + ', '.join(r['name'] for r in fd) + '.')
    p = [] if want in TX['3'] else ['first-date line differs from anthropac_first_day.tsv (V25)']
    if 'Independently audited; v5.' not in TX['3']: p.append('footer')
    return p
check('C23', 'card 3: AnthroPAC first sending date and its batch, by script (V25); v3 footer', c23, lambda: True)


# ---- v4 check: card 4 counts by the companion rule
def c24(planted):
    cc = {}
    for r in rd(HERE.parents[2] / 'bills' / 'companion_counts.tsv'):
        cc.setdefault(r['bill'], r)
    p = []
    html_ = (B / 'hfac-4.html').read_text()
    if planted: html_ = html_.replace('<span class="bn">H.R. 3447</span>', '<span class="bn">H.R. 3447</span>', 1).replace('>5</td></tr><tr><td><span class="bn">H.R. 8170', '>3</td></tr><tr><td><span class="bn">H.R. 8170', 1)
    for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
        want = int(cc[b]['a_either']) if b in cc else 0
        m = re.search(re.escape(f'<span class="bn">{b}</span>') + r'.*?<td class="[az]">(\d+)</td></tr>', html_, re.S)
        if not m or int(m.group(1)) != want: p.append((b, m.group(1) if m else None, want))
    u = set()
    for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170'):
        u |= set(cc[b]['a_uuids_own'].split()) | set(cc[b]['a_uuids_companion_only'].split())
    m = re.search(r'each counted once</td><td class="a">(\d+)</td>', html_)
    if not m or int(m.group(1)) != len(u): p.append(('union', m.group(1) if m else None, len(u)))
    return p
check('C24', 'card 4 counts equal the companion-rule counts (control: v3 printed H.R. 3447 as 3)', c24, lambda: True)

# ---- v5 checks (cross-check xcheck-20261130: X01, X20); each control is the v4 build, which must fail
V4 = HERE / 'build-v4' / 'cards_text.tsv'
def c25(planted):
    tx = {c['card']: c['text'] for c in (rd(V4) if planted else cards)}
    ps = rd((HERE / 'tables-v4' if planted else T) / 'pair_summary.tsv')
    lm = rd((HERE / 'tables-v4' if planted else T) / 'landmarks.tsv')
    p = []
    if 'Nov. 4, 2026 Joint letter (released Nov. 5): briefing Nov. 18' not in tx['2']: p.append('card 2: Nov. 4 joint letter row (briefing Nov. 18) missing')
    if 'Nov. 12, 2026 Second letter: Dec. 1 interview or subpoena' not in tx['2']: p.append('card 2: Nov. 12 letter row missing')
    for k, t in tx.items():
        u = unq(t)
        if re.search(r'Nov\. 5 (?:&|and) Nov\. 12', u): p.append((k, 'merged Nov. 5 & Nov. 12 letters'))
        if re.search(r'(?<!joint )\bfirst letter\b', u): p.append((k, 'first letter without "joint"'))
        if 'released Nov. 5' in u and 'Dec. 1' in u[u.index('released Nov. 5'):u.index('released Nov. 5') + 40]: p.append((k, 'Dec. 1 credited to the Nov. 5 letter'))
    if 'dated Nov. 4 and released Nov. 5, asked for a closed-door briefing on Nov. 18' not in tx['8']: p.append('card 8 interview source')
    if any('Nov. 5 and Nov. 12 letters' in r['dec1_role'] for r in ps): p.append('pair_summary dec1_role merges the letters')
    l4 = [r for r in lm if r['date'] == '2026-11-04']
    if len(l4) != 1: p.append('no landmark dated Nov. 4')
    else:
        pg = norm((PG / 'txt' / (l4[0]['page'] + '.txt')).read_text())
        if 'November 4, 2026' not in pg or 'November 18, 2026, to brief our committees' not in pg or 'December 1' in pg: p.append('Nov. 4 letter page')
    return p
check('C25', 'the two joint letters apart: Nov. 4 (released Nov. 5) briefing Nov. 18; Nov. 12 interview or subpoena (X01; control: v4 build)', c25, lambda: True)
def c26(planted):
    t6 = rd(V4)[5]['text'] if planted else TX['6']
    # an independent read of the station files: orders' totals and invoice spot lines, summed here, not from facts
    od, iv = [], []
    for f in sorted(PG.glob('fcc-*-order-*.txt')):
        t = re.sub(r'\s+', ' ', f.read_text(errors='replace')); m = re.search(r'(?:Grand Total:|Totals) (\d+) \$([\d,]+\.\d\d)', t); od.append((int(m.group(1)), float(m.group(2).replace(',', ''))))
    for f in sorted(PG.glob('fcc-*-invoice-*.txt')):
        raw = f.read_text(errors='replace'); n = sum(1 for l in raw.splitlines() if 'PFA26FL21TV01H' in l)
        g = re.search(r'Gross Total \$?([\d,]+\.\d\d)', re.sub(r'\s+', ' ', raw)); iv.append((n, float(g.group(1).replace(',', ''))))
    want = (f'{sum(a for a, _ in od)} TV spots ordered (${sum(b for _, b in od):,.0f}), {sum(a for a, _ in iv)} aired (${sum(b for _, b in iv):,.0f}), Aug. 23–30')
    p = [] if want in t6 else [('card 6 TV line', want)]
    if (len(od), len(iv)) != (5, 4): p.append(('station files', len(od), len(iv)))
    src = {r['file']: r['sha256'] for r in rd(PG / 'SOURCES.tsv')}
    import hashlib
    for f in list(PG.glob('fcc-*.txt')) + [PG / 'hfac-letter-huang-20261104.txt', PG / 'hfac-letter-huang-20261104.pdf']:
        if src.get(f.name) != hashlib.sha256(f.read_bytes()).hexdigest(): p.append(('sha256', f.name))
    return p
check('C26', 'card 6: Public First Action TV spots equal the stations\' files, re-read here (X20; control: v4 build); new pages in SOURCES.tsv with sha256', c26, lambda: True)

# C11 writes
def c11(planted):
    after = {p: p.stat().st_mtime for p in HERE.rglob('*') if p.is_file() and OUT not in p.parents}
    if planted: after = dict(after); after[HERE / 'planted.txt'] = time.time()
    return [str(p) for p, m in after.items() if p not in before or before[p] != m]
check('C11', 'nothing written outside the output folder', c11, lambda: True)

with open(OUT / 'checks_result.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['check', 'what', 'result', 'problems', 'control', 'detail']); w.writerows(RES)
for r in RES: print('\t'.join(map(str, r)))
print(f'checks: {len(RES)}, FAIL {sum(1 for r in RES if r[2] != "PASS")}')
