"""Checks for the combined hearing set (all eight leaders), each with a planted control that must fail. Reads build/, tables/, pages/ and the
project's read-only inputs; writes only to --out (default build/checks).
Run: python3 -I tools/checks.py [--out DIR]     last line: "checks: N, FAIL k"
C1  totals three ways: gifts.tsv sums = members.tsv (rankings.tsv) = facts.tsv; people and gift counts; the eight sum to all_usd
C2  every number token on every card is registered for that card; every registered fact/cell re-derives to the printed text
C3  every quotation (4+ words in curly quotes) is word for word in a saved page here or in posts_all.tsv
C4  no street address, email or phone number on any card
C5  card count <= 20; every PNG 1290 px wide, <= 3300 px tall, newer than its HTML
C6  headlines equal story.tsv
C7  timeline dots: one per gift, sums equal each member's total, rings only on joint-committee gifts
C8  where-it-ended-up bars equal where.tsv and sum to each member's total
C9  every contact and landmark passage is on its saved page
C10 tools never read the posts study's stance column
C11 every counted giver of $300 or more is named (cards 6-8); givers under $300 folded, unnamed
C12 bill report counts equal the project's either-chamber rule, read fresh from M/bills/companion_counts.tsv (own number where no companion)
C13 every full date printed (Month D, YYYY) is a date in this set's tables
C14 no headline sets money beside a sequence word (after, before, days, within, ahead of)
C15 Dec. 1 is never called a hearing; the Banking appearance is
C16 this script wrote nothing outside its output folder
C17 a quotation cut at either end carries an ellipsis there (headlines too)\nC18 the v4 footer rests on audit-v2/dispositions.tsv and audit-xcheck/dispositions.tsv\nC19 every drawn timeline mark within 7 days of its date\nC20 the Nov. 4/5 letter is the chairmen's first joint letter, not the first letter to Huang (xcheck X03, X01, X02; control: the v3 build)\nC21 card 5's Crawford note carries Buchanan's statement word for word and the witness listing (xcheck X07; control: the v3 build)\nC22 the sibling-set statements of X04 and X05 are absent; every records.tsv passage is on its saved page\nC23 every printed rank equals M/rankings.tsv
v5 (audit-v4 dispositions; each control is the v4 build or the audit copies): C24 employer wording; C25 card 5 count rule; C27 Huang's resignation and
reinstatement; C28 Khanna's memo-line reattribution disclosed; C29 the $50 ActBlue dating; C30 card 2 figure (year label, post counts, flag); C31 no internal
labels; C32 one name each (chair, China committee, joint fundraising committee); C33-Fxx one wording fix each; C34 the scoped negatives' controls;
C35 the four planted faults absent and the true text present; C36 sibling statements agree with the sibling sets' current versions
v6 (R200, a reattribution counts for the person it names; each control is the v5 build): C28 rewritten (the reattribution counted and said so); C37 Khanna's figures
equal M/rankings.tsv on every card that prints them, and the two reattributed lines are drawn and summed once; C38 one basis for the GAIN AI Act reports without a
number (cards 4, 16); C39 statements shared with Banking v5 (June 11 attribution, Huang's resignation line) and Intelligence v6 (GAIN AI Act) agree"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import argparse, csv, html, os, re, sys, time
from datetime import date
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; B = HERE / 'build'; PG = HERE / 'pages'
ROOT = HERE.parents[4]; M = ROOT / 'research' / 'money-trace-20261126'
sys.path.insert(0, str(HERE / 'tools'))
ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(B / 'checks')); A = ap.parse_args()
OUT = Path(A.out).resolve(); OUT.mkdir(parents=True, exist_ok=True)
csv.field_size_limit(10 ** 9)
POSTS = ROOT / 'research' / 'posts-study-20261126' / 'posts_all.tsv'
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def norm(s):
    s = html.unescape(s).replace(' ', ' ').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', s).strip()
RES = []
def check(cid, what, fn):
    real = fn(False); planted = fn(True)
    ok = (not real) and bool(planted)
    RES.append((cid, what, 'PASS' if ok else 'FAIL', len(real), 'caught' if planted else 'NOT CAUGHT', '; '.join(map(str, real[:5]))))
before = {p: p.stat().st_mtime for p in HERE.rglob('*') if p.is_file() and OUT not in p.parents and '__pycache__' not in p.parts}
from numfmt import FMT, MON
F = {}
for r in rd(T / 'facts.tsv'):
    v = r['value']
    try: F[r['key']] = int(v) if re.fullmatch(r'-?\d+', v) else float(v)
    except ValueError: F[r['key']] = v
cards = rd(B / 'cards_text.tsv'); nums = rd(B / 'card_numbers.tsv'); MEM = {r['key']: r for r in rd(T / 'members.tsv')}; KEYS = list(MEM)

def c1(pl):
    g = rd(T / 'gifts.tsv'); ff = dict(F); p = []
    if pl: ff['mast_counted_usd'] = 57500.0
    for k in KEYS:
        s1 = sum(float(x['usd']) for x in g if x['member'] == k); s2 = float(MEM[k]['counted_usd']); s3 = ff[f'{k}_counted_usd']
        if not (abs(s1 - s2) < .01 and abs(s1 - s3) < .01): p.append((k, s1, s2, s3))
        if int(MEM[k]['people']) != len({x['person_key'] for x in g if x['member'] == k}) or int(MEM[k]['gifts']) != sum(1 for x in g if x['member'] == k): p.append((k, 'counts'))
    rk = {r['key']: r for r in rd(M / 'rankings.tsv')}
    for k in KEYS:
        if abs(float(rk[k]['counted']) - float(MEM[k]['counted_usd'])) > .01: p.append((k, 'rankings.tsv'))
    if abs(sum(ff[f'{k}_counted_usd'] for k in KEYS) - ff['all_usd']) > .01: p.append('all_usd')
    return p
check('C1', 'totals agree three ways and with rankings.tsv', c1)

FMT2 = dict(FMT)
def dlong(s): d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}, {d.year}'
FMT2['dlong'] = dlong; FMT2['dshort'] = lambda s: f'{MON[date.fromisoformat(str(s)).month - 1]} {date.fromisoformat(str(s)).day}'
FMT2['word'] = lambda v: ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'][int(v)]
FMT2['Word'] = lambda v: FMT2['word'](v).capitalize(); FMT2['pct0'] = lambda v: f'{100 * float(v):.0f}%'
DATE_RX = re.compile(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.|January|February|August|September|October|November|December)'
                     r'(?:\s+\d{1,2}(?!\d)(?:\s*(?:[–-]|&|and)\s*(?:[A-Z][a-z]+\.?\s+)?\d{1,2}(?!\d))?)?(?:(?:st|nd|rd|th))?(?:,?\s+\d{4}(?!\d))?')
SKIP_RX = re.compile(r'H\.R\.\s*\d+|S\.\s*\d+|\bQ\d\b|\bcards? \d+(?: and \d+)?|\d+ / \d+|x\.com/\S+|\b(?:19|20)\d\d\b|\d+(?:st|nd|rd|th)\b|\bF3X\b|Schedule [AB]|\b\d{1,2}:\d\d\b')
TOKEN_RX = re.compile(r'(?<![A-Za-z\d])[$−-]?\d[\d,]*(?:\.\d+)?(?:%|k\b| million\b)?')
def tokens(text):
    t = re.sub(r'“[^”]*”', ' ', text); t = DATE_RX.sub(' ', t); t = SKIP_RX.sub(' ', t)
    return [m.group(0).rstrip(',.') for m in TOKEN_RX.finditer(t)]
def rederive(r):
    k, ref, fmt = r['kind'], r['ref'], r['fmt']
    if k == 'fact': return FMT2[fmt](F[ref])
    if k == 'cell':
        tb = ref.split(' :: ')[0]
        if ' :: first :: ' in ref or ' :: last :: ' in ref:
            col = ref.split(' :: ')[-1]; vals = sorted(x[col] for x in rd(T / tb)); return FMT2[fmt](vals[0 if ' :: first :: ' in ref else -1])
        _, wh, col = ref.split(' :: '); w = dict(x.split('=', 1) for x in wh.split(' && '))
        rows = [x for x in rd(T / tb) if all(x[a] == b for a, b in w.items())]
        return FMT2[fmt](rows[0][col]) if rows else None
    return r['printed']
def c2(pl):
    p = []; cs = [dict(c) for c in cards]; ns = [dict(n) for n in nums]
    if pl: cs[0]['text'] += ' 4,321 more'; ns[0] = dict(ns[0], printed='$340,500') if ns[0]['kind'] != 'literal' else ns[0]; ns.append(dict(ns[-1], kind='fact', ref='all_usd', fmt='usd', printed='$340,500'))
    for n in ns:
        if n['kind'] in ('fact', 'cell') and rederive(n) != n['printed']: p.append(('rederive', n['card'], n['printed'], n['ref']))
    for c in cs:
        reg = {n['printed'] for n in ns if n['card'] == c['card']}
        reg |= {x.lstrip('#$') for x in reg} | {re.sub(r'^#', '', x) for x in reg}
        for tk in tokens(c['text']):
            if tk not in reg and tk.lstrip('$#') not in reg: p.append(('unregistered', c['card'], tk))
    return p
check('C2', 'every printed number registered and re-derived', c2)

PT = {}
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in {m['bioguide'] for m in MEM.values()}: PT[r['url']] = r['text']
CORPUS = norm(' | '.join((PG / 'txt' / f).read_text(errors='replace') for f in os.listdir(PG / 'txt')) + ' | ' + ' | '.join(PT.values()))
def c3(pl):
    p = []; texts = [c['text'] for c in cards] + (['“Huang agreed to testify in public on Dec. 1”'] if pl else [])
    for t in texts:
        for q in re.findall(r'“([^”]+)”', t):
            if len(q.split()) < 4: continue
            qq = norm(q.replace('…', '')).rstrip('.,')
            if qq not in CORPUS: p.append(q[:60])
    return p
check('C3', 'quotations word for word in saved pages or posts', c3)

ADDR = re.compile(r'\b\d{2,5}\s+[A-Z][a-z]+\s+(?:Street|St\.|Avenue|Ave\.|Road|Rd\.|Boulevard|Blvd\.|Lane|Drive|Dr\.)|[\w.]+@[\w.]+\.\w+|\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}')
def c4(pl):
    texts = [c['text'] for c in cards] + (['Write to 535 Mission Street or call 415-555-0100'] if pl else [])
    return [m.group(0) for t in texts for m in ADDR.finditer(t)]
check('C4', 'no street address, email or phone', c4)

from PIL import Image
def c5(pl):
    pngs = sorted(B.glob('all-*.png'), key=lambda x: int(x.stem.split('-')[1])); p = []
    sizes = [Image.open(x).size for x in pngs] + ([(1290, 3420)] if pl else [])
    if not (1 <= len(cards) <= 20) or len(pngs) != len(cards): p.append(('count', len(cards), len(pngs)))
    p += [s for s in sizes if s[0] != 1290 or s[1] > 3300]
    p += [('png older', x.name) for x in pngs if x.stat().st_mtime < (B / f'{x.stem}.html').stat().st_mtime - 1]
    return p
check('C5', 'card count <= 20; PNGs 1290 wide, <= 3300 tall, newer than HTML', c5)

def c6(pl):
    st = rd(HERE / 'story.tsv'); hs = [c['headline'] for c in cards]
    if pl: hs = hs[:-1] + ['Sources']
    return [(a['card'], a['headline'][:40]) for a, b in zip(st, hs) if a['headline'] != b] + ([('n', len(st), len(hs))] if len(st) != len(hs) else [])
check('C6', 'headlines equal story.tsv', c6)

def c7(pl):
    d = rd(B / 'dots.tsv'); g = rd(T / 'gifts.tsv'); p = []
    if pl: d = d[1:]
    for k in KEYS:
        s = sum(float(x['usd']) for x in d if x['member'] == k)
        if abs(s - F[f'{k}_counted_usd']) > .01 or sum(1 for x in d if x['member'] == k) != F[f'{k}_gifts']: p.append((k, s))
    jt = {(x['member'], x['seq']) for x in g if x['joint'] == '1'}
    p += [(x['member'], x['seq']) for x in d if (x['shape'] == 'ring') != ((x['member'], x['seq']) in jt)]
    ra = {(x['member'], x['seq']) for x in g if x.get('reattributed') == 'yes'}
    p += [('reattr shape', x['member'], x['seq']) for x in d if (x['shape'] == 'reattr') != ((x['member'], x['seq']) in ra)]
    n_svg = len(re.findall(r'data-seq="', (B / 'all-2.html').read_text()))
    if n_svg != len(g): p.append(('svg dots', n_svg))
    html2 = (B / 'all-2.html').read_text(); reps = {r['uuid'] for r in rd(T / 'reports.tsv')}
    marks = re.findall(r'data-report="([^"]+)"', html2)
    if pl: marks = marks[:4]
    if sorted(marks) != sorted(reps): p.append(('report marks', len(marks), len(reps)))
    return p
check('C7', 'timeline dots: one per gift, sums equal totals, rings = joint; one mark per lobbying report', c7)

def c8(pl):
    bars = [b for b in rd(B / 'bars.tsv') if b['kind'] != 'counted']; wh = {(r['member'], r['kind']): float(r['usd']) for r in rd(T / 'where.tsv')}; p = []
    if pl: bars = [dict(bars[0], usd='48000.00')] + bars[1:]
    for b in bars:
        if abs(wh[(b['member'], b['kind'])] - float(b['usd'])) > .01: p.append((b['member'], b['kind']))
    for k in KEYS:
        if abs(sum(float(b['usd']) for b in bars if b['member'] == k) - F[f'{k}_counted_usd']) > .01: p.append((k, 'sum'))
    cb = [b for b in rd(B / 'bars.tsv') if b['kind'] == 'counted']
    p += [b['member'] for b in cb if abs(float(b['usd']) - F[b['member'] + '_counted_usd']) > .01]
    return p
check('C8', 'where-it-ended-up bars equal where.tsv and the totals', c8)

def c9(pl):
    rows = [(r['eid'], r['pages'], r['passage']) for r in rd(T / 'contacts.tsv')] + [(r['lid'], r['page'], r['passage']) for r in rd(T / 'landmarks.tsv') if r['page']]
    if pl: rows.append(('X', rows[0][1], 'Chairman Mast hosted a public hearing with Jensen Huang'))
    p = []
    for i, pages, passage in rows:
        for pgn, ps in zip(pages.split(' || '), passage.split(' || ')):
            if norm(ps).rstrip('.') not in norm((PG / 'txt' / (pgn + '.txt')).read_text(errors='replace')): p.append(i)
    return p
check('C9', 'contact and landmark passages on their pages', c9)

def c10(pl):
    srcs = {p.name: p.read_text() for p in (HERE / 'tools').glob('*.py') if p.name != 'checks.py'}
    if pl: srcs['x.py'] = "r['stance']"
    return [n for n, s in srcs.items() if re.search(r"\[['\"]stance(_basis)?['\"]\]", s)]
check('C10', 'the posts stance column is never read', c10)

def c11(pl):
    gv = rd(T / 'givers.tsv'); shown = rd(B / 'givers_shown.tsv'); p = []
    if pl: shown = shown[1:]
    want = {r['person_key'] for r in gv if float(r['usd']) >= 300}
    multi = {r['person_key'] for r in gv if int(r['members_n']) > 1}; kh = {r['person_key'] for r in gv if float(r['to_khanna']) >= 300}
    got = {r['person_key'] for r in shown}
    p += [('not named', k) for k in want - got] + [('named but folded or not counted', k) for k in got - want]
    p += [('card 6 misses', k) for k in multi - {r['person_key'] for r in shown if r['card'] == '6'}]
    p += [('card 7 misses', k) for k in kh - {r['person_key'] for r in shown if r['card'] == '7'}]
    text = {c['card']: c['text'] for c in cards}
    p += [('name not printed', r['name']) for r in shown if r['name'] not in text[r['card']]]
    small = [r['name'] for r in gv if float(r['usd']) < 300]
    p += [('folded giver printed', n) for n in small if any(n in t for t in text.values())]
    return p
check('C11', 'every counted giver of $300+ named as filed; folded givers unnamed', c11)

def c12(pl):
    cc = rd(M / 'bills' / 'companion_counts.tsv'); mnb = rd(M / 'bills' / 'member_named_bills.tsv'); p = []
    bills = rd(T / 'bills.tsv')
    if pl: bills = [dict(b, anthropic_reports='2') if b['family'] == 'AI OVERWATCH Act' else b for b in bills]   # the banking v1 count (S. 4456, Senate number only)
    for b in bills:
        c = [r for r in cc if r['family'] == b['family']]
        want = c[0]['a_either'] if c else [r for r in mnb if r['bill'] == (b['house'] or b['senate'])][0]['reports']
        if want != b['anthropic_reports']: p.append((b['family'], b['anthropic_reports'], want))
    printed = [n for n in nums if n['ref'].startswith('bills.tsv') and n['ref'].endswith(':: anthropic_reports')]
    if not printed: p.append('no report count printed')
    return p
check('C12', 'bill report counts on the either-chamber rule', c12)

def c13(pl):
    have = set()
    for f in T.glob('*.tsv'):
        if f.name in ('chamber_counted.tsv',): continue
        have |= set(re.findall(r'\d{4}-\d\d-\d\d', f.read_text()))
    have = {dlong(x) for x in have}
    texts = [c['text'] for c in cards] + (['on July 4, 2026 a gift'] if pl else [])
    rx = re.compile(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}')
    fixed = {'Nov. 26, 2026', 'Nov. 30, 2026', 'Oct. 20, 2026'}   # filings-on-file date, build date (v4), last report date (in reports.tsv as 2026-10-20)
    return sorted({m.group(0) for t in texts for m in rx.finditer(t) if m.group(0) not in have and m.group(0) not in fixed})
check('C13', 'every full date printed is in the tables', c13)

def c14(pl):
    hs = [c['headline'] for c in cards] + (['$52,000 came in the 13 days after the meeting'] if pl else [])
    return [h[:50] for h in hs if '$' in h and re.search(r'\b(after|before|days|within|ahead of)\b', h, re.I)]
check('C14', 'no headline sets money beside a sequence word', c14)

def c15(pl):
    texts = [c['text'] for c in cards]
    if pl: texts = [c['text'] for c in rd(HERE / 'build-v1' / 'cards_text.tsv')]   # control: the v1 build ("the Huang hearings" in every header)
    p = [m.group(0) for t in texts for m in re.finditer(r'Dec\. 1(?:,? 2026)?[^.;:]{0,25}\bhearing\b|\bhearing (?:on|of) Dec\. 1\b|\b[Hh]earings\b', t)]
    for h in sorted(B.glob('all-*.html')):
        if not pl and re.search(r'\b[Hh]earings\b', re.sub(r'<[^>]+>', ' ', h.read_text())): p.append(('html', h.name))
    if not any('Senate Banking hearing' in c['text'] or 'Banking Committee hearing' in c['text'] for c in cards): p.append('banking hearing not named')
    return p
check('C15', 'no "hearings" anywhere (header, labels, text); Dec. 1 is an interview, Dec. 3 a hearing', c15)

def c16(pl):
    after = {p: p.stat().st_mtime for p in HERE.rglob('*') if p.is_file() and OUT not in p.parents and '__pycache__' not in p.parts}
    if pl: after = dict(after); after[HERE / 'planted.txt'] = time.time()
    return [str(p) for p, m in after.items() if p not in before or before[p] != m]
check('C16', 'nothing written outside the output folder', c16)

def c17(pl):
    texts = [c['text'] for c in cards]
    if pl: texts = texts + ['“The American people need answers.”', '“Congress must immediately pass the AI OVERWATCH Act, Chip Security Act, MATCH Act, and Remote Access Security Act in the NDAA.”']
    p = []
    for t in texts:
        for q in re.findall(r'“([^”]+)”', t):
            q0 = q.strip()
            if len(q0.split()) < 4 or q0[0].islower(): continue   # fragments set in a sentence are not cut quotations
            body = q0.replace('…', '').strip(); n = norm(body).rstrip('.,'); ends, starts = [], []; i = CORPUS.find(n)
            while i >= 0:
                rest = CORPUS[i + len(n):].lstrip(); pre = CORPUS[:i].rstrip()
                ends.append(not rest or not (rest[0].isalnum() or (rest[0] == ',' and rest[1:2] != '"') or rest[0] in '-;'))
                starts.append(not pre or pre[-1] in '.?!"\'|:>/' or pre.endswith(('–', '-')))
                i = CORPUS.find(n, i + 1)
            if ends and not any(ends) and not q0.endswith('…'): p.append(('end', q0[:50]))
            if starts and not any(starts) and not q0.startswith('…') and body[:1].isupper(): p.append(('start', q0[:50]))
    return p
check('C17', 'cut quotations open or close with an ellipsis (headlines too)', c17)

def c18(pl):
    s_ = [r['key'] for r in rd(HERE / 'audit-v4' / 'read_s' / 'findings.tsv') if r['verdict'] != 'confirmed']
    n_ = [i + 2 for i, r in enumerate(rd(HERE / 'audit-v4' / 'read_n' / 'findings.tsv')) if r['verdict'] != 'confirmed' and r['key'] != 'key']
    d = rd(HERE / 'audit-v4' / 'dispositions.tsv')
    if pl: d = d[1:]
    ds = [x['finding'] for x in d if x['reader'] == 's']; dn = [int(x['reader_row']) for x in d if x['reader'] == 'n']
    complete = bool(s_) and bool(n_) and sorted(ds) == sorted(s_) and sorted(dn) == sorted(n_) and all(x['done'] and x['check'] for x in d)
    try: r2 = rd(HERE / 'audit-r200' / 'dispositions.tsv')
    except FileNotFoundError: r2 = []
    if pl: r2 = [dict(x, done='') for x in r2[:1]] + r2[1:]
    complete = complete and bool(r2) and all(x['done'] == 'yes' and x['check'] for x in r2)
    p = []
    for h in sorted(B.glob('all-*.html')):
        has = 'Independently audited; v6.' in h.read_text()
        if has and not complete: p.append(('footer without dispositions', h.name))
        if complete and not has and not pl: p.append(('footer missing', h.name))
    return p
check('C18', 'footer "Independently audited; v6." only with one disposition per non-confirmed finding of both v4 reads and every R200 element done with a check (control: one row removed / undone)', c18)

def c19(pl):
    import json as _j
    from datetime import date as _d
    def shifts(html, ax):
        out = []
        for dte, x, axis in re.findall(r'data-date="(\d{4}-\d\d-\d\d)" data-x="([\d.]+)" data-axis="(main|detail)"', html):
            a0, a1, x0, x1 = ax[axis]; a0, a1 = _d.fromisoformat(a0), _d.fromisoformat(a1); per = (x1 - x0) / (a1 - a0).days
            out.append((abs(float(x) - (x0 + per * (_d.fromisoformat(dte) - a0).days)) / per, dte))
        return out
    ax = _j.loads((B / 'axis.json').read_text()); p = []
    sh = shifts((B / 'all-2.html').read_text(), ax)
    if len([1 for _ in re.finditer(r'data-seq="', (B / 'all-2.html').read_text())]) != F['gifts_n']: p.append('gift marks')
    if pl:   # control: the v2 placement (circles' cx against their gifts' dates, same axis)
        g = {(r['member'], r['seq']): r['date'] for r in rd(T / 'gifts.tsv')}
        v2 = (HERE / 'build-v2' / 'all-2.html').read_text()
        sh = [(abs(float(cx) - (60 + 336 * (_d.fromisoformat(g[(m, q)]) - _d(2025, 2, 15)).days / (_d(2026, 12, 20) - _d(2025, 2, 15)).days)) / (336 / (_d(2026, 12, 20) - _d(2025, 2, 15)).days), g[(m, q)])
              for m, q, cx in re.findall(r'data-member="(\w+)" data-usd="[^"]+" data-seq="(\d+)">(?:<circle|<circle) cx="([\d.]+)"', v2)]
    p += [(round(d, 1), dte) for d, dte in sh if d >= 7.0]
    if not sh: p.append('no marks read')
    return p
check('C19', 'every drawn timeline mark within 7 days of its date (control: the v2 placement)', c19)

V3 = {c['card']: c['text'] for c in rd(HERE / 'build-v3' / 'cards_text.tsv')}
def c20(pl):
    t = {c['card']: c['text'] for c in cards} if not pl else V3; p = []
    for c, x in t.items():
        for rx in (r'First letter to Huang', r'\bSecond letter\b', r'The letters to Huang were', r'\bfirst letter\b'):
            if re.search(rx, x): p.append((c, rx))
    if not re.search(r'Nov\. 4, 2026 The three chair(?:men|s)’ first joint letter \(released Nov\. 5\)|Nov\. 4, 2026 The three chairmen’s first joint letter \(released Nov\. 5\)', t['2']): p.append(('2', 'first joint letter row'))
    if 'Second joint letter' not in t['2']: p.append(('2', 'second joint letter row'))
    if 'April 16, 2025' not in t['14'] or 'Krishnamoorthi' not in t['14']: p.append(('14', 'April 16, 2025 letter'))
    if 'closed-door briefing on Nov. 18' not in t['16'] or 'April 16, 2025' not in t['16']: p.append(('16', 'first letter asked for a briefing'))
    return p
check('C20', 'Nov. 4/5 letter is the chairmen’s first joint letter; the April 16, 2025 letter stated (control: v3 build)', c20)

V4 = {c['card']: c['text'] for c in rd(HERE / 'build-v4' / 'cards_text.tsv')}; V4H = {c['card']: c['headline'] for c in rd(HERE / 'build-v4' / 'cards_text.tsv')}
CT = {c['card']: c['text'] for c in cards}; CH = {c['card']: c['headline'] for c in cards}
def c21(pl):
    t = V4['5'] if pl else CT['5']; p = []
    if 'Nearby on the record' in t: p.append('Nearby on the record')
    for w in ('Crawford: no record of contact with Anthropic is among the pages saved', '(Not counted: a July 21, 2026 Intelligence Committee witness who describes himself as an outside advisor to AI and cybersecurity companies, Anthropic among them; the committee lists him under Johns Hopkins.)'):
        if w not in t: p.append(w[:40])
    if norm('an outside advisor to AI and cybersecurity companies, such as Anthropic.') not in norm((PG / 'txt' / 'repo--HHRG-119-IG00-Wstate-BuchananB-20260721.pdf.txt').read_text()): p.append('statement')
    ev = norm((PG / 'txt' / 'repo--119472.html.txt').read_text())
    if 'Anthropic' in ev or 'Johns Hopkins School of Advanced International Studies' not in ev: p.append('witness listing')
    if 'crawford' in {r['member'] for r in rd(T / 'contact_acts.tsv')}: p.append('count rule')
    return p
check('C21', 'card 5 Crawford note short and plainly not counted (audit F07; control: v4 build)', c21)

def c22(pl):
    texts = [c['text'] for c in cards] + (['Moolenaar has no joint fundraising committee; Nvidia’s lobbyists gave him $2,625'] if pl else [])
    p = [m.group(0) for x in texts for m in re.finditer(r'2,625|2,875|Victory Fund|no joint fundraising committee|neither has a joint|Nvidia’s (?:registered )?lobbyists', x)]
    rows = rd(T / 'records.tsv') + ([{'rid': 'X', 'pages': 'repo--119472.html', 'passage': 'Anthropic witness'}] if pl else [])
    for r in rows:
        for pg, ps in zip(r['pages'].split(' || '), r['passage'].split(' || ')):
            if norm(ps).rstrip('.') not in norm((PG / 'txt' / (pg + '.txt')).read_text(errors='replace')): p.append(r['rid'])
    return p
check('C22', 'sibling statements X04/X05 absent; records.tsv passages on their pages', c22)

def c23(pl):
    rk = {r['key']: r for r in rd(M / 'rankings.tsv')}; mem = {k: dict(v) for k, v in MEM.items()}; p = []
    if pl: mem['crawford']['rank'] = '24'
    t = {c['card']: c['text'] for c in cards}
    for k, m in mem.items():
        if m['rank'] != rk[k]['rank_counted'] or m['rank_text'] != rk[k]['printed_rank_text']: p.append((k, m['rank'], rk[k]['rank_counted']))
        if float(m['counted_usd']) > 0:
            for c in ('1', '12'):
                if f'#{rk[k]["rank_counted"]}' not in t[c]: p.append((k, 'card ' + c))
    return p
check('C23', 'every printed rank equals M/rankings.tsv (cards 1 and 12)', c23)

# ---------------------------------------------------------------- v5 checks (audit-v4); every control is the v4 build or the audit copies
def c24(pl):
    t, h = (V4, V4H) if pl else (CT, CH); p = []
    p += [(c, 'Anthropic’s employees') for c, x in t.items() if 'Anthropic’s employees' in x]
    if 'from people who list Anthropic as their employer' not in h['1']: p.append('card 1 headline')
    if F['givers_emp_field_n'] != F['people_n']: p.append('a counted giver never lists Anthropic as employer')
    if f'on {FMT2["word"](F["occ_only_lines"])} lines, all to Mast, his committee filed Anthropic in the occupation field' not in t['1'] or 'occupation field' not in t['16']: p.append('occupation-field lines not stated')
    return p
check('C24', 'employer wording true for every counted giver (audit F04)', c24)

def c25(pl):
    t, h = (V4, V4H) if pl else (CT, CH); p = []
    acts = rd(T / 'contact_acts.tsv')
    firm = {a['member'] for a in acts if a['act'] != 'recipient' and a['basis'] == 'record'}
    ctx = {a['member'] for a in acts if a['act'] != 'recipient' and a['basis'] == 'context'} - firm
    wa = sum(1 for a in acts if a['member'] == 'warren' and a['act'] != 'recipient'); wr_ = sum(1 for a in acts if a['member'] == 'warren' and a['act'] == 'recipient')
    want = f'{FMT2["word"](len(firm))} of the eight have met, questioned, written to or spoken about the company, and by context a seventh; Warren {FMT2["word"](wa)} times, and Anthropic wrote to her once'
    if want not in h['5'] or len(ctx) != 1 or wr_ != 1: p.append('headline count rule')
    if not re.search(r'(the machine-made transcript names no speaker|machine-made transcript of June 11 names no speaker)', t['5'].replace('The machine-made', 'the machine-made')) or 'Scott is counted only by context' not in t['5']: p.append('Scott basis')
    return p
check('C25', 'card 5 counts by the headline verbs; Scott by context, said so (audit F05, F06, N7)', c25)

def c27(pl):
    t = V4 if pl else CT; p = []
    rec = {r['rid']: r for r in rd(T / 'records.tsv')}
    for rid, w in (('R7', 'accepted the resignation of Jen-Hsun Huang'), ('R8', 'reinstated Jen-Hsun Huang')):
        if rid not in rec or norm(w) not in norm((PG / 'txt' / (rec[rid]['pages'] + '.txt')).read_text(errors='replace')): p.append(rid)
    for c in ('14', '15'):
        if 'its board accepted his resignation as president, chief executive and director on Nov. 11, 2026, and reinstated him on Nov. 22, 2026' not in t[c]: p.append(('line', c))
    return p
check('C27', 'reinstatement and return explained from Nvidia’s 8-Ks on cards 14, 15 (audit F09)', c27)

V5 = {c['card']: c['text'] for c in rd(HERE / 'build-v5' / 'cards_text.tsv')}; V5H = {c['card']: c['headline'] for c in rd(HERE / 'build-v5' / 'cards_text.tsv')}
def c28(pl):
    t = V5 if pl else CT; p = []
    if [r for r in rd(T / 'memo_lines.tsv') if r['person_counted'] == 'no']: p.append('a memo line of a person not counted')
    ra = rd(T / 'reattributions.tsv')
    if len(ra) != 2 or sum(float(r['usd']) for r in ra) != F['reattr_usd']: p.append('reattributions.tsv')
    usd = FMT['usd'](F['reattr_usd'])
    for c, w in (('7', 'A reattributed gift is counted for the person the committee’s report names (FEC rules treat it as that person’s contribution)'),
                 ('16', 'A reattributed gift counts for the person the committee’s report names (FEC rules treat it as that person’s contribution)')):
        if w not in t[c]: p.append(('rule stated', c))
    if f'{usd} of a spouse’s earlier gift, reattributed on {dlong(F["reattr_date"])}' not in t['16']: p.append(('card 16 line', usd))
    for c, x in t.items():
        for bad in ('Not in the count', 'is not in the count', 'not among the', 'The project’s count leaves memo lines out', 'Memo lines are not counted:'):
            if bad in x: p.append(('stale not-counted wording', c, bad))
    if 'Refund or reattribution will be made within 60 days' not in t['7'] or 'his next report, public from Dec. 3–4, 2026, may change it' not in t['7']: p.append('Jandali note')
    return p
check('C28', 'R200: the reattributed $7,000 counted for the person named, said on cards 7 and 16; the not-counted disclosures gone; Jandali note kept (control: v5)', c28)

def c29(pl):
    t = V4 if pl else CT; p = []
    for c in ('2', '16'):
        if 'gift dated by ActBlue’s report, because the campaign did not itemise it' not in t[c] and 'gift is dated by ActBlue’s report, because the campaign did not itemise it' not in t[c]: p.append(c)
    if 'Schedule A' in t['2'] or 'Schedule A' in t['16']: p.append('Schedule A wording')
    return p
check('C29', 'the $50 gift dated by ActBlue’s report, said on cards 2 and 16 (audit N5, N6)', c29)

def c30(pl):
    h = (HERE / 'build-v4' / 'all-2.html').read_text() if pl else (B / 'all-2.html').read_text(); p = []
    if 'Apr <tspan font-weight="700"' not in h: p.append('first year not labelled')
    if len(re.findall(r'data-posts="', h)) != sum(1 for k in KEYS if F['posts_' + k] > 0): p.append('post counts')
    fl = re.search(r'data-lid="E1" data-date="[^"]+" data-x="([\d.]+)" data-axis="detail"><path d="M[\d.]+,[\d.]+ L[\d.]+,[\d.]+ L([\d.]+)', h)
    h2 = re.search(r'data-lid="H1" data-date="[^"]+" data-x="([\d.]+)"', h)
    if not fl or not h2 or float(fl.group(2)) > float(fl.group(1)) or float(h2.group(1)) - 4.4 - float(fl.group(1)) < 2: p.append('flag overlaps the Nov. 4 mark')
    return p
check('C30', 'card 2: first year labelled, post counts beside the ticks, election flag clear of the Nov. 4 mark (audit F12; control: v4)', c30)

def c31(pl):
    t = V4 if pl else CT
    rx = r'rankings\.tsv|members\.sqlite|receiver ledger|R199|BILLSTATUS|Foreign Affairs set|Banking committee set|three-chairmen repository|counted basis|Schedule A'
    return [(c, m.group(0)) for c, x in t.items() for m in re.finditer(rx, x)]
check('C31', 'no internal labels on any card (audit F22; control: v4)', c31)

def c32(pl):
    t = V4 if pl else CT; p = []
    for c, x in t.items():
        y = re.sub(r'“[^”]*”', ' ', x)
        p += [(c, m.group(0)) for m in re.finditer(r'\b[Cc]hairm[ae]n\b|Select Committee on China|Scott’s fund|joint committee(?!s? (?:on|of))', y)]
    if 'The China committee is the House Select Committee on the CCP.' not in t['1']: p.append('China committee named on card 1')
    return p
check('C32', 'one name each: chair, the China committee, joint fundraising committee (audit F17-F19; control: v4)', c32)

W = [  # fix, card, must contain, must not contain (headline 'H' or text 'T')
    ('F03', '4', 'T', 'nothing here says that one explains the other', None),
    ('F08', '14', 'T', 'Also on the record: Khanna shared', 'cuts the other way'),
    ('F10', '2', 'H', 'with the bills of theirs that Anthropic’s lobbying reports name', 'chip bills'),
    ('F11', '2', 'T', 'a dot may sit less than a week from its date', 'stack up and down'),
    ('F13', '13', 'T', 'Before Dec. 1 · in the chairs’ words', None),
    ('F13b', '14', 'T', 'Before Dec. 1 · in the ranking members’ words', None),
    ('F14', '14', 'H', 'Before Dec. 1, two ranking members:', 'three ranking'),
    ('F15', '13', 'H', 'The three House chairs who called Huang in: “The American people need answers on Mr. Huang and Nvidia’s role …”', 'Moolenaar'),
    ('F16', '13', 'T', 'Mast on Fox News (“The Story”), as quoted on Fox News’ live page', '(live page)'),
    ('F20', '9', 'T', 'A joint fundraising committee raises money for several committees at once and passes on each one’s share', None),
    ('F21', '1', 'T', 'Ranking member: the senior member of the minority party.', None),
    ('F24', '4', 'T', 'concerns foreign adversaries extracting features', None),
    ('F25', '11', 'H', 'both the chair, a Republican, and the ranking member, a Democrat, received money', '$'),
    ('F26', '12', 'H', 'Of 433 House members, 283 received nothing', None),
    ('F27', '6', 'H', f'of the {FMT["usd"](F["all_usd"])} to these eight, {FMT["pct"](F["top3_share"])}', None),
    ('F28', '7', 'H', f'More people gave to Khanna, {FMT2["word"](F["khanna_givers_n"])}, than to any other of the eight', None),
    ('F29', '10', 'T', 'Also, the NRSC lists $292,486.63 from five of the nine as passed on through 9 other joint fundraising committees (17 memo lines, as filed); none through Scott’s.', None),
    ('F30', '10', 'H', 'three people who gave to Scott also gave the National Republican Senatorial Committee, which he chairs, $118,600 directly or through WinRed (a Republican fundraising platform)', 'NRSC'),
    ('F33', '5', 'T', 'Warren (Banking)', None),
]
def wcheck(fix, card, where, must, mustnot):
    def fn(pl):
        src = (V4H if where == 'H' else V4) if pl else (CH if where == 'H' else CT)
        x = src[card]; p = []
        if must not in x: p.append(('missing', must[:40]))
        if mustnot and mustnot in x: p.append(('present', mustnot))
        return p
    return fn
for fix, card, where, must, mustnot in W:
    check(f'C33-{fix}', f'card {card}: wording fix {fix} (control: v4)', wcheck(fix, card, where, must, mustnot))

def c34(pl):
    n = {(r['finding'], r['measure']): r for r in rd(T / 'negatives.tsv')}; p = []
    if pl: n[('N8', 'control: Meeks page found')] = dict(n[('N8', 'control: Meeks page found')], n='0')
    if n[('N8', 'control: Meeks page found')]['n'] != '1': p.append('N8 control not found')
    if n[('N8', 'Himes or Khanna said to take part')]['n'] != '0': p.append('N8 hit: card 1 sentence false')
    if int(n[('N9', 'control: Himes MeriTalk page (counted contact) found by the same kind of search')]['n']) < 1: p.append('N9 control')
    if any(not re.search(r'\.(csv|tsv)(\.txt)?$|selected\.txt$', x) for x in n[('N9', 'pages naming Crawford within 400 characters of Anthropic')]['pages'].split('; ') if x): p.append('N9: a page other than a table names Crawford near Anthropic: read it')
    return p
check('C34', 'scoped negatives N8, N9 measured, each with a control hit', c34)

def c35(pl):
    pt = rd(HERE / 'audit-v4' / 'audit-v4-planted.tsv'); p = []
    for r in pt:
        txt = (open(HERE / 'audit-v4' / r['copy'] / f'all-{r["card"]}.html').read() if pl else (B / f'all-{r["card"]}.html').read_text())
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', txt)); txt = re.sub(r'\s+', ' ', txt)
        if r['planted'] in txt: p.append(('planted present', r['card'], r['planted']))
        orig = r['original']
        if r['card'] == '6' and orig == '39.6%': orig = FMT['pct'](F['top3_share'])   # v6 (R200): the true share is recomputed from facts.tsv (the planted 36.9% stays false)
        if orig not in txt: p.append(('true text missing', r['card'], orig))
    return p
check('C35', 'the four planted faults absent, true text present (control: the audit copies)', c35)

def c36(pl):
    t = V4 if pl else CT; p = []
    hf = {r['key']: r for r in rd(HERE.parent / 'hfac' / 'tables' / 'pair_summary.tsv')}['mast']['dec1_role']
    for w in ('Nov. 4', 'Nov. 5', 'briefing on Nov. 18', 'Nov. 12', 'subpoena'):
        if w not in hf: p.append(('hfac dec1_role lacks', w))
    if not all(w in t['16'] for w in ('first joint letter, dated Nov. 4 and released Nov. 5', 'closed-door briefing on Nov. 18', 'or a subpoena')): p.append('card 16 letters')
    hp = (HERE.parent / 'hpsci' / 'build' / 'cards_text.tsv').read_text()
    if not ('first joint letter to Huang (dated Nov. 4)' in hp or ('first joint letter (dated Nov. 4)' in hp and 'first joint letter (released Nov. 5)' in hp)): p.append('hpsci first joint letter wording changed: re-read')   # v6: hpsci v6 wording
    if re.search(r'\b80 reports\b', ' '.join(t.values())): p.append('80 reports')
    if pl and 'chairs’ first joint letter' not in t['2']: p.append('v4 says chairmen')
    return p
check('C36', 'statements shared with the sibling sets agree with their current versions (hfac v5 dec1_role, hpsci v5; control: v4 wording)', c36)

def c37(pl):
    t, h = (V5, V5H) if pl else (CT, CH); p = []
    rk = {r['key']: r for r in rd(M / 'rankings.tsv')}['khanna']; usd = FMT['usd'](float(rk['counted']))
    if (F['khanna_counted_usd'], F['khanna_people'], F['khanna_gifts'], F['khanna_rank']) != (float(rk['counted']), int(rk['people']), int(rk['gifts']), int(rk['rank_counted'])): p.append('facts != rankings.tsv')
    if f'{usd} #{rk["rank_counted"]} of 433 House members · {rk["people"]} people' not in t['1']: p.append('card 1')
    if f'More people gave to Khanna, {FMT2["word"](int(rk["people"]))},' not in h['7'] or f'All to Khanna {usd}' not in t['7']: p.append('card 7')
    if f'Khanna ranking member, D {usd}' not in t['11']: p.append('card 11')
    if f'Khanna #{rk["rank_counted"]}' not in t['12']: p.append('card 12')
    if f'Khanna {usd}' not in t['2']: p.append('card 2 lane label')
    html2 = (HERE / 'build-v5' / 'all-2.html').read_text() if pl else (B / 'all-2.html').read_text()
    dots = rd(HERE / 'build-v5' / 'dots.tsv') if pl else rd(B / 'dots.tsv')
    ra = {(r['file'], r['tran']) for r in rd(M / 'reattributions_applied.tsv') if r['member'] == 'khanna' and r['kind'] == 'reattributed_in'}
    drawn = re.findall(r'data-reattr="(\d+):(\d+)"', html2)
    if sorted(drawn) != sorted(ra) or len(drawn) != len(set(drawn)): p.append(('reattr marks', drawn))
    g = {(x['member'], x['seq']): x for x in rd(T / 'gifts.tsv')}
    kd = [x for x in dots if x['member'] == 'khanna']
    if abs(sum(float(x['usd']) for x in kd) - float(rk['counted'])) > .01: p.append('khanna dots sum')
    rd_ = [x for x in kd if x['shape'] == 'reattr']
    if sorted((g[('khanna', x['seq'])]['filing_file'], g[('khanna', x['seq'])]['filing_tran']) for x in rd_) != sorted(ra): p.append('reattr dots')
    if 'gift reattributed from a spouse’s earlier gift' not in t['2']: p.append('legend')
    return p
check('C37', 'Khanna’s figures equal M/rankings.tsv on cards 1, 2, 7, 11, 12; the two reattributed lines drawn once as their own shape and summed once (control: v5 build)', c37)

def c38(pl):
    t = V5 if pl else CT; p = []
    g = rd(T / 'gain_nonum.tsv')
    if len(g) != 2 or {r['class'] for r in g} != {'in-house', 'outside'}: p.append('gain_nonum rows')
    w = ('Listed apart, not counted: two reports name the GAIN AI Act without a bill number: Anthropic’s own report for July–Sept. 2025, which names it as Senate amendment 3505 to S. 2296, '
         'and Aquia Group’s for Oct.–Dec. 2025, by name.')
    for c in ('4', '16'):
        if w not in t[c]: p.append(('basis sentence', c))
    for r in g:
        if norm(r['words_as_filed']) not in norm((PG / 'txt' / (r['page'] + '.txt')).read_text(errors='replace')): p.append(('words', r['uuid']))
    if re.search(r'more reports name the GAIN AI Act with no bill number|reports naming a bill without its number are stated apart', ' '.join(t.values())): p.append('old wording')
    return p
check('C38', 'one basis for the GAIN AI Act reports without a number, the same sentence on cards 4 and 16 (control: v5)', c38)

def c39(pl):
    t = V5 if pl else CT; p = []
    bk = ' '.join(r['text'] for r in rd(HERE.parent / 'banking' / 'build' / 'cards_text.tsv'))
    hp = ' '.join(r['text'] for r in rd(HERE.parent / 'hpsci' / 'build' / 'cards_text.tsv'))
    for w in ('the chair cited the letter, by a machine-made transcript', 'the committee says Scott led the hearing',
              'accepted Huang’s resignation as president, chief executive and director on Nov. 11, 2026, and reinstated him on Nov. 22 (Nvidia’s Form 8-K filings)',
              'people who list Anthropic as their employer'):
        if w not in bk: p.append(('banking v5 changed: re-read', w[:40]))
    if 'one by name, one as Senate amendment 3505' not in hp: p.append('hpsci v6 GAIN wording changed: re-read')
    if 'the chair cites the letter, by a machine-made transcript (no speaker named; the committee says Scott led the hearing' not in t['5']: p.append('card 5 June 11')
    for c in ('14', '15'):
        if 'Nvidia’s Form 8-K filings: its board accepted his resignation as president, chief executive and director on Nov. 11, 2026, and reinstated him on Nov. 22, 2026' not in t[c]: p.append(('Huang line', c))
    rel = norm((PG / 'txt' / 'banking--banking_ai_release_20260611.html.txt').read_text(errors='replace'))
    if 'Chairman Scott Leads AI Hearing' not in rel or 'June 11, 2026' not in rel: p.append('release page')
    return p
check('C39', 'statements shared with Banking v5 and Intelligence v6 agree (June 11 attribution, Huang line, GAIN basis; control: v5)', c39)

with open(OUT / 'checks_result.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['check', 'what', 'result', 'problems', 'control', 'detail']); w.writerows(RES)
for r in RES: print('\t'.join(map(str, r)))
print(f'checks: {len(RES)}, FAIL {sum(1 for r in RES if r[2] != "PASS")}')
sys.exit(1 if any(r[2] != 'PASS' for r in RES) else 0)
