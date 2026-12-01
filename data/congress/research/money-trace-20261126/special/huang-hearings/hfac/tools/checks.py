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
ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(B / 'checks')); ap.add_argument('--plant-fail', action='store_true'); A = ap.parse_args()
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
ALLC = rd(B / 'cards_text.tsv'); nums = rd(B / 'card_numbers.tsv')
# v9: the lobbyist card (physical card 5) was inserted after card 4. Checks written for the v8 order read the other eight cards under their v8 numbers
# (physical 6-9 -> 5-8), so each keeps its meaning and its control; checks over every card (numbers, quotations, sizes, headlines, footers) read ALLC.
LOBBY = '5'
def logical(cs):
    out = []
    for c in cs:
        if c['card'] == LOBBY: continue
        n = int(c['card']); out.append(dict(c, card=str(n - 1 if n > int(LOBBY) else n)))
    return out
cards = logical(ALLC)
def PH(n): n = int(n); return str(n + 1 if n >= int(LOBBY) else n)   # a v8 card number -> its card (file) in this build

MM0 = HERE.parents[2]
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
FMT2['my'] = lambda s: f'{MON[date.fromisoformat(str(s)).month - 1]} {date.fromisoformat(str(s)).year}'; FMT2['usd2'] = FMT['usd2']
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
    cs = [dict(c) for c in ALLC]; ns = [dict(n) for n in nums]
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
    p = []; texts = [c['text'] for c in ALLC]
    if planted: texts = texts + ['“Huang agreed to testify in public on Dec. 1”']
    for t in texts:
        for q in quotes_of(t):
            for piece in q.split('…'):   # v6: a cut quotation is checked piece by piece around its ellipses
                qq = norm(piece.replace('[W]e', 'we')).strip().rstrip('.,').strip()
                if qq and qq not in CORPUS: p.append(q[:60])
    return p
check('C3', 'quotations word for word in saved pages or posts', c3, lambda: True)

# C4 personal detail
ADDR = re.compile(r'\b\d{2,5}\s+[A-Z][a-z]+\s+(?:Street|St\.|Avenue|Ave\.|Road|Rd\.|Boulevard|Blvd\.|Lane|Drive|Dr\.)|[\w.]+@[\w.]+\.\w+|\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}')
def c4(planted):
    texts = [c['text'] for c in ALLC] + (['Write to 535 Mission Street or call 415-555-0100'] if planted else [])
    return [m.group(0) for t in texts for m in ADDR.finditer(t)]
check('C4', 'no street address, email or phone', c4, lambda: True)

# C5 sizes
from PIL import Image
def c5(planted):
    pngs = sorted(B.glob('hfac-*.png')); p = []
    sizes = [Image.open(x).size for x in pngs]
    if planted: sizes = sizes + [(1290, 3420)]
    if not (1 <= len(ALLC) <= 10) or len(pngs) != len(ALLC): p.append(('count', len(ALLC), len(pngs)))
    p += [s for s in sizes if s[0] != 1290 or s[1] > 3300]
    for x in pngs:
        if x.stat().st_mtime < (B / f'{x.stem}.html').stat().st_mtime - 1: p.append(('png older than html', x.name))
    return p
check('C5', 'card count <= 10; PNGs 1290 wide, <= 3300 tall, newer than their HTML', c5, lambda: True)

# C6 headlines
def c6(planted):
    st = rd(HERE / 'story.tsv'); hs = [c['headline'] for c in ALLC]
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
    bl = [b for b in rd(B / 'bar_labels.tsv') if b['card'] == '1']; we = {(r['member'], {'his campaign': 'campaign', 'his leadership PAC': 'lpac', 'party committee': 'party'}[r['recipient_kind']]): float(r['usd']) for r in rd(T / 'where_ended.tsv')}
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
    # v7 (rule 1): the bills card states Nvidia's side; its counts equal the nvidia session's LD-2 rows (sha256 pinned), recounted here from those rows
    import hashlib
    html_ = ((HERE / 'build-v6' / 'hfac-4.html') if planted else (B / f'hfac-{PH(5)}.html')).read_text()
    nin = rd(T / 'nvidia_session_input.tsv')[0]; p = []
    if hashlib.sha256(Path(nin['path']).read_bytes()).hexdigest() != nin['sha256']: p.append('nvidia rows changed since the build')
    nv = rd(Path(nin['path'])); appr = ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683'); cnt = {}
    for b in appr + ('H.R. 6879',):
        cnt[b] = len({r['uuid'] for r in nv if r['side'] == 'nvidia' and r['bill'] == b})
        m = re.search(re.escape(f'<span class="bn">{b}</span>') + r'.*?data-side="nvidia">(\d+)</td>', html_, re.S)
        if not m or int(m.group(1)) != cnt[b]: p.append((b, m.group(1) if m else None, cnt[b]))
    words = ['zero', 'one', 'two', 'three', 'four', 'five']
    n_ap = sum(1 for b in appr if cnt[b]); both = sum(1 for b in appr if cnt[b] and F[b.replace('H.R. ', 'hr') + '_a_either'])
    h = (rd(HERE / 'build-v6' / 'cards_text.tsv')[3] if planted else cards[4])['headline']
    if f'Nvidia’s name {words[n_ap]}, {words[both]} the same' not in h: p.append(('bills headline lacks Nvidia', h[-60:]))
    return p
check('C13', 'bills card: Nvidia\'s counts equal the nvidia session\'s LD-2 rows (pinned) and its headline states them (rule 1; control: the v6 build)', c13, lambda: True)
def c14(planted):
    pac = rd(T / 'anthropac.tsv')
    if planted: pac = [dict(pac[0], date=pac[0]['receipt_date'])] + pac[1:]
    p = []
    for r in pac:
        if r['date'] == r['receipt_date']: p.append((r['member'], 'PAC date equals the receipt date, not the PAC report date (R199)'))
        d = FMT2['dlong'](r['date'])
        if d not in TX['1'] or (r['member'] == 'meeks' and d not in TX['4']): p.append((r['member'], d, 'PAC report date not printed'))
    rule = 'PAC gifts are dated the day the PAC reported sending them; individuals’ gifts the day the committee reported receiving them'
    if rule not in TX['4'] or rule not in TX['8']: p.append('date rule not stated (R199)')
    if 'the day Anthropic’s PAC gave him' in TX['4'] and 'A record shows dates, not a motive.' not in TX['4']: p.append('same-day line without the fairness line')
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
    return p
check('C16', 'card 6: restriction line, Hudson quote ends kept, no days-before construction', c16, lambda: True)
def c17(planted):
    t = TX['1'] if not planted else TX['1'].replace('to confirm by Nov. 13 “or a subpoena', 'to appear “or a subpoena')
    p = [] if 'to confirm by Nov. 13 “or a subpoena will be issued.”' in t else ['subpoena line (A013)']
    t2 = TX['2'] if not planted else TX['2'].replace('as invited (who attended is not shown)', 'with tech firms')
    if 'Committee’s Silicon Valley gathering, as invited (who attended is not shown)' not in t2: p.append('card 2 key row 6: as invited, attendance not shown (A020, r3)')
    t3 = TX['3'] if not planted else TX['3'].replace('employer or occupation field', 'employer')
    if 'employer or occupation field' not in t3: p.append('employer as filed (A086)')
    t1 = TX['1'] if not planted else TX['1'].replace('to the NRCC, by its own report', 'to the NRCC')
    if 'to the NRCC, by its own report' not in t1: p.append('NRCC by its own report (A008, r3 n2)')
    return p
check('C17', 'subpoena line, gathering as invited with attendance not shown, employer field, NRCC by its own report', c17, lambda: True)
def c18(planted):
    pg = (PG / 'txt' / 'banking-huang-hearing-notice.html.txt').read_text(errors='replace')
    if planted: pg = pg.replace('December 3, 2026', 'December 4, 2026')
    return [] if ('December 3, 2026' in pg and 'Jensen Huang' in pg and 'Dec. 3' in TX['3']) else ['Banking notice does not give Dec. 3 (A087)']
check('C18', 'Senate Banking Dec. 3 from the committee notice (A087)', c18, lambda: True)


# ---- v3 checks (audit-v2 dispositions)
def c19(planted):
    texts = {c['card']: c['text'] for c in ALLC}
    if planted: texts['3'] = texts['3'] + ' A record shows dates, not a motive.'
    return [(k, t.count('A record shows dates, not a motive')) for k, t in texts.items() if t.count('A record shows dates, not a motive') != 1]
check('C19', 'the fairness line once per card (V26)', c19, lambda: True)
def c20(planted):
    wm = rd(T / 'window_members.tsv'); p = []
    if planted: wm = wm[:1] + [dict(wm[1], usd='53000.00')] + wm[2:]
    g = rd(T / 'gifts.tsv'); mw = sum(float(x['usd']) for x in g if x['member'] == 'mast' and '2026-04-29' <= x['date'] <= '2026-05-11')
    if max(wm, key=lambda r: float(r['usd']))['member'] != 'mast' or abs(float(wm[0]['usd']) - mw) > .01: p.append('Mast not the largest in the window')
    # v7: the House comparison, recomputed from window_members.tsv and M/rankings.tsv chamber (not from window_house.tsv)
    ch = {r['key']: r['chamber'] for r in rd(MM0 / 'rankings.tsv')}
    cand = {r['key'] for r in rd(MM0 / 'rankings.tsv') if r.get('is_candidate') == 'yes'}   # v9 (r4 read_n): the 433 serving members only; a candidate is not one of them
    wh = [r for r in wm if ch.get(r['member']) == 'H' and r['member'] not in cand]
    if wh[0]['member'] != 'mast' or any(float(r['usd']) >= mw for r in wh[1:]): p.append('Mast not the largest House member in the window')
    want = (f"{len(wh)} had such gifts in those days; next to Mast’s ${mw:,.0f}, {wh[1]['name']}’s ${float(wh[1]['usd']):,.0f}.")
    if want not in TX['2']: p.append('window sentence differs from the House comparison')
    if f"no other House member’s committees got over ${float(wh[1]['usd']):,.0f} from people who list Anthropic as their employer" not in cards[1]['headline']: p.append('card 2 headline comparison')
    return p
check('C20', 'card 2: Mast largest of the House members in the 13 days, by script from window_members.tsv and rankings.tsv (V24, r3)', c20, lambda: True)
def c21(planted):
    svg = (B / 'hfac-2.html').read_text()
    sq = [(float(x), float(y)) for x, y in re.findall(r'data-pac="[^"]+"><rect x="([\d.]+)" y="([\d.]+)"', svg)]
    if planted: sq = [sq[0], (sq[0][0] + 2, sq[0][1])]
    if len(sq) != 2: return [('pac markers', len(sq))]
    (x1, y1), (x2, y2) = sq
    return [] if (abs(x1 - x2) > 7 or abs(y1 - y2) > 7) else [('pac markers overlap', sq)]
check('C21', 'card 2: the two PAC markers do not merge', c21, lambda: True)
def c22(planted):
    t7 = TX['3'] if not planted else TX['3'].replace('job title as filed', 'occupation as filed')
    p = [] if 'Giver, job title as filed' in t7 else ['givers card head (V14)']
    if 'his campaign committee filed “Anthropic” in the occupation field and the job title in the employer field' not in TX['8']: p.append('card 8 swapped-lines line (V14; v8: the Givers paragraph was cut for height, the Money paragraph carries it)')
    return p
check('C22', 'job title as filed, swapped lines marked (V14)', c22, lambda: True)
def c23(planted):
    fd = rd(T / 'anthropac_first_day.tsv'); cz = rd(T / 'anthropac_dates_census.tsv')[0]
    if planted: fd = fd[:-1]
    words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    want = (f"{FMT2['dlong'](cz['first_date'])} is the first date Anthropic’s PAC reported sending any gift. Its own report lists ")
    p = [] if (want in TX['4'] and ', '.join(r['name'] for r in fd) in TX['4'] and f"{words[len(fd)]} to members" in TX['4']) else ['first-date line differs from anthropac_first_day.tsv (V25)']
    return p
check('C23', 'every-gift card: AnthroPAC first sending date and its members, by script (V25)', c23, lambda: True)


# ---- v4 check: card 4 counts by the companion rule
def c24(planted):
    cc = {}
    for r in rd(HERE.parents[2] / 'bills' / 'companion_counts.tsv'):
        cc.setdefault(r['bill'], r)
    p = []
    html_ = (B / f'hfac-{PH(5)}.html').read_text()
    if planted: html_ = re.sub(r'(<span class="bn">H\.R\. 3447</span>.*?data-side="anthropic">)5<', r'\g<1>3<', html_, count=1, flags=re.S)   # the v3 card's 3 for H.R. 3447
    for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
        want = int(cc[b]['a_either']) if b in cc else 0
        m = re.search(re.escape(f'<span class="bn">{b}</span>') + r'.*?data-side="anthropic">(\d+)</td>', html_, re.S)
        if not m or int(m.group(1)) != want: p.append((b, m.group(1) if m else None, want))
    u = set()
    for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170'):
        u |= set(cc[b]['a_uuids_own'].split()) | set(cc[b]['a_uuids_companion_only'].split())
    m = re.search(r'each report counted once</td><td class="a" data-side="anthropic">(\d+)</td>', html_)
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
    t6 = rd(V4)[7]['text'] if planted else TX['8']   # v7: the full TV line is on card 8 (card 6 keeps the aired spots); control: the v4 card 8
    # an independent read of the station files: orders' totals and invoice spot lines, summed here, not from facts
    od, iv = [], []
    for f in sorted(PG.glob('fcc-*-order-*.txt')):
        t = re.sub(r'\s+', ' ', f.read_text(errors='replace')); m = re.search(r'(?:Grand Total:|Totals) (\d+) \$([\d,]+\.\d\d)', t); od.append((int(m.group(1)), float(m.group(2).replace(',', ''))))
    for f in sorted(PG.glob('fcc-*-invoice-*.txt')):
        raw = f.read_text(errors='replace'); n = sum(1 for l in raw.splitlines() if 'PFA26FL21TV01H' in l)
        g = re.search(r'Gross Total \$?([\d,]+\.\d\d)', re.sub(r'\s+', ' ', raw)); iv.append((n, float(g.group(1).replace(',', ''))))
    want = (f'{sum(a for a, _ in od)} TV spots ordered (${sum(b for _, b in od):,.0f} gross); invoices show {sum(a for a, _ in iv)} aired (${sum(b for _, b in iv):,.0f}), Aug. 23–30')
    want4 = (f'{sum(a for a, _ in od)} TV spots ordered (${sum(b for _, b in od):,.0f}), {sum(a for a, _ in iv)} aired (${sum(b for _, b in iv):,.0f}), Aug. 23–30')   # the v5 wording (control: the v4 build lacks both)
    p = [] if want in t6 else [('card 8 TV line', want)]
    if not planted and f'and {sum(a for a, _ in iv)} local TV spots (${sum(b for _, b in iv):,.0f} as invoiced)' not in TX['6']: p.append('card 6 aired spots')
    if (len(od), len(iv)) != (5, 4): p.append(('station files', len(od), len(iv)))
    src = {r['file']: r['sha256'] for r in rd(PG / 'SOURCES.tsv')}
    import hashlib
    for f in list(PG.glob('fcc-*.txt')) + [PG / 'hfac-letter-huang-20261104.txt', PG / 'hfac-letter-huang-20261104.pdf']:
        if src.get(f.name) != hashlib.sha256(f.read_bytes()).hexdigest(): p.append(('sha256', f.name))
    return p
check('C26', 'card 6: Public First Action TV spots equal the stations\' files, re-read here (X20; control: v4 build); new pages in SOURCES.tsv with sha256', c26, lambda: True)


# ---- v6 checks (round R200: Meeks's rank; checks' exit status; card 6 re-read; plain words). Controls: the v5 build (build-v5/, story-v5.tsv, tables-v5/) or planted data.
MM = HERE.parents[2]
V5 = HERE / 'build-v5'
def cards_of(planted): return {c['card']: c for c in (rd(V5 / 'cards_text.tsv') if planted else cards)}
def c27(planted):
    rk = {r['key']: r for r in rd(MM / 'rankings.tsv')}; cs = cards_of(planted); p = []
    st = rd(HERE / ('story-v5.tsv' if planted else 'story.tsv')); ps = {r['key']: r for r in rd((HERE / 'tables-v5' if planted else T) / 'pair_summary.tsv')}
    for m, nm in (('mast', 'Mast'), ('meeks', 'Meeks')):
        want = rk[m]['rank_counted']
        if ps[m]['rank_counted'] != want or not ps[m]['rank_text'].startswith(f'#{want} '): p.append(('pair_summary', m, ps[m]['rank_counted'], want))
    t1 = cs['1']['text']
    got = re.findall(r'#(\d+)(?: \(tied\))? of all \d+ House members', t1)
    if got != [rk['mast']['rank_counted'], rk['meeks']['rank_counted']]: p.append(('card 1 ranks', got))
    for c in cs.values():
        for n in re.findall(r'#(\d+)\b', unq(c['text'])):
            if n not in (rk['mast']['rank_counted'], rk['meeks']['rank_counted']): p.append(('stray rank', c['card'], n))
    m = re.search(r'#(\d+) and #(\d+) of 433', st[0]['the_one_point'])
    if not m or [m.group(1), m.group(2)] != [rk['mast']['rank_counted'], rk['meeks']['rank_counted']]: p.append('story.tsv ranks')
    return p
check('C27', 'every printed rank (cards, story.tsv, pair_summary.tsv) equals M/rankings.tsv rank_counted (R200: Meeks #13; control: the v5 build prints #12)', c27, lambda: True)
def c28(planted):
    ra = rd(MM / 'reattributions_applied.tsv'); p = []
    trans = {r['tran'] for r in ra}
    d = rd(B / 'dots.tsv'); g = rd(T / 'gifts.tsv')
    if planted: d = d + [{'member': 'meeks', 'date': '2025-05-14', 'usd': '3500.00', 'filing_tran': '13148552', 'shape': 'dot'}]
    p += [('reattributed line drawn in this set', x['filing_tran']) for x in d if x['filing_tran'] in trans or x['filing_tran'].split('.')[-1] in trans]
    p += [('reattributed line counted in this set', x['filing_tran']) for x in g if x['filing_tran'].split('.')[-1] in trans]
    p += [('reattribution names a member of this set', r['member']) for r in ra if r['member'] in ('mast', 'meeks')]
    rk = {r['key']: r for r in rd(MM / 'rankings.tsv')}
    for m in ('mast', 'meeks'):
        s_ = sum(float(x['usd']) for x in d if x['member'] == m)
        if abs(s_ - float(rk[m]['counted'])) > .01 or len({x['person_key'] for x in g if x['member'] == m}) != int(rk[m]['people']): p.append(('totals differ from rankings.tsv', m, s_))
    if not any(r['member'] == 'khanna' and r['kind'] == 'reattributed_in' for r in ra): p.append('R200 table lacks the Khanna lines (the check would be blind)')
    return p
check('C28', 'R200: no reattributed line belongs to this set (none drawn or counted; dots sum to rankings.tsv; control: a Khanna reattributed line planted as a dot)', c28, lambda: True)
def c29(planted):
    cs = cards_of(planted); p = []
    allt = {k: unq(c['text']) for k, c in cs.items()}
    for k, t in allt.items():
        for m in re.finditer(r'Anthropic(?:’s)? employees?|Anthropic-employee|Anthropic employee’s', t): p.append(('employee wording', k, m.group(0)))
        for m in re.finditer(r'\.tsv\b|\.csv\b|\.py\b|\bR\d{3}\b|repository|nvidia project|\bv\d\b|bills/|three-chairmen|the project|BILLSTATUS|Independently audited|LD-20?3?\b', t): p.append(('internal label', k, m.group(0)))
        if 'China Select Committee' in t or 'China and Intelligence committees' in t: p.append(('China committee name', k))
    order = [allt[str(i)] for i in range(1, len(allt) + 1)]
    for term, defn in (('ranking member', 'Ranking member: the minority party’s senior member on a committee'),
                       ('leadership PAC', 'Leadership PAC: a member’s own political committee, apart from his campaign'),
                       ('joint fundraising committee', 'Joint fundraising committee (it splits gifts among committees)'),
                       ('people who list Anthropic as their employer', 'People who list Anthropic as their employer: Anthropic in the employer field of the FEC filing or, on four of Mast’s lines ($14,000), in the occupation field'),
                       ('AnthroPAC', 'Anthropic’s PAC (AnthroPAC): the company’s political action committee'),
                       ('NRCC', 'NRCC: the National Republican Congressional Committee')):
        first = next((i for i, t in enumerate(order) if term.lower() in t.lower()), None)
        if first is None or defn not in order[first]: p.append(('term not defined at first use', term, first))
    full = 'House Select Committee on the Chinese Communist Party (CCP; the China committee)'
    if full not in allt['1'] or sum(t.count('Select Committee on the') for t in order) != 1: p.append('China committee and CCP: one full mention on card 1, then "the China committee"')
    sw = 'his campaign committee filed'
    if not (sw in allt['3'] and 'occupation field' in allt['3'] and sw in allt['8']): p.append('the four occupation-field lines not stated on the givers card and card 8')
    return p
check('C29', 'plain words: "people who list Anthropic as their employer"; terms defined at first use; no internal labels; one name for the China committee; occupation-field lines on cards 7 and 8 (control: the v5 build)', c29, lambda: True)
def c30(planted):
    texts = [c['text'] for c in ALLC] + [c['headline'] for c in ALLC]
    if planted: texts = texts + ['“Chairman Mast hosted a full-committee, closed door roundtable with Anthropic CEO and Co-Founder Dario Amodei”']
    p = []
    for t in texts:
        for q in re.findall(r'“([^”]+)”', t):
            q0 = q.strip()
            if len(q0.split()) < 4: continue
            pieces = [x.strip() for x in q0.split('…') if x.strip()]
            if not pieces: continue
            head, tail = norm(pieces[0]).rstrip('.,'), norm(pieces[-1]).rstrip('.,')
            i = CORPUS.find(head); j = CORPUS.find(tail)
            if i < 0 or j < 0: continue   # C3 reports quotations not found
            pre = CORPUS[:i].rstrip(); rest = CORPUS[j + len(tail):].lstrip()
            whole_post = [norm(v) for v in PT.values()]
            cut_start = bool(pre) and not (pre[-1] in '.?!"\'|:>/–-' or pre.endswith('. . .')) and not any(v.startswith(head) for v in whole_post)
            cut_end = bool(rest) and (rest[0].isalnum() or rest[0] in ';-' or (rest[0] == ',' and rest[1:2] != '"'))
            woven = q0[0].islower()   # a fragment set in the card's own sentence (the sibling sets' rule)
            if cut_start and not woven and not q0.startswith('…'): p.append(('start', q0[:50]))
            if cut_end and not woven and not q0.rstrip('.,').endswith('…'): p.append(('end', q0[:50]))
            if woven and q0.startswith('…') is False and cut_end and t.find('“' + q) > 0 and t[t.find('“' + q) - 2:t.find('“' + q)].strip() in (':',): p.append(('fragment after a colon, cut', q0[:50]))
    return p
check('C30', 'cut quotations carry an ellipsis where cut (headlines too; woven lowercase fragments excepted, not after a colon)', c30, lambda: True)
def c31(planted):
    cs = cards_of(planted); p = []
    k1 = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (PG / 'nvda-20261111-8k.htm').read_text(errors='replace'))))
    k2 = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (PG / 'nvda-20261122-8k.htm').read_text(errors='replace'))))
    if not re.search(r'On November 11, 2026, the Board of Directors, or the Board, of NVIDIA Corporation accepted the resignation of Jen-Hsun Huang', k1): p.append('8-K Nov. 11 text')
    if not re.search(r'On November 22, 2026, the Board of Directors of NVIDIA Corporation reinstated Jen-Hsun Huang', k2): p.append('8-K Nov. 22 text')
    refs = ('Ranking Member and Chairman', 'have confirmed they will appear', 'should not replace a public hearing')   # quotations from the Nov. 23 and Nov. 24 statements, both about the reinstatement
    for k, c in cs.items():
        if k == '8': continue
        if any(r in c['text'] for r in refs):
            if not re.search(r'accepted Huang’s resignation as [^;]*on Nov\. 11, 2026, and reinstated him on Nov\. 22', c['text']): p.append(('no dated resignation line', k))
    return p
check('C31', 'a dated resignation (Nov. 11) and reinstatement (Nov. 22) line from the 8-Ks on every card quoting the Nov. 23 or Nov. 24 statements (control: the v5 build)', c31, lambda: True)
def c32(planted):
    t6 = cards_of(planted)['6']['text']; p = []
    # independent read: the Google entry's zip codes against the Census district table (FL-21 = GEOID 1221), and the release's stated and listed counts
    a = [r for r in csv.DictReader(open(PG / 'repo-google-political-ads-pfa-20260916.csv', newline='', encoding='utf-8')) if '33403,Florida' in r['Geo_Targeting_Included']][0]
    zips = set(re.findall(r'(\d{5}),Florida', a['Geo_Targeting_Included'])); cd = {}
    for r in csv.DictReader(open(PG / 'census-tab20_cd11920_zcta520_natl.txt', newline='', encoding='utf-8-sig'), delimiter='|'):
        if r['GEOID_ZCTA5_20'] in zips and int(r['AREALAND_PART'] or 0) > 0: cd.setdefault(r['GEOID_ZCTA5_20'], set()).add(r['GEOID_CD119_20'])
    inn = sum(1 for z in zips if '1221' in cd.get(z, ())); whole = sum(1 for z in zips if cd.get(z) == {'1221'})
    t8 = rd(V5 / 'cards_text.tsv')[7]['text'] if planted else TX['8']
    if f'aimed at {len(zips)} zip codes, each wholly or partly in his district' not in t6 or inn != len(zips): p.append(('zip codes', len(zips), inn, whole))
    if f'all are wholly or partly in his district ({whole} wholly)' not in t8: p.append(('zip codes on card 8', whole))
    pt = re.sub(r'\s+', ' ', (PG / 'txt' / 'pfa-consensus-20260717.html.txt').read_text(errors='replace'))
    seg = pt[pt.index('Over the next month'):pt.index('“The loudest voices')]
    n_list = len(re.findall(r'Rep\. [^,]+, [A-Z]{2}-\d\d', seg)); n_stated = re.search(r'records of (\d+) Republican', seg).group(1)
    if f'the records of {n_stated} Republicans and lists {n_list}, Mast among them' not in t8: p.append(('release count', n_stated, n_list))
    if 'Anthropic announced $20 million for the group on Feb. 12, 2026' not in t8 or 'a group to which Anthropic announced $20 million in February and $20 million more on July 21' not in t6: p.append('Anthropic gifts as announced')   # v11 (r6 read_s 7)
    if 'invoices show' not in t8 or 'as invoiced' not in t6: p.append('aired = invoiced')
    return p
check('C32', 'ads as re-read: card 6 summary and card 8 detail (zip codes by the Census table, the release\'s 12 and its 11 names, gifts as announced, aired as invoiced; control: the v5 build)', c32, lambda: True)
V7CHECKS_MARK = True


# ---- v7 checks (reader round 3, audit-r3/dispositions.tsv). Controls: the v6 build (build-v6/, story-v6.tsv, tables-v6/) or the readers' planted copies.
V6 = HERE / 'build-v6'
def v6(): return {c['card']: c for c in rd(V6 / 'cards_text.tsv')}
def htmltext(pth): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<style>.*?</style>', '', pth.read_text(), flags=re.S))))
def c34(planted):
    # the planted faults of r3 are not in the build: each true text stands where the copy changed it, and no planted text is anywhere
    src = (lambda n: HERE / 'audit-r3' / ('copy_n' if n in ('1', '6') else 'copy_s') / f'hfac-{n}.html') if planted else None
    old_new = {'1': '1', '2': '2', '5': '7', '6': '6'}   # v6 card -> v7 card
    true = {'1': '#13 of all 433 House members', '2': 'A record shows dates, not a motive.', '5': 'appear for their transcribed interviews', '6': '$5,725'}
    bad = ['#11 of all', '$5,275', 'The timing shows what the money was meant to buy', 'appear for their hearings']
    p = []
    for old, new in old_new.items():
        t = htmltext(src(old) if planted else B / f'hfac-{PH(new)}.html')
        if true[old] not in t: p.append(('true text missing', new, true[old]))
        p += [('planted text present', new, b) for b in bad if b in t]
    return p
check('C34', 'the r3 readers\' planted faults are not in the build; their true texts stand (control: the planted copies)', c34, lambda: True)
def c35(planted):
    h = (v6()['2'] if planted else cards[1])['headline']; p = []
    acts = re.findall(r'Axios|gathering|invit|letter|bill|hearing|meeting|interview|trip|visit|vote', h)
    if acts: p.append(('act word in the gift headline', acts))
    g = rd(T / 'gifts.tsv'); mw = sum(float(x['usd']) for x in g if x['member'] == 'mast' and '2026-04-29' <= x['date'] <= '2026-05-11')
    if not h.startswith(f'${mw:,.0f} of Mast’s ${F["mast_usd"]:,.0f} is dated within 13 days, April 29 to May 11, 2026'): p.append('window numbers')
    return p
check('C35', 'card 2 headline: the gift-only point, no act beside the gifts (rule 1; control: the v6 headline)', c35, lambda: True)
def c36(planted):
    c = v6()['6'] if planted else cards[5]; p = []
    if re.search(r'\bGIFT\b|gift to either man', c['text']): p.append('a gift row on the contacts card')
    if re.search(r'before|after|months|days|gift', c['headline']): p.append(('headline sets a gift or a sequence', c['headline'][:60]))
    if not ('Amodei' in c['headline'] and 'Huang' in c['headline']): p.append('headline lacks the Nvidia meeting (rule 1)')
    if 'Mythos' in c['text'] and 'Mythos, an Anthropic AI model that finds security flaws in software' not in c['text']: p.append('Mythos not explained (v9: in plain words from Anthropic’s page)')
    return p
check('C36', 'contacts card: no gift row; headline without a gift, naming both closed-door meetings; Mythos explained (rule 1; control: the v6 build)', c36, lambda: True)
def c37(planted):
    t = v6()['3']['text'] if planted else TX['4']; jn = rd(T / 'anthropac_jun29.tsv'); p = []
    words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    mem = [r for r in jn if r['kind'] == 'member']; oth = [r['recipient_as_filed'] for r in jn if r['kind'] != 'member']
    # recount from the PAC's own file, not the table
    raw = [l.split('\x1c') for l in (PG / 'anthropac-1999114.fec').read_text(errors='replace').split('\n') if l.startswith('SB') and '\x1c20260629\x1c' in l]
    if len(raw) != len(jn): p.append(('PAC report lines', len(raw), len(jn)))
    want = f'Its own report lists {len(jn)} gifts that day: {words[len(mem)]} to members ('
    if want not in t: p.append('13 gifts line')
    if (', '.join(oth[:-1]) + ' and ' + oth[-1]) not in t or f'{words[len(oth)]} to other committees' not in t: p.append('the six other committees not named')
    if 'his campaign reports receiving it on July 14, 2026' not in t: p.append('receipt date line')
    return p
check('C37', 'every-gift card: the PAC\'s June 29 report (13 gifts: 7 to members, 6 to other committees, named) and the receipt date (rule 2; control: the v6 build)', c37, lambda: True)
def c38(planted):
    tx = {k: c['text'] for k, c in v6().items()} if planted else TX; p = []
    hit = [l for l in open(MM0 / 'filings' / 'C00075820' / '2000696.fec', encoding='utf-8', errors='replace') if 'SA12.29609109' in l.split('\x1c')[2:3] or l.split('\x1c')[2:3] == ['SA12.29609109']]
    if not hit or 'JFC ATTRIB: MAST VICTORY COMMITTEE' not in hit[0] or '3000.00' not in hit[0]: p.append('NRCC memo line not in file 2000696')
    for k, want in (('1', 'to the NRCC, by its own report'), ('4', 'whose own report names it as its share'), ('8', 'the NRCC’s own report lists it as its share of that gift (a memo line, FEC file 2000696)')):
        if want not in tx[k]: p.append(('NRCC wording', k))
    for k, t in tx.items():
        if re.search(r'attribut|no line names the gift', t): p.append(('derived NRCC wording', k))
    return p
check('C38', 'the NRCC $3,000 as the NRCC\'s own memo line names it (file 2000696), on cards 1, 4 and 8 (control: the v6 build)', c38, lambda: True)
def c39(planted):
    c = v6()['1'] if planted else cards[0]; p = []
    ng = rd(T / 'nvidia_gifts_check.tsv')
    if sum(int(r['lines_naming_anthropic']) for r in ng) == 0: p.append('Nvidia scan blind (no Anthropic line found)')
    if sum(int(r['lines_naming_nvidia']) for r in ng) != 0 or len(ng) != 6: p.append('Nvidia lines found')
    if f'gave ${F["pair_usd"]:,.0f} to the committees of the two House Foreign Affairs leaders' not in c['headline']: p.append('card 1 headline: given to their committees')
    if 'those who list Nvidia gave none' not in c['headline']: p.append('card 1 headline: Nvidia side, limited to people who list Nvidia as employer (rule 1; v9)')
    return p
check('C39', 'card 1 headline: given to their committees; Nvidia side from a scan of the six committees\' filings with its Anthropic control (control: the v6 build)', c39, lambda: True)
def c40(planted):
    st = rd(HERE / ('story-v6.tsv' if planted else 'story.tsv')); p = []
    if not st[2]['headline'].startswith('8 of the 13 givers'): p.append('givers card not third')
    i6 = next((i for i, r in enumerate(st) if 'closed doors in 2025' in r['headline'] or 'met Mast’s committee' in r['headline']), None)
    i5 = next((i for i, r in enumerate(st) if 'should not replace a public hearing' in r['headline']), None)
    if i6 is None or i5 is None or i5 < i6: p.append('words card not after the contacts card')
    return p
check('C40', 'story order: givers third; the words card after the contacts card (story.tsv; control: story-v6.tsv)', c40, lambda: True)
def c41(planted):
    cs = v6() if planted else {c['card']: c for c in cards}; order = [unq(cs[str(i)]['text']) for i in range(1, len(cs) + 1)]; p = []
    for term, expl in (('ITI', 'trade group'), ('Public First Action', 'Anthropic'), ('H.R. 6875', 'AI OVERWATCH')):
        i = next((k for k, t in enumerate(order) if term in t), None)
        if i is None: continue
        t = order[i]; j = t.index(term)
        if expl not in t[max(0, j - 160): j + 160]: p.append(('term not explained at first use', term, i + 1))
    for k, t in enumerate(order):
        if 'their committee approved' in t or 'their committee ' in t: p.append(('their committee', k + 1))
        for m in re.finditer(r'resignation as ([^;]+?) on Nov\. 11', t):
            if m.group(1) != 'president, chief executive and director': p.append(('Huang title form', k + 1, m.group(1)))
    t5 = cs['5']['text'] if not planted else cs['4']['text']
    for b, sname in (('H.R. 6875', 'S. 4456'), ('H.R. 3447', 'S. 1705'), ('H.R. 8170', 'S. 4281'), ('H.R. 2683', 'S. 3519')):
        if not re.search(re.escape(b) + r'(?:(?!H\.R\.).){0,200}?Senate version: ' + re.escape(sname), t5): p.append(('companion not beside its bill', b))
    return p
check('C41', 'plain words: ITI, Public First Action and H.R. 6875 explained at first use; "the committee"; one form of Huang\'s titles; each Senate companion beside its bill (control: the v6 build)', c41, lambda: True)
FOOT = 'Built Nov. 30, 2026. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders'
def c43(planted):
    cs = rd(V6 / 'cards_text.tsv') if planted else ALLC; p = []
    for c in cs:
        if FOOT not in c['text']: p.append(('footer', c['card']))
        if 'Independently audited' in c['text'] or re.search(r'\bv\d\b', c['text']): p.append(('version or audit label', c['card']))
    return p
check('C43', 'footer (rule 5) on every card; no version label or "Independently audited" (control: the v6 build)', c43, lambda: True)
def c44(planted):
    h = ((V6 if planted else B) / 'hfac-2.html').read_text(); p = []
    labs = re.findall(r'<text [^>]*font-weight="700"[^>]*>(\d{4})</text>', h)
    if labs != ['2025', '2026']: p.append(('axis years', labs))
    band = re.search(r'<rect (?:data-band="mast" )?x="[\d.]+" y="([\d.]+)" width="[\d.]+" height="([\d.]+)" fill="#C96442" fill-opacity="0.13"', h)
    if not band or float(band.group(1)) + float(band.group(2)) > 130: p.append(('window band reaches the landmark rows', band.groups() if band else None))
    return p
check('C44', 'card 2 figure: every axis year labelled; the window band covers only Mast\'s gift lane (rules 1, 9; control: the v6 figure)', c44, lambda: True)

# ---- v8 checks (round "Nvidia's side", audit-nvside/dispositions.tsv). Controls: the v7 build (build-v7/) unless stated.
V7 = HERE / 'build-v7'
def v7(): return {c['card']: c['text'] for c in rd(V7 / 'cards_text.tsv')}
NVN = HERE.parents[0] / 'nvidia-side-20261130'
def fecl(p): return [l.rstrip('\r').split('\x1c') for l in Path(p).read_text(encoding='latin-1').split('\n') if l.strip()]
def c45(planted):
    tx = v7() if planted else TX; p = []
    bm = {r['member']: r for r in rd(NVN / 'tables' / 'by_member.tsv')}; ct = {r['member']: r for r in rd(NVN / 'tables' / 'control_anthropic.tsv')}
    for m in ('mast', 'meeks'):
        if float(bm[m]['nvidia_counted_usd']) != 0: p.append((m, 'Nvidia-employer gifts not zero'))
        if abs(float(ct[m]['recomputed_usd']) - F[f'{m}_usd']) > .01: p.append((m, 'N control does not reproduce this set'))    # the code can see a hit
    thr = max(r['cov_through'] for r in rd(T / 'conduit_reports.tsv'))
    d = FMT2['dlong'](f'{thr[:4]}-{thr[4:6]}-{thr[6:]}')
    if f'People who list Nvidia as their employer: no gift to either man’s committees in their reports or among the gifts ActBlue and WinRed report passing on, through {d}' not in tx['1']: p.append('card 1 Nvidia-employer line')
    if 'lists carry no employer in the record and are counted for neither company' not in tx['1']: p.append('card 1 limit line (v9: the one small-gift sentence)')
    if f'the gifts ActBlue and WinRed report passing on, through {d}' not in tx['8']: p.append('card 8 Nvidia-employer line')
    return p
check('C45', 'Nvidia-employer gifts: $0 for both by N (its Anthropic control reproduces this set), conduits through their latest report, stated with its limit on cards 1 and 8', c45, lambda: True)
def c46(planted):
    tx = v7() if planted else TX; p = []
    f1 = fecl(PG / 'fec-nvpac-2009877.fec')[1]; f3 = fecl(PG / 'fec-nvpac-2022059.fec')
    if f1[0] != 'F1N' or f1[1] != 'C00960070' or 'NVIDIA Corporation' not in f1: p.append('Form 1')
    sb = [x for x in f3[2:] if x[0].startswith('SB')]
    if not sb: p.append('report has no Schedule B line: the read is blind')
    if any(x[0].startswith(('SB22', 'SB23', 'SB24')) for x in sb): p.append('NVPAC gave a gift')
    reg = FMT2['dlong'](f'{f1[14][:4]}-{f1[14][4:6]}-{f1[14][6:]}'); thr = FMT2['dlong'](f'{f3[1][14][:4]}-{f3[1][14][4:6]}-{f3[1][14][6:]}')
    if f'Nvidia’s PAC, registered {reg}, reported no gifts to candidates or committees through {thr[:-6]}' not in tx['4']: p.append('card 4 NVPAC line')
    if f'Nvidia’s PAC, registered {reg[:-6]}, reported none through {thr[:-6]}' not in tx['1']: p.append('card 1 NVPAC line')
    for k, t in tx.items():
        if re.search(r'Nvidia (?:has|had) no (?:PAC|political action committee)|no committee named for or connected to Nvidia', t): p.append(('claim of no Nvidia PAC', k))
    return p
check('C46', 'Nvidia\'s PAC: Form 1 date and its one report (no gift lines; the read sees its expense lines) as printed on cards 1 and 4; no claim that Nvidia has no PAC', c46, lambda: True)
def c47(planted):
    t = v7()['4'] if planted else TX['4']; p = []
    tp = rd(T / 'trade_pac_gifts.tsv')
    for r in tp:
        x = [y for y in fecl(PG / r['pac_file']) if len(y) > 20 and y[2] == r['tran']]
        if len(x) != 1 or x[0][0] != 'SB23' or abs(float(x[0][20]) - float(r['usd'])) > .01 or x[0][19] != r['date_sent'].replace('-', ''): p.append(('PAC line', r['pac_filing'], r['tran']))
        if r['pac_file_equals_archive_copy'] != 'yes' or not r['receipt_date']: p.append(('second copy or receipt missing', r['pac_filing']))
    def amt(pac, m): return sum(float(r['usd']) for r in tp if r['pac'] == pac and r['member'] == m)
    meeks = [r for r in tp if r['pac'] == 'sia' and r['member'] == 'meeks']
    want = (f'the Semiconductor Industry Association’s gave Mast ${amt("sia", "mast"):,.0f} (two gifts) and Meeks ${amt("sia", "meeks"):,.0f} ({FMT2["dlong"](meeks[0]["date_sent"])}); '
            f'ITI’s gave Mast ${amt("iti", "mast"):,.0f} (Anthropic left ITI in Sept. 2026); TechNet’s, which lists both companies, gave neither.')
    if want not in t: p.append('card 4 trade-group line')
    for g, nv, an in (('sia', True, False), ('iti', True, False), ('technet', True, True)):
        names = (PG / f'{g}-members.txt').read_text(encoding='utf-8').splitlines()
        if ('NVIDIA' in names) != nv or ('Anthropic' in names) != an: p.append(('member list', g))
    tg = {r['group']: r for r in rd(T / 'trade_groups.tsv')}
    if int(tg['technet']['sb_lines_nonmemo']) == 0 or int(tg['technet']['gifts_to_mast']) + int(tg['technet']['gifts_to_meeks']) != 0: p.append('TechNet read')
    return p
check('C47', 'trade groups\' PAC gifts re-read from each PAC\'s own filing (copy = archive copy; campaign receipt found), member lists, TechNet none with its read seeing lines; card 4 line (control: the v7 build)', c47, lambda: True)
def c48(planted):
    t = v7()['8'] if planted else TX['8']; p = []
    if re.search(r'audit', t, re.I): p.append('card 8 names an audit')
    if 'the words quoted were read against the scanned letter’s image' not in t: p.append('image read wording')
    li = rd(T / 'letter_image_read.tsv')
    if len(li) != 2 or any(r['read_against_image'][:3] != 'yes' or r['in_ocr_text'] != 'yes' for r in li): p.append('letter_image_read.tsv')
    for r in li:
        if norm(r['words']) not in norm(TX['1']): p.append(('quoted words not on card 1', r['words']))
    return p
check('C48', 'card 8: the Nov. 12 scan "read against the scanned letter\'s image" (recorded in letter_image_read.tsv), no "audit" (control: the v7 build)', c48, lambda: True)
def c49(planted):
    t = v7()['7'] if planted else TX['7']; p = []
    if re.search(r'came before|before anyone|\bbefore\b[^.]*\bgave\b|\bafter\b[^.]*\bgift', unq(t).replace('came after the reinstatement', '')): p.append('a before/after sentence between a gift and an act')
    want = f'Meeks’s letter is dated {FMT2["dlong"](F["meeks_letter_date"])}; the first gift to either man from people who list Anthropic as their employer, {FMT2["dlong"](F["pair_first"])}.'
    if want not in t: p.append('the two dated facts')
    if F['pair_first'] != min(r['date'] for r in rd(T / 'gifts.tsv')): p.append('first gift date')
    return p
check('C49', 'card 7: the July 2025 letter and the first gift as two dated facts, no before/after sentence (rule 1; control: the v7 build)', c49, lambda: True)
def c50(planted):
    src = rd(PG / 'SOURCES.tsv'); p = []
    if planted: src = [r for r in src if not r['file'].startswith('fec-siapac-1983907')]
    have = {r['file']: r['sha256'] for r in src}
    need = [r['pac_file'] for r in rd(T / 'trade_pac_gifts.tsv')] + ['fec-nvpac-2009877.fec', 'fec-nvpac-2022059.fec', 'sia-members.txt', 'iti-members.txt', 'technet-members.txt']
    for n in need:
        if n not in have: p.append(('not in SOURCES.tsv', n)); continue
        if __import__('hashlib').sha256((PG / n).read_bytes()).hexdigest() != have[n]: p.append(('sha256', n))
    for fn in ('tables/by_member.tsv', 'tables/pac_gifts.tsv', 'READ_SUMMARY.txt'):
        k = f'(not copied) nvidia-side-20261130/{fn}'
        if k not in have: p.append(('N file not cited', fn))
        elif __import__('hashlib').sha256((NVN / fn).read_bytes()).hexdigest() != have[k]: p.append(('N file changed since cited', fn))
    return p
check('C50', 'the round\'s new pages and the N files it cites are in pages/SOURCES.tsv with matching sha256 (control: a row removed)', c50, lambda: True)
# ---- v9 checks (reader round 4; both companies' lobbyists; the one small-gift sentence; stale shared fields). Controls: the v8 build (build-v8/, tables-v8/), the r4 planted copies, or planted data.
V8 = HERE / 'build-v8'
def v8(): return {c['card']: c for c in rd(V8 / 'cards_text.tsv')}
NOW = {c['card']: c for c in ALLC}
LB = HERE.parents[0] / 'lobbyists-both-20261130'
def c51(planted):
    # r4 read_n: card 2's footnote counts the 433 serving members only (Scott Wiener, a candidate, is not one); recomputed from window_members.tsv and rankings.tsv
    rk = {r['key']: r for r in rd(MM0 / 'rankings.tsv')}
    n = sum(1 for r in rd(T / 'window_members.tsv') if r['member'] in rk and rk[r['member']]['chamber'] == 'H' and rk[r['member']].get('is_candidate') != 'yes')
    house = sum(1 for r in rk.values() if r['chamber'] == 'H' and r.get('is_candidate') != 'yes')
    t = (v8()['2'] if planted else NOW['2'])['text']; p = []
    if f'Compared over all {house} House members' not in t: p.append(('denominator', house))
    if f'{n} had such gifts in those days' not in t: p.append(('count of House members with gifts in the 13 days', n))
    return p
check('C51', 'card 2 footnote: members with gifts in the 13 days counted among the 433 serving members only (r4 read_n; control: the v8 build prints 21)', c51, lambda: True)
def c52(planted):
    # r4 read_s POLISH: the Hudson entry in two sentences; Mythos said in plain words from Anthropic's saved page; the quotation's ends kept
    t = (v8()['6'] if planted else NOW[PH(6)])['text']; p = []
    pg = norm((PG / 'txt' / 'anthropic-publicfirst-20260721.html.txt').read_text(errors='replace'))
    if 'Claude Mythos Preview discovered thousands of high-severity software vulnerabilities' not in pg: p.append('Anthropic page does not describe Mythos')
    if 'Mythos, an Anthropic AI model that finds security flaws in software.' not in t: p.append('Mythos not said in plain words')
    if 'circumvent security' in t: p.append('three quotations in one sentence (the Mythos fragment) still present')
    if 'so we won that.' not in t or 'His answer: “We didn’t win.”' not in t: p.append('Hudson quotation ends')
    return p
check('C52', 'contacts card, Hudson entry: Mythos explained from Anthropic\'s saved page, two sentences, ends of the quotation kept (r4 read_s; control: the v8 build)', c52, lambda: True)
def c53(planted):
    # v10: the lobbyist card against the corrected measurement (L v2, read from L itself): bars, firm rows, the own-reports figures, the one not-counted line; limits stated
    bm = {r['member']: r for r in rd(LB / 'tables' / 'by_member.tsv')}
    if planted: bm = dict(bm); bm['meeks'] = dict(bm['meeks'], nvidia_total_usd='13650.00')
    t = NOW[LOBBY]['text']; p = []
    gs = [r for r in rd(LB / 'tables' / 'gifts.tsv') if r['counted'] == 'yes']
    for m in ('mast', 'meeks'):
        for sd in ('anthropic', 'nvidia'):
            s_ = sum(float(r['amount']) for r in gs if r['member'] == m and r['client_side'] == sd)
            if abs(s_ - float(bm[m][f'{sd}_total_usd'])) > .01: p.append(('L rows do not sum to by_member', m, sd))
    bars = {b['bar']: b for b in rd(B / 'bar_labels.tsv') if b['card'] == LOBBY}
    for m in ('mast', 'meeks'):
        for sd, k in (('anthropic', 'a'), ('nvidia', 'n')):
            if abs(float(bars[f'{m} {k}']['value_usd']) - float(bm[m][f'{sd}_total_usd'])) > .01: p.append(('bar', m, sd))
    fr = rd(T / 'lobbyists_firms.tsv')
    for m in ('mast', 'meeks'):
        for sd in ('anthropic', 'nvidia'):
            if abs(sum(float(r['usd']) for r in fr if r['member'] == m and r['side'] == sd) - float(bm[m][f'{sd}_total_usd'])) > .01: p.append(('firm rows', m, sd))
    for w in ('A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.', 'Firms lobby for many clients.',
              'Their reports for July–Dec. 2026 are not due until Jan. 30, 2027.', 'These sums are not added to the gifts from people who list either company',
              'One $1,000 gift to Mast, dated before its firm’s registration for Nvidia took effect, is not counted.'):
        if w not in t: p.append(('limit line missing', w[:40]))
    if re.search(r'in doubt|Keelen|Jennifer|973', t): p.append('v9 doubt / BGR in-kind language still on the card')
    if f'Mast ${float(bm["mast"]["nvidia_lobbyist_reports_basis_usd"]):,.0f}, Meeks ${float(bm["meeks"]["nvidia_lobbyist_reports_basis_usd"]):,.0f} on Nvidia’s side; none on Anthropic’s' not in t: p.append('lobbyists\' own reports figure')
    if float(bm['mast']['anthropic_lobbyist_reports_basis_usd']) or float(bm['meeks']['anthropic_lobbyist_reports_basis_usd']): p.append('"none on Anthropic\'s" not true')
    lr = rd(LB / 'tables' / 'gifts.tsv'); n_people = len({(r['member'], r['client_side'], r['giver']) for r in lr if r['member'] in ('mast', 'meeks') and r['counted'] == 'yes' and r['bucket'] != 'firmpac'})
    n_named = len({(r['member'], r['client_side'], r['giver']) for r in lr if r['member'] in ('mast', 'meeks') and r['counted'] == 'yes' and r['bucket'] == 'named'})
    if f'{n_named} of the {n_people} lobbyists here were' not in t: p.append(('named count', n_named, n_people))
    if 'Lobbyists at both companies’ firms' not in t: p.append('kicker')
    return p
check('C53', 'lobbyist card (v10): bars, firm rows and body equal the corrected lobbyist measurement (L v2) for both companies; no doubt/in-kind language; limits stated (control: Meeks\'s Nvidia total planted at $13,650)', c53, lambda: True)
def c54(planted):
    # r4 read_s POLISH: "earmarks" (reads as appropriations) gone from every card; the conduit line in plain words on cards 1 and 9
    cs = v8() if planted else NOW; p = []
    for k, c in cs.items():
        if re.search(r'earmark', c['text'] + c['headline'], re.I): p.append(('earmark', k))
    return p
check('C54', 'no "earmark" on any card (r4 read_s; control: the v8 build)', c54, lambda: True)
SMALL = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online giving platform '
         '(ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')
def c55(planted):
    # item C: the one small-gift sentence, exactly, once in the set; no older variant; each of its parts found on the saved FEC/eCFR pages (sha256 as recorded)
    cs = v8() if planted else NOW; p = []
    alltext = ' '.join(c['text'] for c in cs.values())
    if alltext.count(SMALL) != 1: p.append(('the sentence', alltext.count(SMALL)))
    if re.search(r'Gifts under \$200|not counted for either company', alltext): p.append('an older variant remains')
    have = {r['file']: r['sha256'] for r in rd(PG / 'SOURCES.tsv')}
    for r in rd(T / 'fec_rule.tsv'):
        tx = norm(htmltext(PG / r['page']))
        if norm(r['words']) not in tx: p.append(('rule part not on page', r['part']))
        if have.get(r['page']) != __import__('hashlib').sha256((PG / r['page']).read_bytes()).hexdigest(): p.append(('page sha256', r['page']))
    return p
check('C55', 'the one small-gift sentence, exactly and once; no older variant; its parts on the saved FEC pages (control: the v8 build)', c55, lambda: True)
def c56(planted):
    # card numbers named in the text point at the right card: 1 lead, 3 givers, 4 every gift (PACs), 5 lobbyists, 6 bills, 9 sources
    cs = v8() if planted else NOW; p = []
    kind = {}
    for k, c in cs.items():
        h = c['headline']
        kind[k] = ('lead' if k == '1' else 'givers' if 'givers also gave' in h else 'gifts' if 'gifts came in two waves' in h else 'lobbyists' if h.startswith('Lobbyists at firms')
                   else 'bills' if 'lobbying reports name' in h else 'sources' if h == 'Sources and method' else 'other')
    want = {'Gifts from lobbyists at firms registered for either company: card': 'lobbyists', 'Both companies’ lobbyists: card': 'lobbyists', 'trade group that sought to block them (card': 'bills', 'saved page or filing (card': 'sources',
            'own PAC (card': 'gifts', 'Mast’s lines ($14,000; card': 'givers', 'as their employer (card': 'lead'}
    for k, c in cs.items():
        for lead, kd in want.items():
            for m in re.finditer(re.escape(lead) + r' (\d+)', c['text']):
                if kind.get(m.group(1)) != kd: p.append((k, lead, m.group(1), kind.get(m.group(1))))
    if not planted and 'Gifts from lobbyists at firms registered for either company: card' not in cs['1']['text']: p.append('card 1 pointer to the lobbyist card missing (v10 wording)')
    if 'those who list Nvidia gave none' not in cs['1']['headline']: p.append('card 1 headline not limited to people who list Nvidia')
    return p
check('C56', 'cross-references point to the right card; card 1 headline limited to people who list Nvidia, with a pointer to the lobbyist card (control: the v8 build)', c56, lambda: True)
def c57(planted):
    # item D: pair_summary.tsv (read by the combined set) carries the current Nvidia like-for-like figures and both companies' lobbyists, equal to N and L
    ps = {r['key']: r for r in rd((HERE / 'tables-v9' if planted else T) / 'pair_summary.tsv')}
    nb = {r['member']: r for r in rd(NVN / 'tables' / 'by_member.tsv')}; lb = {r['member']: r for r in rd(LB / 'tables' / 'by_member.tsv')}; p = []
    for m in ('mast', 'meeks'):
        r = ps[m]
        for col, v in (('nvidia_employer_usd', nb[m]['nvidia_counted_usd']), ('anthropic_lobbyists_usd', lb[m]['anthropic_total_usd']), ('nvidia_lobbyists_usd', lb[m]['nvidia_total_usd']),
                       ('nvidia_lobbyists_named_usd', lb[m]['nvidia_named_usd']), ('nvidia_lobbyists_ld203_usd', lb[m]['nvidia_lobbyist_reports_basis_usd']),
                       ('anthropic_lobbyists_ld203_usd', lb[m]['anthropic_lobbyist_reports_basis_usd']), ('nvidia_lobbyists_doubt_usd', lb[m]['nvidia_in_doubt_usd']),
                       ('nvidia_lobbyists_firmpac_usd', lb[m]['nvidia_firmpac_usd']), ('nvidia_lobbyists_from2024_usd', lb[m]['nvidia_from2024_total_usd']),
                       ('nvidia_lobbyists_from2024_ld203_usd', lb[m]['nvidia_from2024_lobbyist_reports_basis_usd']), ('anthropic_lobbyists_from2024_usd', lb[m]['anthropic_from2024_total_usd'])):
            if col not in r or abs(float(r[col] or 'nan') - float(v)) > .01: p.append((m, col))
        if r.get('lobbyists_coverage_end_by_committee') != lb[m]['coverage_end_by_committee']: p.append((m, 'coverage'))
        if abs(float(r['counted_usd']) - F[f'{m}_usd']) > .01: p.append((m, 'counted_usd'))
    return p
check('C57', 'pair_summary.tsv: Nvidia-employer and both companies\' lobbyist columns equal N and L; money columns equal this set (v10: the v2 fields incl. own-reports-only, from-2024 and coverage; control: the v9 table)', c57, lambda: True)
def c58(planted):
    # every counted lobbyist line re-read on its report (FEC line and LD-203 item); the three largest per member among them; L's files cited with sha256
    cf = rd(T / 'lobbyists_confirm.tsv'); src = rd(PG / 'SOURCES.tsv'); p = []
    if planted: src = [r for r in src if r['file'] != '(not copied) lobbyists-both-20261130/tables/by_member.tsv']
    if len(cf) != sum(1 for r in rd(LB / 'tables' / 'gifts.tsv') if r['member'] in ('mast', 'meeks') and r['counted'] == 'yes'): p.append('not every counted line re-read')
    for r in cf:
        if 'NO' in (r['fec_line_confirmed'], r['ld203_item_confirmed']) or not (r['fec_line_confirmed'] == 'yes' or r['ld203_item_confirmed'] == 'yes'): p.append(('not confirmed', r['giver']))
    for m in ('mast', 'meeks'):
        top = sorted([r for r in cf if r['member'] == m], key=lambda r: -float(r['amount']))[:3]
        if len(top) < 3: p.append((m, 'fewer than three lines'))
    have = {r['file']: r['sha256'] for r in src}
    for fn in ('READ_SUMMARY.txt', 'CHANGES_v2.tsv', 'tables/by_member.tsv', 'tables/gifts.tsv', 'tables/coverage.tsv', 'tools/checks2.py', 'tables/roster.tsv', 'raw/MANIFEST.tsv'):
        k = f'(not copied) lobbyists-both-20261130/{fn}'
        if k not in have: p.append(('L file not cited', fn))
        elif __import__('hashlib').sha256((LB / fn).read_bytes()).hexdigest() != have[k]: p.append(('L file changed since cited', fn))
    if '(not copied) lobbyists-both-20261130/tools/checks.py' in have: p.append('the v1 checks still cited')
    if sum(1 for r in src if r['file'] == '(not copied) lobbyists-both-20261130/READ_SUMMARY.txt') != 1: p.append('READ_SUMMARY cited more than once')
    return p
check('C58', 'every counted lobbyist line confirmed on its report (three largest per member among them); L\'s files in SOURCES.tsv with sha256 (control: a row removed)', c58, lambda: True)
def c59(planted):
    # r4 planted faults (../r4-planted.tsv) are not in the build; each original text stands on its card (control: the planted copies)
    rows = [r for r in rd(HERE.parents[0] / 'audit-r4-controls' / 'r4-planted.tsv') if r['set'] == 'hfac']; p = []
    for r in rows:
        n = re.search(r'hfac-(\d+)', r['page']).group(1)
        cp = htmltext(HERE / 'audit-r4' / r['copy'] / r['page']); real = htmltext(B / f'hfac-{PH(n)}.html')
        # the planted passages: windows of the copy around the planted words which, with the original words put back, are in the build
        wins = []
        for m in re.finditer(re.escape(r['planted']), cp):
            w = cp[max(0, m.start() - 40):m.end() + 20]
            if w.replace(r['planted'], r['original'], 1) in real or r['original'].split()[0] in w: wins.append(w)
        if not wins: p.append(('planted passage not located in the copy', n, r['planted']))
        t = cp if planted else real
        for w in wins:
            if w in t: p.append(('planted text present', n, r['planted']))
        if r['original'] not in real: p.append(('original text missing', n, r['original']))
    return p
check('C59', 'the r4 readers\' planted faults are not in the build; the true texts stand (control: the planted copies)', c59, lambda: True)

# ---- v10 checks (reader round 5; the corrected lobbyist measurement v2; employer source rule). Controls: the v9 build (build-v9/), the r5 planted copies, planted data.
V9 = HERE / 'build-v9'
def v9(): return {c['card']: c for c in rd(V9 / 'cards_text.tsv')}
BASECOLS = ('total_usd', 'lobbyist_reports_basis_usd', 'with_committee_reports_usd', 'from2024_total_usd', 'from2024_lobbyist_reports_basis_usd')
def c60(planted):
    # HEADLINE RULE: every lobbyist figure in the card 5 headline holds on every basis column of L's by_member.tsv
    h = (v9() if planted else NOW)[LOBBY]['headline']; bm = {r['member']: r for r in rd(LB / 'tables' / 'by_member.tsv')}; p = []
    fl = re.search(r'over \$([\d,]+) each', h)
    if not fl: return ['no floor in the headline']
    f = float(fl.group(1).replace(',', ''))
    for m in ('mast', 'meeks'):
        for c in BASECOLS:
            if not float(bm[m]['nvidia_' + c]) > f: p.append(('Nvidia floor false', m, c, bm[m]['nvidia_' + c]))
    if 'nothing to Mast' in h and any(float(bm['mast']['anthropic_' + c]) for c in BASECOLS): p.append('"nothing to Mast" false on a basis')
    mm = re.search(r'(by his committee’s report, )?\$([\d,]+) to Meeks', h)
    if not mm: p.append('Meeks Anthropic figure missing')
    else:
        v = float(mm.group(2).replace(',', ''))
        if mm.group(1):
            if abs(v - float(bm['meeks']['anthropic_committee_reports_only_usd'])) > .01 or abs(v - float(bm['meeks']['anthropic_with_committee_reports_usd'])) > .01: p.append('Meeks figure != committee basis')
        elif any(abs(v - float(bm['meeks']['anthropic_' + c])) > .01 for c in BASECOLS): p.append('Meeks Anthropic figure not true on every basis and no basis named')
    return p
check('C60', 'headline rule: card 5 headline true on every basis of L v2 by_member.tsv (own reports alone, with committees\' reports, from 2023/2024); a figure true on one basis names it (control: the v9 headline "over $14,000"; "$1,500 to Meeks" with no basis)', c60, lambda: True)
def c61(planted):
    # COVERAGE RULE: every "nothing"/"none"/"$0" on the lobbyist card rests on the same reading period as the figure beside it; the period printed equals L coverage.tsv
    t = (v9() if planted else NOW)[LOBBY]['text']; cov = [r for r in rd(LB / 'tables' / 'coverage.tsv') if r['member'] in ('mast', 'meeks')]; p = []
    def dsh(d): return FMT2['dshort'](d)
    for m, nm in (('mast', 'Mast’s'), ('meeks', 'Meeks’s')):
        cm = [r for r in cov if r['member'] == m]; lo = min(r['report_coverage_end'] for r in cm); hi = max(r['report_coverage_end'] for r in cm)
        nt = max(r['last_notice_line_date'] for r in cm if r['last_notice_line_date'] not in ('', '-'))
        rep = dsh(hi) if lo == hi else f'{dsh(lo)} or {dsh(hi)}'
        if f'{nm} reports through {rep}, notices through {dsh(nt)}' not in t: p.append(('coverage not as coverage.tsv', m, rep, dsh(nt)))   # v11 (section C): "through", not "to"
    if 'every report and 48-hour notice of the members’ committees on file Nov. 30, 2026' not in t: p.append('reading period sentence')
    # the "$0"/"nothing" figures come from the same by_member row (same coverage) as the Nvidia figure beside them; "none on Anthropic's" from the same own-reports basis
    if 'none on Anthropic’s' in t and not re.search(r'By the lobbyists’ own reports alone: Mast \$[\d,]+, Meeks \$[\d,]+ on Nvidia’s side; none on Anthropic’s', t): p.append('"none" not beside the own-reports figure')
    return p
check('C61', 'coverage rule: the lobbyist card states the reading period per member exactly as L coverage.tsv; "none"/"$0" sit on the same basis as their neighbour (control: the v9 card, "the latest through Oct. 14, 2026")', c61, lambda: True)
def c62(planted):
    # r5 read_s POLISH: card 1 headline (the committee Huang faces), card 1 pointer, card 7 "announced"
    cs = v9() if planted else NOW; p = []
    if 'the two House Foreign Affairs leaders, whose committee Jensen Huang faces Dec. 1' not in cs['1']['headline'] or 'questioning' in cs['1']['headline']: p.append('card 1 headline')
    if 'Gifts from lobbyists at firms registered for either company: card 5.' not in cs['1']['text']: p.append('card 1 pointer')
    if 'a group to which Anthropic announced $20 million in February and $20 million more on July 21, named Mast among 12 Republican members whose “strong records” its July 17 release said its ads would highlight' not in cs['7']['text'] or 'has given $40 million' in cs['7']['text']: p.append('card 7 ads line')   # v12 (r7 read_s 3)
    if f'all {sum(1 for r in rd(T / "lobbyists_confirm.tsv"))} counted gifts re-read' not in cs['9']['text'] or 'all 39 counted gifts' not in cs['9']['text']: p.append('sources card count')   # v12: L v3 adds one gift
    return p
check('C62', 'card 1 headline and pointer, card 7 ads line, sources card count of counted lobbyist gifts (r5 read_s; read_n 6; control: the v9 build)', c62, lambda: True)
def c63(planted):
    # r5 planted faults (../r5-planted.tsv) are not in the build; each original text stands (control: the planted copies)
    rows = [r for r in rd(HERE.parents[0] / 'audit-r5-controls' / 'r5-planted.tsv') if r['set'] == 'hfac']; p = []
    for r in rows:
        n = re.search(r'hfac-(\d+)', r['page']).group(1)
        cp = htmltext(HERE / 'audit-r5' / r['copy'] / r['page']); real = htmltext(B / f'hfac-{n}.html')
        if r['planted'] not in cp: p.append(('planted text not in the copy', n, r['planted']))
        t = cp if planted else real
        if r['planted'] in t and r['planted'] not in r['original']: p.append(('planted text present', n, r['planted']))
        orig = r['original']
        if n == '5' and orig.startswith('$14,623'): orig = None   # the true v9 figure was itself corrected in v10 (BGR in-kind item out): Meeks's Nvidia side is $14,650
        if orig and orig not in real: p.append(('original text missing', n, r['original']))
    return p
check('C63', 'the r5 readers\' planted faults are not in the build; the true texts stand (control: the planted copies)', c63, lambda: True)
def c64(planted):
    # item C: employer source rule, both companies (R10/R36): every counted gift compared on its committee line and every conduit earmark of it (full scan, any employer);
    # each gift whose sources differ is stated on card 3 with what both filings show; none on the Nvidia side by either source
    import subprocess
    sm = {r['measure']: r['value'] for r in rd(T / 'employer_sources_summary.tsv')}; p = []
    if planted:
        out = subprocess.run([sys.executable, '-I', str(HERE / 'tools' / 'employer_sources.py'), '--plant'], capture_output=True, text=True).stdout
        sm = dict(sm, anthropic_sources_differ=re.search(r'planted sources_differ (\d+)', out).group(1))
    es = [r for r in rd(T / 'employer_sources.tsv') if r['side'] == 'anthropic']
    if len(es) != sum(1 for _ in rd(T / 'gifts.tsv')): p.append('not every counted gift compared')
    if not (T / 'conduit_giver_lines.tsv').exists(): p.append('full conduit scan (any employer) missing')
    lines_differ = [r for r in es if r['sources_differ'] == 'yes']
    if int(sm['anthropic_sources_differ']) != len(lines_differ): p.append(('differing lines not all stated', sm['anthropic_sources_differ'], len(lines_differ)))
    t3 = NOW[PH(3)]['text']
    for r in lines_differ:
        last, first = r['giver'].split(','); nm = f'{first.title()} {last.title()}'
        if f'On {nm}’s' not in t3 or f'filed {r["conduit_employers"].title().replace("Openai", "OpenAI")}' not in t3: p.append(('card 3 does not say what both filings show', nm))
    if 'a gift counts when either filing lists the company' not in t3: p.append('rule sentence missing')
    if sm['nvidia_sources_differ'] != '0' or sm['nvidia_conduit_lines_to_six'] != '0': p.append('Nvidia lines by either source')
    if sm['anthropic_conduit_lines_unmatched'] != '0': p.append('an Anthropic earmark matched to no counted gift')
    return p
check('C64', 'employer source rule (R10/R36, both companies): every counted gift compared with its conduit earmarks (any employer); each difference (1 gift: Markov $7,000, ActBlue OpenAI) stated on card 3; Nvidia none by either source (control: a planted conduit line with another employer)', c64, lambda: True)

# ---- v11 checks (reader round 6; B1 chip-export bills; B3 employer on two filings; section C wording). Controls: the v10 build (build-v10/), the r6 planted copies, planted data.
V10 = HERE / 'build-v10'
def v10(): return {c['card']: c for c in rd(V10 / 'cards_text.tsv')}
GAPB = HERE.parents[1] / 'chip-bills-gap-20261130'
def c65(planted):
    # B1: the committee approved seven chip-export bills; card 6 lists each with Meeks's/Mast's roles from leaders.tsv; the added three are named in no report of
    # either company (the measurement's family counts); the headline's three / three / two hold over all seven; the set's table has the seven rows, votes from the saved files
    t6 = (v10() if planted else NOW)['6']['text']; cab = rd(T / 'committee_approved_chip_bills.tsv'); p = []
    gb = {r['bill']: r for r in rd(GAPB / 'bills.tsv')}; gl = rd(GAPB / 'leaders.tsv')
    want = [r for r in rd(GAPB / 'contradictions.tsv') if r['set'] == 'hfac' and r['card'].startswith('table')]
    if len(cab) != 7 or not want or 'seven chip-export bills' not in want[0]['corrected']: p.append(('set table rows', len(cab)))
    for r in cab:
        b = r['bill']
        if b not in t6: p.append(('bill missing on card 6', b))
        if b in gb and (int(gb[b]['anthropic_reports_family']) != int(r['anthropic_reports'] if b in ('H.R. 6322', 'H.R. 6058', 'H.R. 8287') else gb[b]['anthropic_reports_family'])): p.append(('report count', b))
        x = (PG / f'BILLSTATUS-119{b.replace("H.R. ", "hr")}.xml').read_text(encoding='utf-8')
        if f'Yeas and Nays: {r["vote"].replace("-", " - ")}' not in x: p.append(('vote not in the saved file', b, r['vote']))
        for m in ('mast', 'meeks'):
            lr = next((y['role'] for y in gl if y['leader'] == m and y['bill'] == b), '')
            if lr != r[m + '_role']: p.append(('role differs from leaders.tsv', b, m, lr, r[m + '_role']))
    add = [r for r in cab if r['bill'] in ('H.R. 6322', 'H.R. 6058', 'H.R. 8287')]
    if any(int(gb[r['bill']]['anthropic_reports_family']) or int(gb[r['bill']]['nvidia_reports_family']) for r in add): p.append('an added bill is named in a report')
    if not re.search(r'Also approved April 22, 2026, named in no report of either company: H\.R\. 6322 Stop Stealing our Chips Act, 43–1; H\.R\. 6058 STRIDE Act, 44–0; H\.R\. 8287 Semiconductor Controls Effectiveness Act, 43–0 \(Meeks: cosponsor\)', t6.replace('\u00a0', ' ')): p.append('added row text')
    W = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven']
    a = sum(1 for r in cab if F[r['bill'].replace('H.R. ', 'hr') + '_a_either'] > 0); n = sum(1 for r in cab if F[r['bill'].replace('H.R. ', 'hr') + '_n_either'] > 0)
    both = sum(1 for r in cab if F[r['bill'].replace('H.R. ', 'hr') + '_a_either'] > 0 and F[r['bill'].replace('H.R. ', 'hr') + '_n_either'] > 0)
    if f'name {W[a]} bills the committee approved' not in NOW['6']['headline'] or f'Nvidia’s name {W[n]}, {W[both]} the same' not in NOW['6']['headline']: p.append('headline not true over all seven')
    return p
check('C65', 'B1: card 6 lists all seven chip-export bills the committee approved (set table, votes from the saved files, roles = leaders.tsv), the added three in no report of either company; headline true over all seven (control: the v10 build)', c65, lambda: True)
def c66(planted):
    # r6 read_s 3, 4; B3: card 1 keeps "Dec. 1" on one line (non-breaking in the html) and its definition gives the two-filing case
    h = (V10 if planted else B) / 'hfac-1.html'; x = h.read_text(); t = (v10() if planted else NOW)['1']['text']; p = []
    if 'Dec.\u00a01;' not in re.search(r'<h1 class="hd">(.*?)</h1>', x, re.S).group(1): p.append('Dec. 1 may break')
    es = [r for r in rd(T / 'employer_sources.tsv') if r['sources_differ'] == 'yes']
    k = len(es); usd = sum(float(r['usd']) for r in es)
    if f'on {FMT2["word"](k)} of Meeks’s (${usd:,.0f}), in the campaign’s filing, not ActBlue’s, which names another employer (card 3)' not in t: p.append('two-filing case not in the definition')
    return p
check('C66', 'card 1: "Dec. 1" non-breaking in the headline; definition gives the two-filing case (Markov\'s two lines, R201) (control: the v10 build)', c66, lambda: True)
def c67(planted):
    # r6 read_n POLISH; B3: card 3 says "two gift lines" with each line's amount, and that "also gave to" counts only gifts filed with Anthropic
    t = (v10() if planted else NOW)['3']['text']; p = []
    es = [r for r in rd(T / 'employer_sources.tsv') if r['sources_differ'] == 'yes']
    if f'On Todor Markov’s {FMT2["word"](len(es))} gift lines to Meeks (${float(es[0]["usd"]):,.0f} each, ' not in t: p.append('Markov: two gift lines')
    if '“also gave to” counts only gifts filed with Anthropic as employer' not in t: p.append('also-gave-to rule')
    if 'Crawford' in [r for r in rd(T / 'givers.tsv') if r['person_key'] == 'LIN,TAO'][0]['other_leaders']: p.append('a gift filed with another employer counted in the column')
    return p
check('C67', 'card 3: Markov\'s "two gift lines" ($3,500 each); "also gave to" counts only gifts filed with Anthropic (Tao Lin\'s METR-filed gift to Crawford not added) (control: the v10 build)', c67, lambda: True)
def c68(planted):
    # r6 read_s 5, 6: card 7's May 2 row labelled as the report date; card 6's method sentence
    cs = v10() if planted else NOW; p = []
    if 'Reported May 2, 2025 MEETING' not in cs['7']['text']: p.append('card 7 date label')
    if 'The counts were made twice, separately; both readings find the same reports.' not in cs['6']['text'] or 'Nvidia’s counts: a second' in cs['6']['text']: p.append('card 6 method sentence')
    return p
check('C68', 'card 7 "Reported May 2, 2025"; card 6 "The counts were made twice, separately; both readings find the same reports." (control: the v10 build)', c68, lambda: True)
def c69(planted):
    # section C wording, set-wide: coverage "through" (never "reports/notices to <date>"); no gifts "for <company>"; no intensifier in a headline; no event-listing claim;
    # "their own money" only of lobbyists; Anthropic's $40 million only as announced in two parts
    cs = v10() if planted else NOW; p = []
    for k, c in cs.items():
        t = c['text']
        if re.search(r'(?:reports|notices) to [A-Z][a-z]+\.? \d', t): p.append(('coverage "to"', k))
        if re.search(r'gifts? (?:\$[\d,]+ )?for (?:Nvidia|Anthropic)\b', t): p.append(('gift "for" a company', k))
        if re.search(r'\bjust\b', c['headline']): p.append(('intensifier', k))
        if 'was billed' in t: p.append(('event-listing claim', k))
        if 'their own money' in t: p.append(('"their own money"', k))
        if re.search(r'Anthropic (?:announced|gave|has given) \$40 million', t): p.append(('$40 million not in two parts', k))
    return p
check('C69', 'section C wording set-wide: coverage "through"; no gift "for" a company; no headline intensifier; no "was billed"; $40 million as two announcements (control: the v10 build, "notices to")', c69, lambda: True)
def c70(planted):
    # r6 planted faults (../r6-planted.tsv) are not in the build; each original text stands (control: the planted copies)
    rows = [r for r in rd(HERE.parents[0] / 'audit-r6-controls' / 'r6-planted.tsv') if r['set'] == 'hfac']; p = []
    if len(rows) != 5: p.append(('planted rows', len(rows)))
    for r in rows:
        n = re.search(r'hfac-(\d+)', r['page']).group(1)
        cp = htmltext(HERE / 'audit-r6' / r['copy'] / r['page']); real = htmltext(B / f'hfac-{n}.html')
        if r['planted'] not in cp: p.append(('planted text not in the copy', n, r['planted']))
        t = cp if planted else real
        if r['planted'] in t: p.append(('planted text present', n, r['planted']))
        if r['original'] not in real: p.append(('original text missing', n, r['original']))
    return p
check('C70', 'the r6 readers\' planted faults are not in the build; the true texts stand (control: the planted copies)', c70, lambda: True)
def c71(planted):
    # the round's pages and cited measurement files are in pages/SOURCES.tsv with matching sha256 (rulings.tsv: a growing log, cited at first read)
    import hashlib
    src = {r['file']: r for r in rd(PG / 'SOURCES.tsv')}; p = []
    need = ['BILLSTATUS-119hr6322.xml', 'BILLSTATUS-119hr6058.xml', 'BILLSTATUS-119hr8287.xml'] + [f'(not copied) chip-bills-gap-20261130/{f}' for f in ('READ_SUMMARY.txt', 'bills.tsv', 'leaders.tsv', 'contradictions.tsv')] \
           + [f'(not copied) employer-conflicts-reverse-20261130/{f}' for f in ('conflicts.tsv', 'card_sentences.tsv')]
    if planted: src = dict(src); src.pop(need[0])
    for n in need:
        if n not in src: p.append(('not in SOURCES.tsv', n)); continue
        f = Path(src[n]['copied_from']) if n.startswith('(not copied)') else PG / n
        if hashlib.sha256(f.read_bytes()).hexdigest() != src[n]['sha256']: p.append(('sha256 differs', n))
    return p
check('C71', 'the round\'s bill status copies and cited measurement files (B1, B3) in pages/SOURCES.tsv with matching sha256 (control: a row removed)', c71, lambda: True)

def c72(planted):
    # tables other sets read: pair_summary.tsv carries the v11 fields (chip-export bills per member = leaders.tsv; seven approved; the two-filing lines)
    ps = {r['key']: r for r in rd((HERE / 'tables-v10' if planted else T) / 'pair_summary.tsv')}; gl = rd(GAPB / 'leaders.tsv'); p = []
    for m in ('mast', 'meeks'):
        r = ps[m]
        if r.get('chip_export_bills_n') != str(sum(1 for x in gl if x['leader'] == m)): p.append(('chip_export_bills_n', m))
        if r.get('committee_approved_chip_bills_n') != '7': p.append(('committee_approved_chip_bills_n', m))
    if ps['meeks'].get('employer_two_filings_lines') != '2' or ps['mast'].get('employer_two_filings_lines') != '0': p.append('employer_two_filings_lines')
    return p
check('C72', 'pair_summary.tsv (read by the combined set) carries the v11 fields: chip-export bills per member (leaders.tsv), seven approved, two-filing lines (control: tables-v10)', c72, lambda: True)

# ---- v12 checks (reader round 7; lobbyists v3; height rule). Controls: the v11 build (build-v11/), the r7 planted copies, planted data.
V11 = HERE / 'build-v11'
def v11(): return {c['card']: c for c in rd(V11 / 'cards_text.tsv')}
def c73(planted):
    # B1 (L v3): card 5's Mast figures, the Brownstein row, the lobbyist count and the bar segment equal L v3 by_member/gifts; card 9's re-read count
    cs = v11() if planted else NOW; x5 = (V11 if planted else B) / 'hfac-5.html'; p = []
    bm = {r['member']: r for r in rd(LB / 'tables' / 'by_member.tsv')}; fr = [r for r in rd(T / 'lobbyists_firms.tsv') if r['member'] == 'mast' and r['side'] == 'nvidia' and r['firm'].startswith('BROWNSTEIN')]
    t5 = cs['5']['text']; tot = float(bm['mast']['nvidia_total_usd']); ppl = sum(int(r['lobbyists']) for r in rd(T / 'lobbyists_firms.tsv'))
    if f"Nvidia’s firms ${tot:,.0f}" not in t5: p.append(('Mast Nvidia total', tot))
    if f"for Nvidia {fr[0]['lobbyists']} lobbyists (" not in t5 or f"${float(fr[0]['usd']):,.0f} BGR" not in t5: p.append('Brownstein row')
    if f'of the {ppl} lobbyists here were' not in t5: p.append(('lobbyist count', ppl))
    if f'data-seg="mast-n-other" data-usd="{float(bm["mast"]["nvidia_other_usd"]):.2f}"' not in x5.read_text(): p.append('bar segment')
    if f'all {len(rd(T / "lobbyists_confirm.tsv"))} counted gifts re-read' not in cs['9']['text']: p.append('card 9 count')
    lo = min(float(bm[m]['nvidia_' + c]) for m in ('mast', 'meeks') for c in BASECOLS)
    if not (lo > 12500 and 'over $12,500 each' in cs['5']['headline']): p.append('headline floor')
    return p
check('C73', 'L v3: card 5 Mast Nvidia $14,375, Brownstein 15 lobbyists $11,375, "3 of the 31", bar segment 8375; card 9 "all 39"; headline floor on every basis (control: the v11 build)', c73, lambda: True)
def c74(planted):
    # B1 (L v3 in_doubt.tsv): card 9 states the in-doubt lines in one sentence, amounts and sides, no names; none counted
    t = (v11() if planted else NOW)['9']['text']; dz = rd(T / 'lobbyists_in_doubt.tsv'); p = []
    lz = [x for x in rd(LB / 'tables' / 'in_doubt.tsv') if x['member'] in ('mast', 'meeks') and x['decision'] == 'in doubt']
    if len(dz) != len(lz): p.append('set table differs from L')
    by = {x['side']: float(x['amount']) for x in dz}
    want = f"{FMT2['word'](len(dz)).capitalize()} lines to Mast carry a name matching a lobbyist at a firm registered for Nvidia (${by['nvidia']:,.0f}) or for Anthropic (${by['anthropic']:,.0f}) but no employer; neither is counted."
    if want not in t: p.append('in-doubt sentence')
    for x in dz:
        for part in re.findall(r'[A-Z]{3,}', x['name_as_filed'].upper()):
            if part.title() in t: p.append(('a name of an in-doubt line printed', part))
    if any(r['giver'].upper().startswith(('ROSEMARY', 'CAROL')) for r in rd(T / 'lobbyists_confirm.tsv')): p.append('an in-doubt line counted')
    return p
check('C74', 'L v3: card 9 says the two in-doubt lines to Mast ($500 Nvidia side, $250 Anthropic side) are not counted, no names (control: the v11 build)', c74, lambda: True)
def c75(planted):
    # r7 read_n 5 and read_s 3; height rule: card 6 title; card 7 ads row quoting the release word for word; the Sept. 8 Axios row moved to card 6, which carries it
    cs = v11() if planted else NOW; p = []
    if 'Chip bills the committee approved, and Meeks’s own' not in cs['6']['text']: p.append('card 6 title')
    rel = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', (PG / 'pfa-consensus-20260717.html').read_text(errors='replace'), flags=re.S))))
    if 'highlighting the strong records of 12 Republican members of Congress' not in rel: p.append('release words')
    if 'named Mast among 12 Republican members whose “strong records” its July 17 release said its ads would highlight' not in cs['7']['text']: p.append('card 7 ads row')
    if 'PRESS' in cs['7']['text'] or not ('Axios, Sept. 8, 2026' in cs['6']['text'] and 'ending its membership in ITI' in cs['6']['text']): p.append('Sept. 8 row not moved to card 6')
    return p
check('C75', 'card 6 title "Chip bills the committee approved, and Meeks\'s own"; card 7 ads row with the release\'s "strong records" (checked on the saved release); Sept. 8 Axios row moved to card 6 (control: the v11 build)', c75, lambda: True)
def c76(planted):
    # r7 planted faults (../r7-planted.tsv) are not in the build; each original text stands (control: the planted copies)
    rows = [r for r in rd(HERE.parents[0] / 'audit-r7-controls' / 'r7-planted.tsv') if r['set'] == 'hfac']; p = []
    if len(rows) != 4: p.append(('planted rows', len(rows)))
    for r in rows:
        n = re.search(r'hfac-(\d+)', r['page']).group(1)
        cp = htmltext(HERE / 'audit-r7' / r['copy'] / r['page']); real = htmltext(B / f'hfac-{n}.html')
        if r['planted'] not in cp: p.append(('planted text not in the copy', n, r['planted']))
        if r['planted'] in (cp if planted else real): p.append(('planted text present', n, r['planted']))
        if r['original'] not in real: p.append(('original text missing', n, r['original']))
    return p
check('C76', 'the r7 readers\' planted faults are not in the build; the true texts stand (control: the planted copies)', c76, lambda: True)
def c77(planted):
    # round 7 item 4: the shared table carries the seven approved bills, equal to the set's table; a7_text_checks check 31 has number words for seven (static read)
    MM = HERE.parents[2]; vd = sorted((MM / 'versions').glob('r7-hfac-shared-*'))[-1]
    sh = rd((vd if planted else MM / 'bills') / 'committee_approved_chip_bills.tsv'); mine = rd(T / 'committee_approved_chip_bills.tsv'); p = []
    shm = [(r['bill'], r['date'], r['vote']) for r in sh if r['key'] == 'mast']
    if shm != [(r['bill'], r['date'], r['vote']) for r in mine]: p.append(('shared table differs', len(shm)))
    a7 = ((vd if planted else MM.parents[1] / 'scripts') / 'a7_text_checks.py').read_text()
    nw = re.search(r'NW = \{([^}]*)\}', a7).group(1)
    if f'{len(shm)}: ' not in nw: p.append('check 31 has no number word for the count')
    return p
check('C77', 'shared bills/committee_approved_chip_bills.tsv = the set\'s seven rows; a7_text_checks check 31 has a number word for seven (control: the versions copy taken before the change)', c77, lambda: True)

if A.plant_fail:
    check('CP', 'planted FAIL (exit-status control run)', lambda planted: ['planted'], lambda: True)
else:
    import subprocess
    def c33(planted):
        r = subprocess.run([sys.executable, '-I', str(Path(__file__).resolve()), '--plant-fail', '--out', str(OUT / 'exit_control')], capture_output=True, text=True)
        rc = 0 if planted else r.returncode
        last = (r.stdout.strip().splitlines() or [''])[-1]
        return [] if (rc != 0 and re.search(r'FAIL [1-9]', last)) else [('a run with a FAIL exited', rc, last)]
    check('C33', 'checks.py exits non-zero when any check FAILs (control: a run with one planted FAIL, read with its exit status)', c33, lambda: True)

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
sys.exit(1 if any(r[2] != 'PASS' for r in RES) else 0)   # v6: a FAIL is a non-zero exit (C33 is its control)
