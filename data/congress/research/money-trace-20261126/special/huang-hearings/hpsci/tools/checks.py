"""Checks for the hpsci pair set. Run: python3 -I -B tools/checks.py   (writes only build/checks/; ends "checks: N, FAIL k").
Every check recomputes from tables/ (or the project tables they come from), never from build/facts.tsv, and has a planted control
that must fail (a check whose control passes is itself a FAIL)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, html, struct, json, subprocess
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
T, B, P = HERE / 'tables', HERE / 'build', HERE / 'pages'
OUTD = B / 'checks'
OUTD.mkdir(exist_ok=True)
csv.field_size_limit(10 ** 9)
RES = []


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def page_text(p):
    p = Path(p)
    if p.suffix == '.pdf':
        return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True).stdout
    t = p.read_bytes().decode('utf-8', 'replace')
    if p.suffix in ('.html', '.xml'):
        t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(t)


def check(cid, what, fn, real, planted):
    ok_real, det = fn(real)
    ok_ctrl, _ = fn(planted)
    status = 'PASS' if ok_real and not ok_ctrl else 'FAIL'
    if ok_ctrl:
        det += ' | CONTROL PASSED (check cannot fail)'
    RES.append((cid, status, what, det))


def vis(h):
    h = re.sub(r'<style>.*?</style>', '', h, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()
CT = {int(r['card']): r for r in rd(B / 'cards_text.tsv')}
# v6: who gave moved to card 2; the v5 cards renumbered (old -> new) for controls built from earlier builds
OLD2NEW = {1: 1, 2: 3, 3: 4, 4: 5, 5: 6, 6: 2, 7: 7}
def prev_build(v):
    return {OLD2NEW[int(r['card'])]: r['text'] for r in rd(HERE / f'build-{v}/cards_text.tsv')}
PREV5 = prev_build('v5'); PREV4 = prev_build('v4')
PREV6 = {int(r['card']): r['text'] for r in rd(HERE / 'build-v6/cards_text.tsv')}   # v7: the v6 build, same card order
PREV7 = {int(r['card']): r['text'] for r in rd(HERE / 'build-v7/cards_text.tsv')}   # v8: the v7 build, same card order
PREV8 = {int(r['card']): r['text'] for r in rd(HERE / 'build-v8/cards_text.tsv')}
PREV11 = {int(r['card']): r['text'] for r in rd(HERE / 'build-v11/cards_text.tsv')}   # v12: the v11 build (controls)   # v9: the v8 build, same card order
EMPP = 'people who list Anthropic as their employer'
TEXT = {i: r['text'] for i, r in CT.items()}
ALLT = ' '.join(TEXT.values())
G = rd(T / 'gifts.tsv')
OTH = rd(T / 'other_money.tsv')
NC = rd(T / 'not_counted.tsv')
COM = rd(T / 'committee_members.tsv')
BL = rd(T / 'bills.tsv')
REPS = rd(T / 'reports.tsv')
RCN = rd(T / 'reconcile_chairmen_repo.tsv')
Q = rd(T / 'quotes.tsv')
RANK = {r['key']: r for r in rd(M / 'rankings.tsv')}
SMALL9 = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online giving platform '
          '(ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')   # v9 (brief C): the one sentence for all five sets, typed here from the brief

# ---- allowed dollar values, recomputed
def money_set():
    s = set()
    tot = {}
    for g in G:
        v = float(g['usd']); s.add(v)
        tot[g['member']] = tot.get(g['member'], 0) + v
        for key in [(g['member'], g['to']), (g['giver_as_filed'], g['member']), ('day', g['giver_as_filed'], g['date'])]:
            tot[key] = tot.get(key, 0) + v
    s |= set(tot.values())
    s.add(sum(float(g['usd']) for g in G))
    s.add(sum(float(g['usd']) for g in G if '2026-07-01' <= g['date'] <= '2026-10-31'))
    for mm in ('crawford', 'himes'):
        s.add(sum(float(g['usd']) for g in G if g['member'] == mm and '2026-07-01' <= g['date'] <= '2026-10-31'))
    s |= {float(o['usd']) for o in OTH}
    s.add(sum(float(r['usd']) for r in NC))
    s |= {round(float(c['counted'])) for c in COM if c['counted']}
    s |= {float(r['repository_usd']) for r in RCN}
    s.add(tot['crawford'] - sum(float(r['repository_usd']) for r in RCN if r['item'].startswith('employees')))
    s.add(0.0)
    for r in rd(T / 'lobbyists_both.tsv'):   # v9: lobbyists' gifts, both companies (totals, splits, from-2024 basis) and each confirmed line
        s |= {float(r[c]) for c in ('usd', 'named_usd', 'other_usd', 'firm_pac_usd', 'usd_from_2024')}
    for r in rd(T / 'lobby_confirm.tsv'):
        s.add(float(r['usd']))
    return {round(x) for x in s}


ALLOWED = money_set()


def c_money(text):
    bad = []
    text = text.replace('only once that person’s gifts to it pass $200;', '')   # v9: the FEC's itemizing line (common sentence), a fixed legal number, allowed only there
    for m in re.finditer(r'\$([0-9][0-9,]*)(?:\.\d+)?(?!\s*(?:million|billion))', text):
        v = int(m.group(1).replace(',', ''))
        if v not in ALLOWED:
            bad.append(m.group(0))
    return (not bad, f'{len(re.findall(r"[$][0-9]", text))} dollar figures; not derivable: {bad[:5]}')


check('C1', 'every printed dollar figure is recomputed from the tables', c_money, ALLT, ALLT + ' $12,345 ')

# ---- percentages
pair = sum(float(g['usd']) for g in G)
def r0(x):
    return int(Decimal(str(100 * x)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
PCT = {r0(sum(float(g['usd']) for g in G if '2026-07-01' <= g['date'] <= '2026-10-31') / pair),
       r0(sum(float(g['usd']) for g in G if g['giver_as_filed'].startswith('LOFGREN')) / pair)}
def c_pct(text):
    got = {int(x) for x in re.findall(r'(\d+)%', text)}
    return (got <= PCT and PCT <= got, f'printed {sorted(got)}; recomputed {sorted(PCT)}')
check('C2', 'every percentage is recomputed (81% window, 47% Lofgren)', c_pct, ALLT, ALLT + ' 82% ')

# ---- counts and ranks
voting = [c for c in COM if c['key']]
vals = sorted([float(c['counted']) for c in voting], reverse=True)
def comrank(k):
    v = float(next(c['counted'] for c in voting if c['key'] == k))
    return 1 + sum(1 for x in vals if x > v)
house = [r for r in RANK.values() if r['chamber'] == 'H' and not r['is_candidate']]
cb = [b for b in BL if b['member'] == 'crawford']
cbn = [b for b in cb if int(b['anthropic_reports_either']) > 0]   # v11: his chip-export bills a report filed for Anthropic names (H.R. 6322 is not)
W11 = {3: 'three', 4: 'four', 5: 'five'}
uu = set()
for b in cb:
    uu |= set(b['report_uuids'].split())
cen = rd(T / 'ld2_census.tsv')
ps = {r['member']: r for r in rd(T / 'posts_span.tsv')}
pm = rd(T / 'posts_matched.tsv')
from datetime import date
win = [g for g in G if '2026-07-01' <= g['date'] <= '2026-10-31']
letter = next(q for q in Q if q['qid'] == 'D3')['date']
days = (date.fromisoformat(letter) - date.fromisoformat(max(g['date'] for g in win))).days
EXP = [
    (1, f'from {len({g["giver_as_filed"] for g in G})} {EMPP}'),
    (1, f'from {len({g["giver_as_filed"] for g in G if g["member"] == "crawford"})} people, #{RANK["crawford"]["rank_counted"]} of the {len(house)} serving House members'),
    (1, f'#{RANK["himes"]["rank_counted"]} (tied)'),
    (1, f'The committee’s {len(voting)} voting members'),
    (1, f'The other {sum(1 for c in voting if float(c["counted"]) == 0)} got none'),
    (1, 'the sixth most' if comrank('himes') == 6 else 'XX'),
    (1, 'The chair got the most' if comrank('crawford') == 1 else 'XX'),
    (4, f'name {W11[len(cbn)]} of the {W11[len(cb)]} chip-export bills Crawford cosponsors;'),   # v12 wording: the report totals stand in the table's total row (C118)   # v10 (audit-r5 read_s-007): no parenthesis; C95 recomputes the table label
    (4, f'({sum(1 for r in REPS if r["uuid"] in uu and r["in_house"] == "1")} by Anthropic, {sum(1 for r in REPS if r["uuid"] in uu and r["in_house"] != "1")} by its outside firms)'),
    (3, f'none of the {sum(1 for r in cen if r["form"] == "LD-2")} lobbying reports filed for Anthropic names H.R. 9624' if not any(r['names_hr9624'] == 'yes' for r in cen) else 'XX'),
    (5, f'${pair - sum(float(g["usd"]) for g in win):,.0f} in Aug.–Sept. 2025'),
    (5, f'Of the shaded ${sum(float(g["usd"]) for g in win):,.0f}, ${sum(float(g["usd"]) for g in win if g["member"] == "crawford"):,.0f} went to Crawford and ${sum(float(g["usd"]) for g in win if g["member"] == "himes"):,.0f} to Himes'),
    (6, f'{sum(1 for p in pm if p["member"] == "crawford")} of Crawford’s {ps["crawford"]["rows"]}'),
    (6, f'{sum(1 for p in pm if p["member"] == "himes")} of Himes’s {ps["himes"]["rows"]}'),
    (2, f'{len({g["giver_as_filed"] for g in G})} people, {len(G)} gifts'),
    (2, f'in {sum(1 for g in G if g["giver_as_filed"].startswith("LOFGREN"))} gifts on one day'),
]
def c_counts(texts):
    miss = [s for i, s in EXP if norm(s) not in norm(texts[i])]
    return (not miss, f'{len(EXP)} count phrases; missing: {miss[:3]}')
planted = dict(TEXT); planted[4] = planted[4].replace('four of the five chip-export', 'four of the six chip-export')   # v12: the r7 planted fault
check('C3', 'counts, ranks and day spans recomputed and found in the card text', c_counts, TEXT, planted)

# ---- bar labels and table cells (HTML)
def cells(card):
    h = (B / f'hpsci-{card}.html').read_text()
    return re.findall(r'<td class="(a|nv)">(\d*)</td>', h), re.findall(r'<span class="v">\$([0-9,]+)</span>', h)
def c_cells(h2h3):
    c2, c3, bars = h2h3
    want2 = []   # v6: the statements card (3) carries no table; the set's one bills table is on card 4
    want3 = []
    for b in cb:
        want3 += [('a', b['anthropic_reports_either']), ('nv', b['nvidia_reports_either'])]
    want3 += [('a', str(len(uu))), ('nv', str(len(rd(T / 'nvidia_reports_any.tsv'))))]   # v12: Nvidia's total beside Anthropic's
    wantbars = [f'{round(float(c["counted"])):,}' for c in sorted(voting, key=lambda c: (-float(c['counted']), c['name_as_listed'])) if float(c['counted']) > 0]
    return (c2 == want2 and c3 == want3 and bars == wantbars, f'card 2 cells {len(c2)}, card 3 cells {len(c3)}, card 1 bars {len(bars)}')
c2, _ = cells(3); c3, _ = cells(4); _, bars = cells(1)
check('C4', 'table cells (card 4; none on card 3) and bar labels (card 1) equal the tables', c_cells, (c2, c3, bars), (c2, c3[:-1] + [('a', '11')], bars))

# ---- quotations
QS = [q['quote'] for q in Q]
def c_quotes(texts):
    bad = []
    for i, t in texts.items():
        for m in re.finditer(r'“([^”]{25,})”', t):
            s = norm(m.group(1)).rstrip(',.')
            s = re.sub(r'^…\s*|\s*…$', '', s)   # v5: a cut quotation marked with an ellipsis is checked without it
            if not any(s in norm(q) for q in QS) and not any(s in norm(t['phrase']) and t['found'] == 'yes' for t in rd(T / 'terms.tsv')):
                bad.append((i, s[:50]))
    return (not bad, f'quotations on cards checked against quotes.tsv; not found: {bad[:3]}')
planted = dict(TEXT); planted[6] = planted[6].replace('possibly against the interests', 'plainly against the interests')
check('C5', 'every quotation of 25+ characters on a card is a quotation in quotes.tsv', c_quotes, TEXT, planted)

POSTS = M.parents[1] / 'research/posts-study-20261126/posts_all.tsv'
def c_src(rows):
    bad = []
    posts = None
    for q in rows:
        if q['source'].startswith('posts_all.tsv#'):
            if posts is None:
                posts = {r['url']: r['text'] for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t')}
            t = posts[q['source'].split('#', 1)[1]]
        else:
            t = page_text(P / q['source'])
        if norm(q['quote']) not in norm(t):
            bad.append(q['qid'])
    return (not bad, f'{len(rows)} quotations re-read from their sources; not found: {bad}')
pl = [dict(q) for q in Q]; pl[0]['quote'] = pl[0]['quote'].replace('starve', 'feed')
check('C6', 'every quotation in quotes.tsv is word for word in its saved page or post', c_src, Q, pl)

# ---- private details
PAT = re.compile(r'\b\d{2,5}\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\s(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Way|Drive|Dr|Lane|Ln)\b|[\w.]+@[\w.]+\.\w+|\(?\d{3}\)?[-. ]\d{3}[-.]\d{4}')
def c_priv(text):
    hits = PAT.findall(text)
    return (not hits, f'street address, email or phone patterns: {hits[:3]}')
check('C7', 'no street address, email or phone on any card', c_priv, ALLT, ALLT + ' 2701 Benvenue Ave ')

# ---- heights and count
def png_h(p):
    with open(p, 'rb') as f:
        f.read(16); w, h = struct.unpack('>II', f.read(8))
    return w, h
def c_dims(ps):
    dims = [png_h(p) for p in ps]
    return (len(ps) <= 10 and all(w == 1290 and h <= 3300 for w, h in dims), f'{len(ps)} cards; sizes {dims}')
pngs = sorted(B.glob('hpsci-*.png'), key=lambda p: int(p.stem.split('-')[1]))
check('C8', 'at most 10 cards, each 1290 px wide and at most 3300 px tall', c_dims, pngs, pngs + pngs + pngs[:1])

# ---- story file
def c_story(rows):
    st = {int(r['card']): r['headline'] for r in rows}
    return (st == {i: r['headline'] for i, r in CT.items()} and len(st) == len(pngs), f'{len(st)} story rows')
srows = rd(HERE / 'story.tsv')
pl = [dict(r) for r in srows]; pl[1]['headline'] = 'something else'
check('C9', 'story.tsv headlines equal the built headlines, one row a card', c_story, srows, pl)

# ---- fairness line on every card
def c_fair(texts):
    miss = [i for i, t in texts.items() if 'A record shows dates, not a motive' not in t]
    return (not miss, f'cards without the line: {miss}')
pl = dict(TEXT); pl[3] = pl[3].replace('A record shows dates, not a motive', '')
check('C10', 'every card carries "A record shows dates, not a motive"', c_fair, TEXT, pl)

# ---- bills: roles against the bill status files; Himes has no named bill in the project table
NB = rd(M / 'bills/member_named_bills.tsv')
def c_bills(nb):
    h = [r for r in nb if r['key'] == 'himes']
    c = [r for r in nb if r['key'] == 'crawford']
    roles = all('C001087' in (P / f'BILLSTATUS-119{b["code"]}.xml').read_text() and 'H001047' not in (P / f'BILLSTATUS-119{b["code"]}.xml').read_text() for b in cb)
    no2683 = 'C001087' not in (P / 'BILLSTATUS-119hr2683.xml').read_text()
    phr = all(norm(b['plain_source_phrase']) in norm(page_text(P / f'BILLSTATUS-119{b["code"]}.xml')) for b in cb)
    return (not h and len(c) == len(cbn) and roles and no2683 and phr, f'himes named bills {len(h)}; crawford {len(c)}; roles in status files {roles}; not on H.R. 2683 {no2683}; plain words rest on source phrases {phr}')
check('C11', 'bill roles, plain words and "none of Himes’s bills" against the bill files', c_bills, NB, NB + [{'key': 'himes'}])

# ---- interview date and form in the committees' and chairmen's own words
def c_hear(rows):
    d = {q['qid']: q for q in rows}
    return ('December 1' in d['D1']['quote'] and 'closed-door, transcribed interview on December 1, 2026' in d['D4']['quote'] and 'December 1' in d['D2']['quote'],
            'D1 (Nov. 17 release), D2 (Nov. 23), D4 (Nov. 12 letter)')
pl = [dict(q) for q in Q]
for q in pl:
    if q['qid'] == 'D4':
        q['quote'] = q['quote'].replace('December 1', 'December 3')
check('C12', 'Dec. 1 and its form as the letters and releases state them', c_hear, Q, pl)

# ---- timeline: every gift drawn once, sum equal to the total
MK = rd(B / 'marks.tsv')
def c_marks(mk):
    gm = [m for m in mk if m['what'] == 'gift']
    return (len(gm) == len(G) and abs(sum(float(m['usd']) for m in gm) - pair) < 0.01, f'{len(gm)} gift dots, ${sum(float(m["usd"]) for m in gm):,.0f}')
check('C13', 'the dot timeline draws every counted gift once; dots sum to the total', c_marks, MK, MK + [MK[0]])

# ---- totals equal rankings.tsv; pair summary agrees
PS = rd(T / 'pair_summary.tsv')
def c_rank(ps_rows):
    ok = all(abs(float(r['counted_usd']) - float(RANK[r['key']]['counted'])) < 0.005 and r['rank'] == RANK[r['key']]['rank_counted'] for r in ps_rows)
    return (ok and len(ps_rows) == 2, 'pair_summary vs rankings.tsv')
pl = [dict(r) for r in PS]; pl[0]['counted_usd'] = '1.00'
check('C14', 'printed totals and ranks equal rankings.tsv (pair_summary.tsv)', c_rank, PS, pl)

# ---- sources hashed
def c_sha(rows):
    import hashlib
    bad = [r['file'] for r in rows if hashlib.sha256((P / r['file']).read_bytes()).hexdigest() != r['sha256']]
    return (not bad, f'{len(rows)} sources re-hashed; mismatched {bad[:3]}')
SR = rd(P / 'SOURCES.tsv')
pl = [dict(r) for r in SR]; pl[0]['sha256'] = '0' * 64
check('C15', 'every saved source matches its recorded sha256', c_sha, SR, pl)


# ================= v2 checks (one per audit finding fixed), each with a planted control
# A21: card 4's headline speaks of timing only; the card states the letter's cited reason and who signed
LTR = page_text(P / 'hfac-20261104-letter.txt')
def c_a21(texts):
    h = CT[5]['headline'] if texts is TEXT else texts['h4']
    t = texts[5]
    signers_ok = all(n in LTR for n in ('Mast', 'Moolenaar', 'Crawford')) and 'Himes' not in LTR
    ok = ('letter' not in h.lower() and 'Huang' not in h and 'Recent reports raise significant national security concerns' in t
          and 'Himes did not' in t and signers_ok and 'Election Day' in t and 'A record shows dates, not a motive' in t)
    return (ok, f'headline: {h[:60]}...; letter signers Mast/Moolenaar/Crawford, not Himes: {signers_ok}')
TX = dict(TEXT); TX['h4'] = CT[5]['headline']
pl = dict(TEXT); pl['h4'] = CT[5]['headline'] + '; the first letter to Huang came 31 days later'
check('C16', 'A21: card 4 headline on timing only; letter cites news, Himes did not sign; Election Day on the card', c_a21, TX, pl)

# A29/A30: no address or street word on any card; the not-counted giver is not named
ADDR = re.compile(r'\b(street|streets|address|addresses|avenue|ave|boulevard|blvd|zip|apt|suite)\b', re.I)
NCN = [r['giver'] for r in rd(T / 'not_counted.tsv')]
def c_a29(texts):
    hits = [(i, m.group(0)) for i, t in texts.items() for m in ADDR.finditer(t)]
    names = [n for n in NCN for t in texts.values() if n.split(',')[0].strip().title() in t]
    return (not hits and not names, f'address words: {hits[:3]}; not-counted names printed: {sorted(set(names))}')
pl = dict(TEXT); pl[2] = pl[2] + ' other filings list the same name and street'
check('C17', 'A29/A30: no street or address word on any card; the not-counted giver is not named', c_a29, TEXT, pl)
pl2 = dict(TEXT); pl2[6] = pl2[6] + ' Tao Lin'
check('C17b', 'A30 control 2: a printed not-counted name fails', c_a29, TEXT, pl2)

# A10: card 2 headline says three of the chairmen's four, counted from the two quotations
QD = {q['qid']: q['quote'] for q in Q}
FOUR = ['AI OVERWATCH Act', 'Chip Security Act', 'MATCH Act', 'Remote Access Security Act']
def c_a10(h):
    n_ch = sum(1 for b in FOUR if b in QD['C2']); n_both = sum(1 for b in FOUR if b in QD['C2'] and b in QD['A1'])
    words = {3: 'three', 4: 'four'}
    return (f'urged passage of {words.get(n_ch)} chip-export bills' in h and f'urged {words.get(n_both)} of them' in h and 'the same three' not in h, f'chairmen {n_ch}, both {n_both}')   # v10 wording (audit-r5 read_s-008)
check('C18', 'A10: card 3 headline states three of the four bills the chairmen listed', c_a10, CT[3]['headline'], 'Ten days apart, Crawford and Anthropic urged Congress to pass the same three chip-export bills')

# A11: Heck's title only as the agenda prints it, attributed; the other title noted
def c_a11(t):
    return ('Sarah Heck of Anthropic, on X' in t and 'agenda in a House travel filing prints her as' in t and 'Atlantic Council roster' in t and 'Head of External Affairs' in t
            and 'Anthropic’s head of public policy' not in t, 'attribution line and note')
check('C19', 'A11: Heck’s title attributed to the agenda, other title noted', c_a11, TEXT[3], TEXT[3].replace('Sarah Heck of Anthropic, on X', 'Sarah Heck, Anthropic’s head of public policy, on X'))

# A22 -> v7 (audit-r3 ruling): no "Himes on Anthropic" label on the figure; the May 12 row gives the occasion (MeriTalk page) and the limit
MER = norm(page_text(P / 'meritalk-20260512-himes.html'))
def c_a22(h):
    svgs = ''.join(re.findall(r'<svg.*?</svg>', h, flags=re.S))
    t = vis(h)
    ok = ('May 12' not in re.sub(r'<[^>]+>', ' ', svgs) and 'Himes on Anthropic' not in svgs and 'at a Politico summit, on the administration’s conflict with Anthropic' in t
          and 'Politico Security Summit' in MER and 'conflict between the Trump administration and Anthropic' in MER and 'not why anyone gave' not in t)
    return (ok, 'May 12: no figure label; row with occasion; v12 (audit-r7 r7s-009): no "not why anyone gave" tag (the footer limit covers it)')
H4 = (B / 'hpsci-5.html').read_text()
check('C20', 'A22 -> v7/v12: no May 12 label on the figure; the May 12 row gives the occasion, without the "not why anyone gave" tag (control: the v11 card 5)', c_a22, H4, (HERE / 'build-v11/hpsci-5.html').read_text())

# A23 as ruled (R199, Kevin): AnthroPAC drawn on the day the PAC reported sending it, not the receiving committee's date; the legend says so
def c_a23(mk):
    om = [o for o in rd(T / 'other_money.tsv') if o['channel'].startswith('AnthroPAC')]
    drawn = [m for m in mk if m['what'] == 'other money' and m['shape'] == 'square']
    ok = len(drawn) == len(om) and all(any(m['date'] == o['date'] and o['date'] != o['recipient_date'] for m in drawn) for o in om)
    ok = ok and all(o['record'].startswith('HM') for o in om)   # the date comes from the pack row of AnthroPAC's own report
    return (ok and 'day it reported sending' in TEXT[5], f'{len(drawn)} squares at the PAC-reported dates {[m["date"] for m in drawn]}')
pl = [dict(m) for m in MK]
for m in pl:
    if m['what'] == 'other money' and m['shape'] == 'square':
        m['date'] = next(o['recipient_date'] for o in rd(T / 'other_money.tsv') if o['usd'] == m['usd'] and o['channel'].startswith('AnthroPAC'))
check('C21', 'A23 (R199): AnthroPAC squares on the day the PAC reported sending; legend says so', c_a23, MK, pl)

# A14: no limit sentence printed twice on one card
LIM = ['A record shows dates, not a motive', 'names a bill, not a position', 'that person’s own money', 'the lobbyist’s own money']   # v9: the person's and the lobbyist's limits are two lines
def c_a14(texts):
    d = [(i, l) for i, t in texts.items() for l in LIM if t.count(l) > 1]
    return (not d, f'repeated: {d}')
pl = dict(TEXT); pl[3] = pl[3] + ' A record shows dates, not a motive. A record shows dates, not a motive.'
check('C22', 'A14: each limit line at most once per card', c_a14, TEXT, pl)

# A33: card 7 states every row of the reconciliation table that this set does not count
def c_a33(t):   # v9: every row where the repository differs from this set is stated on card 7 with the repository's figure (Tiber Creek from 2024; ARI); Ballard is counted (card 2)
    miss = [r['item'] for r in RCN if float(r['repository_usd']) != float(r['this_set_usd']) and f"${round(float(r['repository_usd'])):,}" not in t]
    words = all(w in t for w in ('Tiber Creek Group', 'Americans for Responsible Innovation', 'it counts from 2024')) and 'Ballard Partners' in TEXT[2]
    return (not miss and words, f'reconciliation rows not stated: {miss}')
check('C23', 'A33: card 7 states the repository’s lines this set does not match (Tiber Creek from 2024, ARI); Ballard counted on card 2', c_a33, TEXT[7], TEXT[7].replace('Americans for Responsible Innovation', 'a group'))


# ================= v3 checks (re-read findings), each with a planted control
SPEC = {q['qid']: q['quote'] for q in Q}
def c_v16(texts):
    bad = []
    for i, t in texts.items():
        for m in re.finditer(r'“([^”]{25,})”', t):
            qt = norm(m.group(1))
            if qt.endswith('.') and not any(norm(v).endswith(qt) or (qt in norm(v) and norm(v)[norm(v).index(qt) + len(qt):][:1] in ('', ' ')) for v in SPEC.values()):
                bad.append((i, qt[-40:]))
    t4 = texts[5]
    ok = (not bad and 'regarding the PRC’s access to sensitive U.S. technology' in t4 and 'Megaspeed executive' in t4)
    return (ok, f'cut quotations closed with a period: {bad[:3]}')
pl = dict(TEXT); pl[5] = pl[5].replace('sensitive U.S. technology”', 'sensitive U.S.”')
pl[5] = pl[5].replace('“Recent reports raise', '“Recent reports raise significant national security concerns.” “Recent reports raise')
check('C24', 'V16: the letter quoted with its subject; no period inside a cut quotation', c_v16, TEXT, pl)
def c_v21(t):
    return ('every cited page' in t and 'every saved page' not in t, 'card 7 sources line')
check('C25', 'V21: card 7 says "every cited page" (SOURCES.tsv lists cited pages)', c_v21, TEXT[7], TEXT[7].replace('every cited page', 'every saved page'))
def c_v25(t):
    seg = t[t.find('Bills.'):t.find('Words.')]
    return ('give roles and dates' in seg and 'were searched for' in seg, 'Bills clause has its verbs')
check('C26', 'V25: the Bills clause on card 7 has its verbs', c_v25, TEXT[7], TEXT[7].replace('were searched for', 'for'))
FOOTW = 'Built Nov. 30, 2026. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders'
def c_ver(texts):   # v7 (rule 5): the footer on every card; no version label and no audit claim
    ok = all(FOOTW in t for t in texts.values()) and not any(re.search(r'Independently audited|\bv\d+\b|not yet re-read', t) for t in texts.values())
    return (ok, 'footer line on every card; no version label')
PREV = PREV4   # the v5 checks below keep the v4 build as their control (renumbered)
check('C27', 'rule 5: every card carries the repository footer, no version label, no "Independently audited" (control: the v6 build)', c_ver, TEXT, PREV6)


# ================= v3 layout check: every drawn mark within 7 days of its date (pair_shift.tsv finding)
def c_shift(mk):
    drawn = [m for m in mk if m['what'] != 'dated row']
    # v13 (audit-r8): the rule restored with no exception (v12's same-day-pair allowance removed)
    bad = [(m['date'], m['x_shift_days']) for m in drawn if abs(float(m['x_shift_days'] or 0)) > 7]
    return (not bad and all(m['x_shift_days'] != '' for m in drawn), f'{len(drawn)} drawn marks; max shift {max(abs(float(m["x_shift_days"])) for m in drawn):.2f} days; over 7: {bad}')
pl = [dict(m) for m in MK]
for m in pl:   # the v3 placement: a ring moved 4 px right per earlier gift in the month (330 px for 593 days)
    if m['what'] == 'gift' and m['shape'] == 'ring' and m['usd'] == '15000.00':
        m['x_shift_days'] = f'{4 * 593 / 330:.2f}'
check('C28', 'every drawn mark on card 4 within 7 days of its date', c_shift, MK, pl)


# ================= v4 checks (nvidia session's read), each with a planted control
def c_allfour(h):
    # v10 (audit-r5 read_s-007, brief): "name all four ..., N reports in all" is allowed only with the count as a total ("in all") and the body saying none names all four
    bad = re.search(r'\ball (4|four) .{0,40}\bin \d+ reports', h, re.I)
    nall = sum(1 for r in REPS if len(set(r['crawford_bills_or_companion'].split('; '))) == len(cb))
    # v11 (audit-r6 read_n-048): he cosponsors five; the headline says four of the five, and no report names all of them
    bad = bad or re.search(r'\ball (4|four|5|five) chip-export', h)
    return (not bad and re.search(r'name four of the five chip-export bills Crawford cosponsors;', h) is not None and 'reports in all' not in h and nall == 0 and 'none names all five' in TEXT[4], f'headline wording; reports naming all: {nall}')   # v12: totals in the table only
check('C29', 'card 4 headline cannot be read as reports naming all four bills', c_allfour, CT[4]['headline'],
      'Anthropic’s lobbying reports name all 4 chip-export bills Crawford cosponsors, in 10 reports; they name none of Himes’s bills')
UN = rd(T / 'bill_reports_no_number.tsv')
def c_unnum(t):
    w = {1: 'one', 2: 'two', 3: 'three'}
    a = sum(1 for r in UN if r['side'] == 'anthropic'); n = sum(1 for r in UN if r['side'] == 'nvidia')
    rec = rd(T / 'reconcile_nvidia_read.tsv')[0]
    ok = (f'{w[a]} more Anthropic reports name the GAIN AI Act without its bill number' in t and f'{w[n]} more Nvidia reports' in t
          and int(rec['nvidia_read']) == int(rec['this_set']) + a)
    return (ok, f'unnumbered: Anthropic {a}, Nvidia {n}; nvidia read {rec["nvidia_read"]} = this set {rec["this_set"]} + {a}')
check('C30', 'card 3 states the reports naming the GAIN AI Act without a number; 10 vs 12 reconciled', c_unnum, TEXT[4], TEXT[4].replace('two more Anthropic', 'three more Anthropic'))


# ================= v5 checks (cross-check xcheck-20261130: X02, X15, X00b, X09); control of each: the v4 build
LET = norm(page_text(P / 'hfac-20261104-letter.txt'))
APR = norm(page_text(P / 'chinaselect-20250416-nvidia-letter.txt'))
QD = {q['qid']: q for q in Q}
MK4 = rd(HERE / 'build-v4/marks.tsv')
def c_x02(arg):
    texts, mk = arg
    t4 = texts[5]
    earlier = 'April 16, 2025' in APR and 'Mr. Jensen Huang' in APR and 'John Moolenaar' in APR and 'Raja Krishnamoorthi' in APR
    dated = 'November 4, 2026' in LET and QD['D3']['date'] == '2026-11-04'
    unqual = [i for i, t in texts.items() if re.search(r'\b[Ff]irst letter\b', t)]          # "first letter" without "joint", any card
    row = re.search(r'The chairmen’s first joint letter \(dated Nov\. 4\)', t4)   # v7: the April 16, 2025 line dropped as filler (audit-r3 read_s); "joint" keeps the claim true
    lab = 'Nov. 4: first joint letter' in t4   # v9: date first, leader line (C83)
    earl = True
    mark = any(m['what'] == 'landmark' and m['date'] == '2026-11-04' and m['source'] == 'quotes.tsv D3' for m in mk)
    ok = earlier and dated and not unqual and bool(row) and lab and earl and mark
    return (ok, f'earlier letter on file {earlier}; Nov. 4 date {dated}; cards with unqualified "first letter": {unqual}; row {bool(row)}; label {lab}; April 16 line {earl}; mark at Nov. 4 {mark}')
check('C31', 'X02: the Nov. 4 letter is the three chairmen’s first joint letter (Moolenaar and Krishnamoorthi wrote April 16, 2025), dated and drawn at Nov. 4',
      c_x02, (TEXT, MK), (PREV, MK4))

SRCQ = [(q['qid'], norm(q['quote']), q['source']) for q in Q if not q['source'].startswith('posts_all')]
_ptc = {}
def _pt(src):
    if src not in _ptc:
        _ptc[src] = norm(page_text(P / src))
    return _ptc[src]
def c_x15(texts):
    bad, seen = [], 0
    for i, t in texts.items():
        for m in re.finditer(r'“([^”]{25,})”', t):
            raw = norm(m.group(1)); cut = raw.endswith('…')
            s = re.sub(r'\s*…$', '', raw).rstrip(',.')
            for qid, qq, src in SRCQ:
                if s in qq and s[:1].isupper():
                    pt = _pt(src); k = pt.find(s)
                    if k >= 0:
                        seen += 1
                        nxt = pt[k + len(s):k + len(s) + 3]
                        if re.match(r' [a-z]', nxt) and not cut:      # the sentence goes on in the source, the card closes it
                            bad.append((i, qid, s[-30:]))
                    break
    return (not bad and seen > 0, f'{seen} sentence-start quotations matched to their pages; cut without an ellipsis: {bad}')
check('C32', 'X15: a quotation cut before its sentence ends carries an ellipsis (L2 on card 4)', c_x15, TEXT, PREV)

RNV = rd(T / 'reconcile_nvidia_read.tsv')[0]
def c_x00b(t):
    a = sum(1 for r in UN if r['side'] == 'anthropic')
    n12 = len(uu) + a
    ok = n12 == int(RNV['nvidia_read']) and f'({n12} with them)' in t and re.search(rf'none names all \w+ {len(uu)} {len(rd(T / "nvidia_reports_any.tsv"))} Counted', t) is not None   # v12: the 10 in the total row
    return (ok, f'{len(uu)} by number + {a} without a number = {n12}; nvidia read {RNV["nvidia_read"]}')
check('C33', 'X00b: card 4 states the wider count (10 + 2 = 12) beside the 10 of the total row (control: the v11 card 4)', c_x00b, TEXT[4], PREV11[4])

ACT = rd(T / 'hr9624_actions.tsv')
BS = (P / 'BILLSTATUS-119hr9624.xml').read_text()
def c_x09(t):
    vv = [r['date'] for r in ACT if 'by Voice Vote' in r['action']]
    rp = [r['date'] for r in ACT if r['action'].startswith('Reported')]
    ok = (vv == ['2026-07-20'] and '<actionDate>2026-07-20</actionDate>' in BS and 'Ordered to be Reported (Amended) by Voice Vote.' in BS
          and 'approved by the committee by voice vote July 20; reported Nov. 18, 2026' in t and rp and rp[0] == '2026-11-18')
    return (ok, f'voice vote {vv}; reported {sorted(set(rp))}')
check('C34', 'X09: card 3 dates the committee’s voice-vote approval of H.R. 9624 (July 20) from its bill status', c_x09, TEXT[3], PREV[3])

def c_filings(texts):
    n1 = sum(1 for r in cen if r['form'] == 'LD-1'); n2 = sum(1 for r in cen if r['form'] == 'LD-2')
    na = sum(1 for r in cen if r['amends'] == 'yes')
    bad = [i for i, t in texts.items() if re.search(rf'\b{len(cen)} (saved )?reports filed for Anthropic', t)]
    ok = n1 + n2 == len(cen) and not bad and f'{len(cen)} saved filings for Anthropic ({n2} lobbying reports, one of them an amendment, and {n1} registrations)' in texts[7] and na == 1
    return (ok, f'census {len(cen)} = {n2} LD-2 + {n1} LD-1; cards calling all {len(cen)} reports: {bad}')
check('C35', 'card 3 re-read (audit-xcheck R-80): the census is filings (LD-2 reports and LD-1 registrations), not all reports', c_filings, TEXT, PREV)


# ================= v6 checks (audit-r2 readers read_n and read_s; session rulings). Control of each: the v5 build (renumbered), unless stated
CT5 = {OLD2NEW[int(r['card'])]: r for r in rd(HERE / 'build-v5/cards_text.tsv')}
H5 = {OLD2NEW[int(p.stem.split('-')[1])]: p.read_text() for p in (HERE / 'build-v5').glob('hpsci-*.html')}
HN = {int(p.stem.split('-')[1]): p.read_text() for p in B.glob('hpsci-*.html')}
def vis(h):
    h = re.sub(r'<style>.*?</style>', '', h, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()
ORDER = [TEXT[i] for i in sorted(TEXT)]

# P: the planted faults of the r2 copies are not in the real build; a motive sentence fails (control: the planted copy itself)
MOTIVE = re.compile(r'for a reason|in return for|in exchange for|to reward|as a reward|to thank him|to buy|to secure his|to influence|quid pro quo|pay(?:ing)? (?:him )?back|because of (?:his|the) (?:letter|bill|vote)', re.I)
def c_planted(texts):
    t = ' '.join(texts.values())
    gone = '#21 of all' not in t and not re.search(r'\b11 reports in all\b', t) and 'followed his letter' not in t
    mot = [(i, m.group(0)) for i, x in texts.items() for m in MOTIVE.finditer(x)]
    return (gone and not mot, f'planted strings absent {gone}; motive phrases {mot[:3]}')
CPY = {}
for d in ('copy_n', 'copy_s'):
    for p in (HERE / 'audit-r2' / d).glob('hpsci-*.html'):
        CPY[(d, int(p.stem.split('-')[1]))] = vis(p.read_text())
check('C36', 'r2 planted controls (#21, 11 reports, "for a reason") absent from the build; no sentence says why a gift was made (control: the copy_s card 2)',
      c_planted, TEXT, {2: CPY[('copy_s', 2)]})
check('C36b', 'C36 control 2: the copy_n cards (#21, 11 reports) fail', c_planted, TEXT, {k[1]: v for k, v in CPY.items() if k[0] == 'copy_n'})

# who gave is card 2, first after the lead; headline names no act beside the gift
ACTW = re.compile(r'\b(letter|bill|interview|hearing|vote|statement|after|before|days? (?:before|after)|chairm[ae]n|Huang|Nvidia)\b', re.I)
def c_who(ct):
    h = ct[2]['headline']
    jp = sum(float(r['reported_to_own_committees']) for r in rd(T / 'jfc.tsv'))
    st = rd(HERE / 'story.tsv')
    ok = ('Lofgren' in h and '47%' in h and 'joint fundraising committee' in h and (jp > 0 or 'none of it is yet reported as passed on' in h)
          and not ACTW.search(h) and st[1]['card'] == '2' and st[1]['headline'] == h and 'own money' in ct[2]['text'])
    return (ok, f'card 2: {h[:70]}...; act words {ACTW.findall(h)}')
check('C37', 'who gave moved to card 2; headline: one giver, 47%, joint fundraising committee, none passed on; no act beside it', c_who, CT, CT5)

# one bills table in the set; the two "fours" told apart; card 3 points to card 4
def c_onetable(hs):
    n = {i: len(re.findall(r'<table(?! class="lb")', h)) for i, h in hs.items()}   # v9: the lobbyists' table on card 2 is not a bills table
    h3 = vis(hs[3]); 
    ok = (sum(n.values()) == 1 and n.get(4) == 1 and 'Card 4 counts the reports' in h3)
    return (ok, f'tables per card {n}')
check('C38', 'one bills table in the set (card 4); card 3 points to it', c_onetable, HN, H5)
def c_fours(ct):
    h3, h4 = ct[3]['headline'], ct[4]['headline']
    fam = [b['family'] for b in cb]; ch = [b for b in FOUR if b in QD['C2']['quote']]
    common = sum(1 for f in fam if f in ch)
    ok = ('three of the four by' in h3 and 'four of the five chip-export bills Crawford cosponsors' in h4 and 'chairmen' not in h4
          and len(fam) == 5 and len(ch) == 4 and common == 3)   # v11 wording
    return (ok, f'chairmen list {len(ch)}, Crawford {len(fam)}, in common {common}')
check('C39', 'cards 3 and 4 tell the chairmen’s four from Crawford’s four (three in common)', c_fours, CT, CT5)

# card 5 note: no "his"; dollars to each by name; no pronoun after the Moolenaar-Krishnamoorthi sentence
def c_his(t):
    s5 = t[5]
    after = ''
    ok = (not re.search(r'\bis his\b|\bBoth had\b', s5) and 'Moolenaar and Krishnamoorthi' not in s5   # v7: the sentence dropped (audit-r3 read_s: filler)
          and re.search(r'went to Crawford and \$[\d,]+ to Himes', s5))
    return (bool(ok), f'next sentence: {after[:60]}')
check('C40', 'card 5: the shaded dollars named for Crawford and Himes; no Moolenaar-Krishnamoorthi filler (control: the v6 build)', c_his, TEXT, PREV6)

# Himes: no bill of his named by Anthropic's reports, recomputed from the saved API listings; method control: Crawford's bills are found
import glob as _g
API = {}
for f in sorted(P.glob('lda-api-anthropic-*.json')):
    for r in json.loads(f.read_text())['results']:
        API[r['filing_uuid']] = r
API = [r for r in API.values() if r['dt_posted'][:10] <= '2026-10-21']   # v7: the last filing on file is Oct. 21
BRX = re.compile(r'\b(H\.?\s?R\.?|S\.?|H\.?\s?J\.?\s?Res\.?|S\.?\s?J\.?\s?Res\.?|H\.?\s?Res\.?|S\.?\s?Res\.?|H\.?\s?Con\.?\s?Res\.?|S\.?\s?Con\.?\s?Res\.?)\s?(\d{1,5})\b')
NAMED = {re.sub(r'[\s.]', '', m.group(1)).lower() + str(int(m.group(2))) for r in API for a in r['lobbying_activities'] for m in BRX.finditer(a.get('description') or '')}
ROLES = rd(M / 'bills/member_bill_roles.tsv')
HBR = rd(T / 'himes_bills_vs_reports.tsv')
def c_himes(arg):
    h4, hbr = arg
    hc = {r['code'] for r in ROLES if r['bioguide'] == 'H001047'}
    cc = {r['code'] for r in ROLES if r['bioguide'] == 'C001087'}
    rel = {k for r in hbr for k in r['related_bills_119'].split()}
    hit = sorted((hc | rel) & NAMED); ctrl = sorted(cc & NAMED)
    tab = [r['bill'] for r in hbr if int(r['anthropic_filings_naming_own_number']) or int(r['anthropic_filings_naming_a_related_bill']) or r['title_matched_bills_named']]
    ok = (f'neither company’s reports name any of the {len(hc)} bills Himes sponsored or cosponsored' in h4 and not hit and not tab and len(hbr) == len(hc) and len(ctrl) >= 4)
    return (ok, f'Himes bills {len(hc)} (+{len(rel)} related) vs {len(NAMED)} bills named in {len(API)} reports: hits {hit}; method control, Crawford bills found {ctrl}')
check('C41', 'card 4 headline "Himes sponsors or cosponsors no bill these reports name", recomputed (control: Crawford’s bills found; planted: v5 headline)',
      c_himes, (CT[4]['headline'], HBR), (CT5[4]['headline'], HBR))
check('C41b', 'C41 control 2: a Himes bill planted among the named fails', c_himes, (CT[4]['headline'], HBR), (CT[4]['headline'], [dict(HBR[0], anthropic_filings_naming_own_number='1')] + HBR[1:]))

# Lutnick and the three chairmen introduced at first mention, titles as the saved pages print them
PPL = rd(T / 'people_named.tsv')
def c_intro(order):
    t = ' '.join(order)
    i = t.find('Lutnick')
    lut = i >= 0 and t[max(0, i - 40):i].endswith('Commerce Secretary Howard ')
    j = t.find('three chairmen’'); k = t.find('Brian Mast (Foreign Affairs), Crawford and John Moolenaar (Select Committee on the Chinese Communist Party)')
    pages = all(r['found'] == 'yes' for r in PPL) and 'Select Committee on the Chinese Communist Party' in page_text(P / 'hfac-20261117-huang-agree.html')
    return (lut and k >= 0 and (j < 0 or k < j) and pages, f'Lutnick first at {i} introduced {lut}; chairmen named at {k}, "three chairmen" first at {j}')
check('C42', 'Commerce Secretary Howard Lutnick and the chairmen (Mast, Crawford, Moolenaar; the Select Committee on the Chinese Communist Party spelled out) introduced at first mention', c_intro,
      ORDER, [PREV6[i] for i in sorted(PREV6)])

# Crawford's own words in the card 6 headline; Himes's May 12 sentence in full
def c_words(arg):
    ct, t5 = arg
    h = ct[6]['headline']; h2 = QD['H2']['quote']; t6 = ct[6]['text']
    segs = re.findall(r'“([^”]+)”', h)
    srcs = {'H3': QD['H3']['quote'], 'C4': QD['C4']['quote']}
    each = {k: any(re.sub(r'\s*…$', '', x) in v for x in segs) for k, v in srcs.items()}
    order = t6.find(QD['H3']['quote'][:30]) < t6.find(QD['J1']['quote'][:30]) and t6.find(QD['C4']['quote'][:30]) < t6.find(QD['J1']['quote'][:30])
    ok = all(each.values()) and 'Lutnick' not in h and order and f'“{h2}”' in t5
    return (ok, f'v7: headline quotes each man on Huang/Nvidia {each}; Huang and Nvidia before Lutnick {order}; H2 whole on card 5')
CT6 = {int(r['card']): r for r in rd(HERE / 'build-v6/cards_text.tsv')}
check('C43', 'card 6 leads with each man’s own words on Huang and Nvidia (Lutnick second); card 5 quotes Himes’s whole May 12 sentence (control: the v6 build)', c_words, (CT, TEXT[5]), (CT6, PREV6[5]))

# cut quotations: Himes on CBS cut at both ends; Crawford's Dec. 19, 2025 sentence goes on after "to compete"
def c_cuts(t):
    h4 = norm(QD['H4']['quote']); src = norm(page_text(P / QD['H4']['source']))
    k = src.find(h4); before, after = src[max(0, k - 12):k], src[k + len(h4):k + len(h4) + 5]
    need_lead = not re.search(r'[.?!"] $', before); need_trail = bool(re.match(r'[,;] ', after))
    on = norm(t[6])
    lead_ok = (f'"… {h4}' in on) or not need_lead; trail_ok = (f'{h4} …"' in on) or not need_trail
    c1 = norm(QD['C1']['quote']).split(' they need')[0].replace('We must ', '')
    return (k >= 0 and lead_ok and trail_ok and f'"{c1} …"' in norm(t[5]) and c1 in norm(QD['C1']['quote']), f'H4 lead cut {need_lead}, trail cut {need_trail}; C1 cut at "the compute", ellipsis')
check('C44', 'cut quotations carry ellipses (Himes, CBS Nov. 15; Crawford, Dec. 19, 2025)', c_cuts, TEXT, {i: v.replace('the compute …', 'the compute') for i, v in TEXT.items()})

# the Nov. 18, 2026 "reported" triangle is gone; November clusters labelled with their counts
def c_tri(arg):
    mk, h5 = arg
    tri = [m for m in mk if m['what'] == 'landmark' and m['shape'] == 'tri' and m['date'] == '2026-11-18']
    want = {'ca': {QD[q]['date'] for q in ('C2', 'C3', 'C4', 'C5', 'C6', 'D3', 'D2', 'J1')}, 'ha': {QD[q]['date'] for q in ('H3', 'H4', 'H5', 'J1')}}
    got = {ln: {m['date'] for m in mk if m['what'] == 'landmark' and m['lane_or_member'] == ln and m['date'] >= '2026-11-01' and m.get('svg') == 'november'} for ln in ('ca', 'ha')}
    ok = not tri and got == want and 'November 2026, day by day' in h5
    return (ok, f'v7: November drawn day by day in its own strip; Crawford {sorted(got["ca"])}; Himes {sorted(got["ha"])}')
check('C45', 'card 5: no "reported" triangle on Nov. 18, 2026; every November act drawn in the day-by-day strip (control: the v6 build)', c_tri, (MK, HN[5]), (rd(HERE / 'build-v6/marks.tsv'), (HERE / 'build-v6/hpsci-5.html').read_text()))

# the "$60,500 shaded" label drawn after the grid, with a halo
def c_label(h):
    i = h.find(' shaded</text>'); e = h.find('</svg>'); g = [m.start() for m in re.finditer(r'<line x1="[\d.]+" y1="1[46]" x2="[\d.]+" y2="2\d\d"', h[:e])]   # v7: the vertical grid lines of the main axis
    tag = h[h.rfind('<text', 0, i):i]
    return (i > 0 and g and i > max(g) and 'paint-order="stroke"' in tag, f'label at {i}, last grid line at {max(g) if g else None}')
check('C46', 'card 5: the shaded-band label is drawn over the grid lines, with a halo', c_label, HN[5], H5[5])

# lobbyists: "shown", the two different lobbyists and why one is not shown
LB = rd(T / 'lobbyist_basis.tsv')
def c_lob(t7):   # v9: the one rule for both companies replaces the v6 "shown / not shown" rule; the named split still rests on the LD-2 lists (lobbyist_basis.tsv)
    y = [r for r in LB if r['listed'] == 'yes']; n = [r for r in LB if r['listed'] == 'no']
    lc = {r['giver'].title(): r['split'] for r in rd(T / 'lobby_confirm.tsv')}
    ok = (len(y) == 1 and len(n) == 1 and y[0]['lobbyist'] in y[0]['lobbyists_listed_on_it'] and n[0]['lobbyist'] not in n[0]['lobbyists_listed_on_it']
          and lc.get('Andy Keiser') == 'named' and lc.get('Jasmine Zaki') == 'other'
          and 'one rule for both companies: the giver is a lobbyist at a firm registered to lobby for the company on the gift’s date, or that firm’s PAC' in t7
          and 'never added to the totals' in t7 and 'is shown' not in t7 and 'does not list that lobbyist' not in t7)
    return (ok, f'named {y[0]["lobbyist"]}; not named {n[0]["lobbyist"]} (not on {n[0]["firm_anthropic_ld2_that_quarter"]}); rule on card 7')
check('C47', 'v9: card 7 states the one lobbyist rule for both companies (named split from the LD-2 lists; no "shown / not shown") (control: the v8 build)', c_lob, TEXT[7], PREV8[7])

# where members and posts come from; leadership PAC and ranking member explained at first use; "joint fundraising committee" throughout
def c_plain(order):
    t = ' '.join(order)
    i = t.find('leadership PAC'); j = t.lower().find('ranking member')
    ok = ('Members from the public congress-legislators committee file' in t and 'Members and posts from' not in t
          and 'Posts: a collection of members’ posts on X' in t and 'the project’s' not in t
          and t[i:i + 100].find('(a member’s PAC for giving to others)') > 0   # v9: shorter definition (height) and t[j:j + 40].find('(senior Democrat') > 0
          and 'joint committee' not in t)
    return (ok, f'leadership PAC first: {t[i:i + 60]!r}; ranking member first: {t[j:j + 35]!r}')
check('C48', 'members’ and posts’ sources; leadership PAC and ranking member explained at first use; no bare "joint committee"; no "the project’s" (control: the v6 build)', c_plain, ORDER, [PREV6[i] for i in sorted(PREV6)])

# no internal labels on any card
INTERNAL = re.compile(r'(?<!github\.com/kevinnbass/)huang-three-chairmen-ties|counted basis|coded stance|\.tsv\b|\.json\b|pages/|member_db|\bR\d{3}\b|audit-r2|xcheck')
def c_internal(texts):
    hits = [(i, m.group(0)) for i, t in texts.items() for m in INTERNAL.finditer(t)]
    return (not hits, f'internal labels: {hits[:4]}')
check('C49', 'no internal labels (repository, table or file names, "counted basis", "coded stance")', c_internal, TEXT, PREV5)

# the Nvidia partnership sentence says why it is there
def c_partner(t3):
    return ('Anthropic and Nvidia are partners' in t3 and 'whose chief executive gives the Dec. 1 interview' in t3, 'card 3 partnership sentence')
check('C50', 'card 3 says why the Anthropic-Nvidia partnership is there', c_partner, TEXT[3], PREV5[3])

# GAIN AI footnote readable at once; the amendment's label from Anthropic's own report; H.R. 3514 short title; Nvidia amendments stated
UNN = rd(T / 'bill_reports_no_number.tsv'); NVF = {r['bill']: r for r in rd(T / 'nvidia_filings_vs_reports.tsv')}; SUBB = rd(T / 'subject_bills.tsv')
def c_bills6(t4):
    lab = any(r['side'] == 'anthropic' and '3505' in r['passage'] and 'GAIN AI' in r['passage'] for r in UNN)
    st = next(r['short_title'] for r in SUBB if r['bill'] == 'H.R. 3514')
    stx = 'Improving Seniors’ Timely Access to Care Act of 2025' in page_text(P / 'BILLSTATUS-119hr3514.xml')
    nv = NVF['H.R. 3447']
    ok = (lab and 'Not counted:' in t4 and 'which one Anthropic report calls the GAIN AI Act' in t4 and 'which carries its text' not in t4
          and f'H.R. 3514 ({st}, ' in t4 and stx
          and f'H.R. 3447: {nv["filings_any_version"]} filings with amendments' in t4 and nv['reports_latest_version'] == nv['bills_tsv_nvidia_reports'] == '11')
    return (ok, f'SA 3505 labelled GAIN AI by Anthropic {lab}; H.R. 3514 = {st}; H.R. 3447 Nvidia {nv["filings_any_version"]} filings, {nv["reports_latest_version"]} reports')
check('C51', 'card 4: GAIN AI footnote rewritten (amendment as Anthropic labels it); H.R. 3514 short title; Nvidia 11 reports = 13 filings with amendments (control: the v6 build)', c_bills6, TEXT[4], PREV6[4])

# Himes's net-zero redesignation memo lines disclosed on the sources card
MEMO = rd(T / 'himes_memo_lines.tsv')
def c_memo(t7):
    net = sum(float(r['usd']) for r in MEMO if r['memo_flag'] == 'X')
    ok = (len([r for r in MEMO if r['memo_flag'] == 'X']) == 2 and abs(net) < 0.01 and 'two memo lines for Steven Bills' in t7 and 'net to zero' in t7
          and 'Redesignated' in (P / 'fec-1920779.fec').read_bytes().decode('latin-1'))
    return (ok, f'memo lines {[(r["usd"], r["memo_text"]) for r in MEMO if r["memo_flag"] == "X"]}; net {net}')
check('C52', 'card 7 discloses Himes for Congress’s net-zero Bills redesignation memo lines (FEC 1920779)', c_memo, TEXT[7], PREV5[7])

def c_emp(t7):
    return (f'gifts to Crawford from {EMPP}' in t7 and 'Crawford’s employees’' not in t7, 'card 7 wording of the repository comparison')
check('C54', 'card 7: "gifts to Crawford from people who list Anthropic as their employer" (control: the v6 build)', c_emp, TEXT[7], PREV6[7])

# heights unchanged rule handled by C8; footer v6 only with every audit-r2 finding dispositioned
DSP = HERE / 'audit-r2' / 'dispositions.tsv'
def finding_keys():
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r2' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    return keys
def c_disp(rows):
    keys = finding_keys()
    have = {r['finding_key'] for r in rows}
    names = {r[0] for r in RES}
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names or c.strip() in ('C36', 'C36b', 'C53') for c in r['check'].split(';'))]
    one = len(have) == len(rows)
    ok = set(keys) <= have and one and not bad and all(r['verdict'] and r['what_was_done'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; dispositioned {len(set(keys) & have)}; rows {len(rows)}; unknown checks {bad}')
DROWS = rd(DSP) if DSP.exists() else []
check('C53', 'every non-confirmed audit-r2 finding dispositioned once (control: one row removed)', c_disp, DROWS, DROWS[1:])



# ================= v7 checks (audit-r3 readers read_n and read_s; session rulings for this set). Control of each: the v6 build unless stated
H6 = {int(p.stem.split('-')[1]): p.read_text() for p in (HERE / 'build-v6').glob('hpsci-*.html')}
MK6 = rd(HERE / 'build-v6/marks.tsv')

# C55: the r3 planted faults are not in the build (47%, $14,000, the limit line on card 2); the copies themselves fail
R3P = [r for r in csv.reader(open(HERE.parent / 'audit-r3-controls' / 'r3-planted.tsv'), delimiter='\t') if r and r[0] == 'hpsci']
CPY3 = {(d, int(p.stem.split('-')[1])): vis(p.read_text()) for d in ('copy_n', 'copy_s') for p in (HERE / 'audit-r3' / d).glob('hpsci-*.html')}
def c_r3planted(texts):
    bad = []
    for _, d, pg, planted, orig in R3P:
        i = int(pg.split('-')[1].split('.')[0])
        if planted in texts[i] or orig not in texts[i]:
            bad.append((pg, planted))
    mot = [(i, m.group(0)) for i, x in texts.items() for m in MOTIVE.finditer(x)] + [(i, 'meant to buy') for i, x in texts.items() if 'meant to buy' in x]
    return (not bad and not mot and len(R3P) == 3, f'{len(R3P)} planted rows; present in build or original missing: {bad}; motive phrases {mot[:2]}')
check('C55', 'r3 planted controls (45%, $16,000, "what the money was meant to buy") absent; the true text present (control: the r3 copies)', c_r3planted, TEXT,
      {i: ' '.join(v for (d, k), v in CPY3.items() if k == i) for i in TEXT})

# C56: card 3 headline: no sequence; both urged the same bills; "since" dates recomputed from the saved API listings for both companies
def _apil(side):
    seen = {}
    for f in sorted(P.glob(f'lda-api-{side}-*.json')):
        for r in json.loads(f.read_text())['results']:
            seen[r['filing_uuid']] = r
    by = {}
    for r in sorted([r for r in seen.values() if r['dt_posted'][:10] <= '2026-10-21'], key=lambda r: r['dt_posted']):
        by[(r['registrant']['id'], r['client']['id'], r['filing_year'], r['filing_period'])] = r
    return list(by.values())
def _bpat(num, comp):
    k, n = num.split(' '); k2, n2 = comp.split(' ')
    return re.compile(r'\bH\.?\s?R\.?\s?' + n + r'\b|(?<![A-Za-z.])S\.?\s?' + n2 + r'\b')
FOURQ = [('AI OVERWATCH Act', 'H.R. 6875', 'S. 4456'), ('Chip Security Act', 'H.R. 3447', 'S. 1705'), ('MATCH Act', 'H.R. 8170', 'S. 4281'), ('Remote Access Security Act', 'H.R. 2683', 'S. 3519')]
_AT = lambda r: ' '.join((a.get('description') or '') for a in r['lobbying_activities'])
SINCE = {}
for side in ('anthropic', 'nvidia'):
    L_ = _apil(side)
    firsts = [min((r['dt_posted'][:10] for r in L_ if _bpat(n, c).search(_AT(r))), default=None) for f, n, c in FOURQ if f in QD['C2']['quote']]
    named = [x for x in firsts if x]
    SINCE[side] = (len(named), max(named))
MONF = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
mdf = lambda d: f'{MONF[int(d[5:7]) - 1]} {int(d[8:])}, {d[:4]}'
def c_card3(h):
    w = {2: 'two', 3: 'three'}
    seq = re.search(r'\bthen\b|days apart|\bafter\b|\bbefore\b|\bfollow', h, re.I)
    ok = (not seq and 'the same' not in h and f'had named those {w[SINCE["anthropic"][0]]} by {mdf(SINCE["anthropic"][1])}' in h
          and f'Nvidia’s {w[SINCE["nvidia"][0]]} of the four by {mdf(SINCE["nvidia"][1])}' in h)   # v11 wording (audit-r6 read_s-005: "by", the latest first date)
    return (ok, f'sequence words {seq.group(0) if seq else None}; recomputed Anthropic {SINCE["anthropic"]}, Nvidia {SINCE["nvidia"]}')
check('C56', 'card 3 headline: no sequence; same bills; Anthropic’s and Nvidia’s "since" dates recomputed from the saved filing lists (control: the v6 headline)', c_card3, CT[3]['headline'], CT6[3]['headline'])

# C57: card 5 headline: plain dated shares, no election or before/after framing (control: the reader's proposal, refused)
def c_card5h(h):
    bad = re.search(r'election|before|after|months|run-up|ahead of', h, re.I)
    return (not bad and '81%' in h and 'July 14–Oct. 5, 2026' in h, f'framing word {bad.group(0) if bad else None}')
check('C57', 'card 5 headline: plain dated shares, no election or before/after framing (control: the reader’s proposed headline)', c_card5h, CT[5]['headline'],
      '81% of the $74,500 came in the four months before the Nov. 3 election; the rest came in Aug.–Sept. 2025')

# C58: the "First joint letter" label sits in the November strip on Crawford's acts row, with no guide to the gift band
def c_letterlab(h):
    svgs = re.findall(r'<svg.*?</svg>', h, flags=re.S)
    main = svgs[0] if svgs else ''
    inmain = 'first joint letter' in main.lower()
    guide = bool(re.search(r'stroke-dasharray="2 2"', main))
    instrip = any('Nov. 4: first joint letter' in x for x in svgs[1:])
    return (not inmain and not guide and instrip, f'label in main axis {inmain}; dashed guide to the totals band {guide}; in strip {instrip}')
check('C58', 'card 5: the "First joint letter" label is off the gift axis and has no guide to the $35,000 step (control: the v6 card 5)', c_letterlab, HN[5], H6[5])

# C59: the Crawford row carries the Nov. 13 letter with Himes (and every Crawford act quoted), counted by script
def c_nov13(mk):
    ca = {m['date'] for m in mk if m['what'] == 'landmark' and m['lane_or_member'] == 'ca'}
    ha = {m['date'] for m in mk if m['what'] == 'landmark' and m['lane_or_member'] == 'ha'}
    want = {QD[q]['date'] for q in ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'D3', 'D2', 'J1')}
    return (QD['J1']['date'] in ca and QD['J1']['date'] in ha and want <= ca, f'Crawford acts drawn {len(ca)}; missing {sorted(want - ca)}')
check('C59', 'card 5: Crawford’s row marks the Nov. 13 letter he sent with Himes, and every Crawford act quoted (control: the v6 marks)', c_nov13, MK, MK6)

# C60: the lobbyist's gift drawn on the receiving committee's date, read here from FEC 1976862
FL = [l.split('\x1c') for l in (P / 'fec-1976862.fec').read_bytes().decode('latin-1').split('\n') if l.startswith('SA11A') and '"KEISER"' in l]
KD = f'{FL[0][19][:4]}-{FL[0][19][4:6]}-{FL[0][19][6:]}' if len(FL) == 1 else None
def c_lobdate(mk):
    d = [m['date'] for m in mk if m['what'] in ('other money', 'lobbyist gift') and m['shape'] == 'diamond' and 'KEISER' in m['source'].upper()]
    return (KD == '2026-04-14' and d == [KD], f'FEC 1976862 receipt {KD}; Keiser diamond drawn {d}')
check('C60', 'card 5: the lobbyist’s $3,500 drawn on Rural America Counts PAC’s receipt date (FEC 1976862), the set’s rule for a person’s gift (control: the v6 marks)', c_lobdate, MK, MK6)

# C61: phone width: svg text at least 9.5 px; no two drawn marks overlap; every axis year labelled; no label past the svg's right edge
def c_phone(arg):
    h, mk = arg
    sizes = [float(x) for x in re.findall(r'<svg [^>]*font-size="([\d.]+)"', h)]
    drawn = [m for m in mk if m.get('x')]
    ov = []
    for i, a in enumerate(drawn):
        for b in drawn[i + 1:]:
            if a['svg'] == b['svg'] and ((float(a['x']) - float(b['x'])) ** 2 + (float(a['y']) - float(b['y'])) ** 2) ** 0.5 < float(a['r']) + float(b['r']) - 1:
                ov.append((a['date'], a['shape'], b['date'], b['shape']))
    svgs = re.findall(r'<svg.*?</svg>', h, flags=re.S)
    years = re.findall(r'>(20\d\d|[A-Z][a-z]+ 20\d\d)</text>', svgs[0]) if svgs else []
    edge = [t for t in re.findall(r'<text x="([\d.]+)"[^>]*text-anchor="start"[^>]*>([^<]{12,})<', h) if float(t[0]) + 5.6 * len(t[1]) > 404]
    ok = sizes and min(sizes) >= 9.5 and drawn and not ov and any('2025' in y for y in years) and any('2026' in y for y in years) and not edge
    return (bool(ok), f'svg font sizes {sizes}; drawn marks {len(drawn)}; overlaps {ov[:3]}; year labels {years}; labels past edge {edge[:2]}')
check('C61', 'card 5 legible at phone width: svg text >= 9.5 px, no overlapping marks, both years labelled, no label past the edge (control: the v6 card 5)', c_phone, (HN[5], MK), (H6[5], MK6))
pl = [dict(m) for m in MK]
for m in pl:
    if m.get('x') and m['what'] == 'landmark' and m['date'] == QD['J1']['date'] and m['lane_or_member'] == 'ha':
        m['x'] = next(x['x'] for x in MK if x.get('x') and x['date'] == QD['H4']['date'] and x['lane_or_member'] == 'ha'); m['y'] = next(x['y'] for x in MK if x.get('x') and x['date'] == QD['H4']['date'] and x['lane_or_member'] == 'ha')
check('C61b', 'C61 control 2: one mark moved onto another fails', c_phone, (HN[5], MK), (HN[5], pl))

# C62: the shared phrase for givers (rule 4) on cards 1 and 5; "employees" said once, on card 7, and true of every giver as filed
EAF = rd(T / 'gifts_employer_as_filed.tsv')
def c_phrase(texts):
    allemp = all(re.sub(r'[^A-Z]', '', r['employer_as_filed'].upper()) in ('ANTHROPIC', 'ANTRHOPIC', 'ANTHROPICPBC') for r in EAF)
    occ = all(g['occupation_as_filed'].strip() for g in G)
    emp_words = [(i, m.group(0)) for i, t in texts.items() for m in re.finditer(r'Anthropic employees|[Ee]mployees’ gifts', t)]
    ok = (EMPP in CT[1]['headline'] and EMPP in texts[5] and not emp_words and allemp and occ
          and f'All {len({g["giver_as_filed"] for g in G})} givers filed as employees' in texts[7])
    return (ok, f'employer Anthropic on every counted line {allemp}; occupation on every line {occ}; "employees" phrases {emp_words[:3]}')
check('C62', 'rule 4: "people who list Anthropic as their employer" on cards 1 and 5; "filed as employees" once on card 7, true of every giver (control: the v6 build)', c_phrase, TEXT, PREV6)

# C63: "the 433 serving House members" (cards 1 and 7); never "all 433"
def c_serving(texts):
    n = len(house)
    return (f'the {n} serving House members' in texts[1] and f'the {n} serving House members' in texts[7] and not any(f'all {n}' in t for t in texts.values()), f'House members ranked {n}')
check('C63', '"the 433 serving House members" on cards 1 and 7 (control: the v6 build)', c_serving, TEXT, PREV6)

# C64: lobbying filings "on file through" the last posted date of the saved filing lists (Oct. 21, 2026), on cards 3, 4 and 7
APIALL = {}
for f in sorted(P.glob('lda-api-anthropic-*.json')):
    for r in json.loads(f.read_text())['results']:
        APIALL[r['filing_uuid']] = r
LASTD = max(r['dt_posted'] for r in APIALL.values())[:10]
def c_onfile(texts):
    ok = LASTD == '2026-10-21' and all(f'on file through {mdf(LASTD)}' in texts[i] for i in (3, 4, 7)) and not any('through Oct. 20, 2026' in t for t in texts.values())
    return (ok, f'last filing posted {LASTD} (Navigators Global Q3 2026, 7b077098 in the listing: {any(u.startswith("7b077098") for u in APIALL)})')
check('C64', 'lobbying filings on file through Oct. 21, 2026 (the last posted filing), on cards 3, 4 and 7 (control: the v6 build)', c_onfile, TEXT, PREV6)

# C65: one term for Anthropic's filing count on cards 3 and 4: "the 69 lobbying reports filed for Anthropic"; "filings" counts only on card 7
def c_term(texts):
    n2 = sum(1 for r in cen if r['form'] == 'LD-2')
    bad = [(i, m.group(0)) for i in (3, 4) for m in re.finditer(r'\b\d+ (saved )?filings for Anthropic\b|\b\d+ reports filed for Anthropic', texts[i])]
    # v11: card 4 no longer prints the count (height); card 3 keeps the one term
    return (not bad and f'the {n2} lobbying reports filed for Anthropic' in texts[3] and not re.search(r'\b\d+ lobbying reports filed for Anthropic', texts[4].replace(f'the {n2} lobbying reports filed for Anthropic', '')), f'other terms on cards 3-4: {bad}')
check('C65', 'cards 3 and 4 use one term for the count: "the 69 lobbying reports filed for Anthropic" (control: the v6 build)', c_term, TEXT, PREV6)

# C66: card 7 names the published report (title from its README, saved with sha256) and its address
RD = (P / 'chairmen-repo-README.md').read_text()
def c_report(t7):
    title = 'The three chairmen who summoned Huang'
    return (f'# {title}:' in RD and f'“{title}” (github.com/kevinnbass/huang-three-chairmen-ties' in t7 and 'A published report on the three chairmen' not in t7, 'card 7 names the report')
check('C66', 'card 7 names the published report it cites (title from its saved README) (control: the v6 build)', c_report, TEXT[7], PREV6[7])

# C67: card 3's bills paragraph folded into card 4: no role-and-date list on card 3; Remote Access Security Act stated for both companies
def c_fold(texts):
    t3 = texts[3]
    roles = re.search(r'original cosponsor (May|Dec\.) \d+, 20\d\d', t3, re.I)
    return (not roles and 'Remote Access Security Act' in t3 and 'Card 4 counts the reports' in t3 and 'Original cosponsor Dec. 18, 2025' in texts[4], f'role list on card 3: {roles.group(0) if roles else None}')
check('C67', 'card 3’s bills paragraph folded into card 4 (control: the v6 build)', c_fold, TEXT, PREV6)

# C68: Nvidia's side in card 4's headline: Nvidia's reports name three of Crawford's four; neither company's names a Himes bill (Nvidia search with a control)
HBN = rd(T / 'himes_bills_vs_nvidia.tsv')
def c_nv4(h):
    L_ = _apil('nvidia')
    n3 = sum(1 for b in cb if any(_bpat(b['bill'], b['companion']).search(_AT(r)) for r in L_))
    hz = sum(int(r['nvidia_filings_naming_it_or_a_related_bill']) for r in HBN if not r['bill'].startswith('CONTROL'))
    ctl = int(HBN[-1]['nvidia_filings_naming_it_or_a_related_bill'])
    return (f'Nvidia’s name {"three" if n3 == 3 else n3};' in h and 'neither company’s reports name any of the 196 bills Himes sponsored or cosponsored' in h and hz == 0 and ctl > 0, f'Nvidia names {n3} of 4; Himes bills in Nvidia filings {hz}; control {ctl}')
check('C68', 'card 4 headline states Nvidia’s side (three of Crawford’s four; none of Himes’s), recomputed, with a control (control: the v6 headline)', c_nv4, CT[4]['headline'], CT6[4]['headline'])

# C69: plain words: no unexplained abbreviations or form numbers; NDAA and Megaspeed defined at first use; terms from saved pages
TRM = rd(T / 'terms.tsv')
def c_plain7(texts):
    order = ' '.join(texts[i] for i in sorted(texts))
    bad = [(i, m.group(0)) for i, t in texts.items() for m in re.finditer(r'\bCCP\b|LD-?203|\bLD-?2\b|\bLD-1\b|in-house|by firms|\bQ[1-4]\b|convention to the|outside this set|the project’s', t)]
    nd = order.find('NDAA'); md_ = order.find('Megaspeed')
    ok = (not bad and 'The NDAA is the National Defense Authorization Act' in order[nd:nd + 400] and 'Megaspeed executive (a Singapore company, per The Hill)' in order[md_:md_ + 120]
          and all(t['found'] == 'yes' for t in TRM))
    return (ok, f'jargon {bad[:4]}; NDAA defined near first use; Megaspeed first use: {order[md_:md_ + 60]!r}')
check('C69', 'rule 6 plain words: no CCP, form numbers, in-house/by firms, quarters, "convention", internal scope; NDAA and Megaspeed explained at first use (control: the v6 build)', c_plain7, TEXT, PREV6)

# C70 (v8): rule 2 and the same-day counts, recomputed here from AnthroPAC's own reports (pages/anthropac-*.fec, Schedule B), each recipient mapped to a
# serving member by candidate id (roster) or leadership-PAC sponsor (FEC committee record); the v7 count came from research/hard_money.csv, which holds 80 rows for July 7's 8 gifts
def _fec(p):
    return [l.split('\x1c') for l in (P / p).read_text(encoding='latin-1').split('\n') if l.strip()]
_ros = {}
with open(P / 'roster-serving.csv', newline='') as f:
    next(f)
    for r in csv.DictReader(f):
        for c in re.split(r'[;,\s]+', r['fec_candidate_ids']):
            if c:
                _ros[c] = r['member_bioguide']
_sp = {}
for fj in P.glob('fec-api-committee-*.json'):
    d = json.loads(fj.read_text())['results'][0]
    _sp[d['committee_id']] = (d.get('sponsor_candidate_ids') or [''])[0]
def pac_day(fn, day):
    out = []
    for x in _fec(fn):
        if x[0].startswith('SB') and day in x:
            mid = x[26] if x[5] == 'CCM' else _sp.get(x[24], '')
            out.append(_ros.get(mid, ''))
    return out
PACD = {'2026-07-07': pac_day('anthropac-2007147.fec', '20260707'), '2026-09-25': pac_day('anthropac-2031402.fec', '20260925')}
APS8 = {r['pac_date']: r for r in rd(T / 'anthropac_days_summary.tsv')}
def c_pac(t5):
    miss = []
    for o in OTH:
        if o['channel'].startswith('AnthroPAC'):
            ls = PACD[o['date']]; mem = {b for b in ls if b}; oth_ = sum(1 for b in ls if not b); twice = sum(1 for b in ls if b) - len(mem)
            who = 'Crawford' if o['member'] == 'crawford' else 'Himes'
            assert int(APS8[o['date']]['members_that_day']) == len(mem) and int(APS8[o['date']]['gifts_that_day']) == len(ls)
            d0, r0_ = mdf(o['date']).rsplit(',', 1)[0], mdf(o['recipient_date']).rsplit(',', 1)[0]
            tw = ' (one twice)' if twice == 1 else f' ({twice} twice)' if twice else ''
            nme = sum(1 for b in ls if b == ('C001087' if who == 'Crawford' else 'H001047'))
            s_ = (f'on {d0}, all to members: {who} (received {r0_}) and {len(mem) - 1} others{tw}' if oth_ == 0
                  else f'on {d0}: {"one" if nme == 1 else nme} to {who} (received {r0_}), the rest to {len(mem) - 1} other members{tw} and {oth_} other committees')   # v12 (audit-r7 r7s-010)
            if f'{len(ls)} gifts {s_}' not in t5 and f'; and {len(ls)} gifts {s_}' not in t5:
                miss.append(f'{len(ls)} {s_}')
    return (not miss, f'recomputed from the PAC’s reports: July 7 {len(PACD["2026-07-07"])} gifts, Sept. 25 {len(PACD["2026-09-25"])} gifts; missing: {miss}')
check('C70', 'rule 2 (v8): card 5 gives each PAC day’s gifts, members (one counted once though given twice) and other committees, recomputed from AnthroPAC’s own reports (control: the v7 build)', c_pac, TEXT[5], PREV7[5])

# C71: every non-confirmed audit-r3 finding has exactly one disposition row naming checks that exist
DSP3 = HERE / 'audit-r3' / 'dispositions.tsv'
def keys3():
    out = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r3' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                out.append(f'{rdr}-{k:03d}')
    return out
def c_disp3(rows):
    keys = keys3(); have = [r['finding_key'] for r in rows]
    names = {r[0] for r in RES} | {'C71'}
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names for c in r['check'].split(';'))]
    ok = set(keys) <= set(have) and len(have) == len(set(have)) and not bad and all(r['verdict'] and r['what_was_done'] and r['record'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; rows {len(rows)}; unknown checks {bad}')
D3R = rd(DSP3) if DSP3.exists() else []
check('C71', 'every non-confirmed audit-r3 finding dispositioned once, with its record and check (control: one row removed)', c_disp3, D3R, D3R[1:])

# ================= v8 checks (Nvidia's side; one per statement added or corrected), each with a control
NVB = {r['member']: r for r in rd(P / 'nvidia-side-by_member.tsv')}
NVS = {r['member']: r for r in rd(T / 'nvidia_side.tsv')}
NVP = rd(T / 'nvpac.tsv')[0]
SRC = {r['file']: r for r in rd(P / 'SOURCES.tsv')}
import hashlib
def _nvzero():
    # zero from the measurement's table, from its line table, and from this round's own read of the filings (with the Anthropic control seen)
    lines = [g for g in rd(P / 'nvidia-side-gifts_nvidia.tsv') if g['member'] in ('crawford', 'himes') and g['kind'].startswith('counted')]
    conf = rd(T / 'nvidia_confirm.tsv')
    return (all(float(NVB[k]['nvidia_counted_usd']) == 0 for k in ('crawford', 'himes')) and not lines
            and sum(int(c['nvidia_lines']) for c in conf) == 0 and sum(int(c['anthropic_lines']) for c in conf if c['member'] != 'CONDUIT') > 0
            and int(next(c for c in conf if c['member'] == 'CONDUIT')['anthropic_lines']) > 0)
def _pac():
    f1 = [l.split('\x1c') for l in (P / 'nvpac-2009877.fec').read_text(encoding='latin-1').split('\n') if l.startswith('F1')][0]
    sb = [l.split('\x1c')[0] for l in (P / 'nvpac-2022059.fec').read_text(encoding='latin-1').split('\n') if l.startswith('SB')]
    return f1[14] == '20260827' and f1[40] == 'NVIDIA Corporation' and sb and not [x for x in sb if x[:4] in ('SB22', 'SB23', 'SB24')]
def c_nv1(t1):
    i = t1.find('Nvidia, counted the same way:')
    seg = t1[i:i + 600] if i >= 0 else ''
    ok = (_nvzero() and _pac() and 'no gift from people who list Nvidia as their employer in either member’s reports or in the gifts passed on through ActBlue and WinRed' in seg
          and 'through Oct. 14, 2026' in seg and 'its PAC, registered Aug. 27, 2026, reported none through Sept. 30' in seg   # v9: shorter wording (height)
          and i > t1.find('$74,500') and i < t1.find('Dec. 1.'))
    return (ok, f'card 1 Nvidia sentence at {i}; zero on the filings {_nvzero()}; PAC Form 1 Aug. 27, 2026 and no gift lines {_pac()}')
check('C72', 'v8: card 1 states Nvidia’s side where the $74,500 is met: no gift from people who list Nvidia as their employer (reports and conduits through Oct. 14, 2026), its PAC (registered Aug. 27, 2026) none through Sept. 30; recomputed from the filings (control: the v7 build)', c_nv1, TEXT[1], PREV7[1])
def c_nv7(t7):
    n = sum(int(c['filings_read_this_round'] or 0) for c in rd(T / 'nvidia_side.tsv') if c['member'] in ('crawford', 'himes'))
    n2 = sum(1 for c in rd(T / 'nvidia_confirm.tsv') if c['member'] in ('crawford', 'himes'))
    ok = (n == n2 and _nvzero() and _pac() and f'in the five committees’ {n} filings (48-hour notices included)' in t7 and 'the same search finds the Anthropic gifts' in t7
          and 'NVIDIA Corporation Employees Federal PAC), registered Aug. 27, 2026, lists no gift to anyone in its one report (through Sept. 30)' in t7)
    return (ok, f'{n} filings read (table {n2}); Nvidia method on card 7')
check('C73', 'v8: card 7 states how Nvidia’s side was counted (filings read, conduits, control) and Nvidia’s PAC’s one report (control: the v7 build)', c_nv7, TEXT[7], PREV7[7])
def c_lim(texts):
    t1, t7 = texts
    i = t1.find('Nvidia, counted the same way:')
    return (SMALL9 in t1[i:i + 700] and i >= 0 and SMALL9 in t7, 'limit beside the Nvidia sentence (card 1) and in Limits (card 7); v9: the common sentence (C89)')
check('C74', 'v8: the unitemized-gift limit stands beside the Nvidia figure (card 1) and in the limits (card 7) (control: the v7 build)', c_lim, (TEXT[1], TEXT[7]), (PREV7[1], PREV7[7]))
NOPAC = re.compile(r'Nvidia[^.]{0,80}\b(has no|had no|without a|no)\b[^.]{0,40}\b(PAC|political action committee|connected committee|committee named for)|no committee named for or connected to Nvidia', re.I)
def c_nopac(texts):
    bad = [(i, m.group(0)) for i, t in texts.items() for m in NOPAC.finditer(t)]
    return (not bad and _pac(), f'claims that Nvidia has no PAC or connected committee: {bad[:3]}')
check('C75', 'v8: no card claims Nvidia has no PAC or connected committee (NVPAC registered Aug. 27, 2026) (control: a planted sentence of the stale kind)', c_nopac, TEXT,
      dict(TEXT, x='Nvidia: no committee named for or connected to Nvidia is in the FEC’s committee lists for 2020-2026.'))
def c_nv2(texts):
    t1, t2 = texts   # v12 (r7 height rule): the card 2 line moved to card 1, which states it in full beside the $74,500
    return (_nvzero() and 'no gift from people who list Nvidia as their employer in either member’s reports' in t1 and 'lists Nvidia as their employer is on file' not in t2, 'Nvidia line on card 1 (moved from card 2)')
check('C76', 'v8/v12: the statement that no giver who lists Nvidia is on file stands on card 1 (moved from card 2 for height) (control: the v11 build)', c_nv2, (TEXT[1], TEXT[2]), (PREV11[1], PREV11[2]))
def c_nv5(t5):
    return (_pac() and 'Nvidia’s PAC: none through Sept. 30.' in t5, 'card 5 Nvidia PAC clause beside Anthropic’s PAC days')
check('C77', 'v8: card 5 states Nvidia’s PAC beside Anthropic’s PAC days (control: the v7 build)', c_nv5, TEXT[5], PREV7[5])
def c_copy(arg):
    nvs, srcs = arg
    rows_ok = all(nvs[k]['nvidia_usd'] == NVB[k]['nvidia_counted_usd'] and nvs[k]['nvidia_people'] == NVB[k]['nvidia_people'] and nvs[k]['anthropic_usd_measurement'] == NVB[k]['anthropic_counted_usd']
                  and nvs[k]['anthropic_usd_measurement'] == nvs[k]['anthropic_usd_this_set'] for k in ('crawford', 'himes'))
    v8f = [f for f in srcs if f.startswith(('nvidia-side-', 'nvpac-', 'anthropac-20', 'fec-api-committee-', 'roster-serving', 'fec-1883402', 'fec-2049605', 'fec-1880275'))]
    sha_ok = all(hashlib.sha256((P / f).read_bytes()).hexdigest() == srcs[f]['sha256'] for f in v8f)
    return (rows_ok and sha_ok and len(v8f) == 20, f'rows copied as the measurement has them {rows_ok}; {len(v8f)} v8 sources with matching sha256 {sha_ok}')
check('C78', 'v8: the Nvidia rows equal the measurement’s (and its Anthropic control equals this set), every v8 source file in SOURCES.tsv with its sha256 (control: a copied row altered)', c_copy,
      (NVS, SRC), (dict(NVS, himes=dict(NVS['himes'], nvidia_usd='1.00')), SRC))
DSP8 = HERE / 'audit-nvside' / 'dispositions.tsv'
STMT8 = ['N1-card1-nvidia', 'N2-card1-limit', 'N3-card2-nvidia', 'N4-card5-pacdays', 'N5-card5-nvpac', 'N6-card7-method', 'N7-card7-limit', 'N8-no-nopac-claim', 'N9-sources']
def c_disp8(rows):
    names = {r[0] for r in RES} | {'C79'}
    have = [r['statement'] for r in rows]
    bad = [r['statement'] for r in rows if not all(c.strip() in names for c in r['check'].split(';'))]
    return (set(STMT8) <= set(have) and len(have) == len(set(have)) and not bad and all(r['what'] and r['record'] for r in rows), f'{len(rows)} rows; unknown checks {bad}')
D8R = rd(DSP8) if DSP8.exists() else []
check('C79', 'v8: one disposition row per statement added or corrected, with its record and check (control: one row removed)', c_disp8, D8R, D8R[1:])

# ================= v9 checks (audit-r4 fixes; both companies' lobbyists; the common small-gift sentence; stale fields), each with a control
H8 = {int(p.stem.split('-')[1]): p.read_text() for p in (HERE / 'build-v8').glob('hpsci-*.html')}
MK8 = rd(HERE / 'build-v8/marks.tsv')
J1 = QD['J1']['quote']
def c_nov13row(t5):
    i = t5.find('Nov. 2026 Crawford:'); seg = t5[i:i + 260]
    ok = ('letter to Secretary Lutnick' in J1 and 'letters to Huang; 13 letter to Commerce Secretary Howard Lutnick with Himes;' in seg
          and not re.search(r'letters to Huang; 13 with Himes', t5))
    return (ok, f'Nov. row: {seg[:120]!r}')
check('C80', 'v9 (audit-r4 read_n-002/read_s-003, blocking): card 5’s Nov. row says the Nov. 13 letter went to Lutnick, as the post says (control: the v8 build)', c_nov13row, TEXT[5], PREV8[5])
FB = rd(T / 'chairmen_four_both_sides.tsv')
def c_fours(h4):
    chm = {r['family'] for r in FB if r['in_chairmen_nov12'] == 'yes'}; mine = {b['family'] for b in cbn}
    om, oc = sorted(mine - chm), sorted(chm - mine)
    # v10 (audit-r5 read_s-007): the difference moved from the headline to the table label: "the three Heck named, and the GAIN AI Act"
    ok = len(om) == 1 and len(oc) == 1 and f'Crawford’s chip-export bills: the three Heck named, the {om[0]}, and one no report names' in TEXT[4] and '(with the' not in h4 and 'three of the four' in CT[3]['headline']
    return (ok, f'his four minus the chairmen’s: {om}; the chairmen’s minus his: {oc}')
check('C81', 'v9/v10: card 4 names how Crawford’s four bills differ from card 3’s four, in the table label (v10, audit-r5 read_s-007), recomputed (control: the v9 headline, which carried it in a parenthesis)', c_fours, CT[4]['headline'],
      rd(HERE / 'build-v9/cards_text.tsv')[3]['headline'])
NPR = norm(page_text(P / 'npr-kunc-20261110-himes.html'))
def c_h3(h6):
    m = re.search(r'Himes said Huang “([^”]+)”', h6)
    q = m.group(1) if m else ''
    return (bool(q) and '…' not in q and norm(q) in NPR and 'his right to do so, possibly against the interests of the United States' in q and 'advocated for it' not in h6,
            f'quoted in the headline: {q!r}; on the saved NPR page {norm(q) in NPR}')
check('C82', 'v9 (audit-r4 read_s-005): card 6’s headline quotes Himes’s words whole, as the saved NPR transcript has them (control: the v8 headline)', c_h3, CT[6]['headline'],
      rd(HERE / 'build-v8/cards_text.tsv')[5]['headline'])
def c_leader(h):
    svgs = re.findall(r'<svg.*?</svg>', h, flags=re.S)
    st = svgs[1] if len(svgs) > 1 else ''
    m = re.search(r'<text x="([\d.]+)"[^>]*data-mark-x="([\d.]+)">Nov\. 4: first joint letter</text>', st)
    ld = re.search(r'<line x1="([\d.]+)" y1="[\d.]+" x2="([\d.]+)" y2="[\d.]+"[^>]*data-leader="nov4"', st)
    mk = [x for x in MK if x['what'] == 'landmark' and x['date'] == '2026-11-04' and x['svg'] == 'november']
    ok = bool(m and ld and mk) and abs(float(m.group(1)) - float(mk[0]['x'])) <= 4 and abs(float(ld.group(1)) - float(mk[0]['x'])) < 0.2
    return (ok, f'label x {m.group(1) if m else None}, leader x {ld.group(1) if ld else None}, Nov. 4 mark x {mk[0]["x"] if mk else None}')
check('C83', 'v9 (audit-r4 read_s-006): the Nov. 4 label starts at its own mark, date first, with a leader line to the cross (control: the v8 card 5)', c_leader, HN[5], H8[5])
def c_sub(h):
    return ('<div class="mini">On Commerce Secretary Howard Lutnick</div>' in h and 'Then, on' not in h, 'card 6 sub-head')
check('C84', 'v9 (audit-r4 read_s-007): card 6 sub-head without "Then," (the Nov. 13 item precedes Nov. 15-16 quotations) (control: the v8 card 6)', c_sub, HN[6], H8[6])
LBM9 = {r['member']: r for r in rd(P / 'lobbyists-both-by_member.tsv')}
LBT9 = {(r['member'], r['side']): r for r in rd(T / 'lobbyists_both.tsv')}
LCF9 = rd(T / 'lobby_confirm.tsv')
def c_lobboth(texts):
    t1, t2, h2 = texts
    ok = all(c['fec_line_confirmed'] in ('yes', 'n/a') and c['ld203_item_confirmed'] == 'yes' for c in LCF9) and len(LCF9) == 7
    ok &= all(abs(float(LBT9[(k, s_)]['usd']) - float(LBM9[k][f'{s_}_total_usd'])) < 0.005 and abs(float(LBT9[(k, s_)]['named_usd']) - float(LBM9[k][f'{s_}_named_usd'])) < 0.005
              for k in ('crawford', 'himes') for s_ in ('anthropic', 'nvidia'))
    v = {ks: f"${round(float(LBT9[ks]['usd'])):,}" for ks in LBT9}
    s1 = (f"Lobbyists at firms registered for Anthropic gave Crawford {v[('crawford', 'anthropic')]}, Himes {v[('himes', 'anthropic')]}; "
          f"lobbyists at firms registered for Nvidia and one firm’s PAC, Crawford {v[('crawford', 'nvidia')]}, Himes {v[('himes', 'nvidia')]} (card 2)")   # v11 wording
    tab = re.search(r'<table class="lb">.*?</table>', h2, flags=re.S)
    cells = re.findall(r'<td><b>(\$[\d,]+)</b>', tab.group(0)) if tab else []
    ok &= s1 in t1 and cells == [v[('crawford', 'anthropic')], v[('crawford', 'nvidia')], v[('himes', 'anthropic')], v[('himes', 'nvidia')]]
    ok &= 'Andy Keiser (named)' in t2 and '$1,000 since 2024' in t2
    return (ok, f'card 1 sentence {s1 in t1}; card 2 cells {cells}; 7 lines confirmed on FEC and LD-203')
check('C85', 'v9: both companies’ lobbyists stated together (card 1 line, card 2 table) from the measurement’s rows, every line confirmed on the filings (control: the v8 build)', c_lobboth,
      (TEXT[1], TEXT[2], HN[2]), (PREV8[1], PREV8[2], H8[2]))
def c_loblim(t2):
    n = len({c['giver'] for c in LCF9 if c['split'] != 'firm PAC'}); nn = len({c['giver'] for c in LCF9 if c['split'] == 'named'})
    w = {1: 'one', 5: 'five', 6: 'six'}
    ok = (n == 6 and nn == 1 and 'A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.' in t2
          and f'{w[n - nn]} of the {w[n]} lobbyists were not, and firms lobby for many clients' in t2
          and 'Lobbyists’ reports Jan. 2023–June 2026 (July–Dec. 2026 not due until Jan. 30, 2027); committees’ reports and 48-hour notices through' in t2 and 'Not in the totals' in t2)   # v10: coverage by C101
    return (ok, f'{n} lobbyists, {nn} named; limits and dates on card 2')
check('C86', 'v9: the lobbyist limits beside the figures: own money, not named (counted), many clients, dates and what is not yet due (control: the v8 build)', c_loblim, TEXT[2], PREV8[2])
def c_bothsides(texts):
    one = []
    for i, t in texts.items():
        a = bool(re.search(r'firms? registered for Anthropic|Anthropic’s firms?|lobbyist for Anthropic', t)); n = bool(re.search(r'firms? registered for Nvidia|Nvidia’s firms?', t))
        if a != n:
            one.append(i)
    ns = [i for i, t in texts.items() if re.search(r'not searched', t)]
    return (not one and not ns, f'cards with one side only: {one}; "not searched": {ns}')
check('C87', 'v9: every card that mentions lobbyists’ gifts for one company states the other’s; no "not searched" left (control: the v8 build)', c_bothsides, TEXT, PREV8)
def c_lobmarks(arg):
    mk, h = arg
    d0, d1 = '2025-05-01', '2026-11-01'
    want = sorted((c['member'], c['gift_date'], 'diamond' if c['side'] == 'anthropic' else 'hex') for c in LCF9 if d0 <= c['gift_date'] <= d1)   # v10: the gift's date by the rule
    got = sorted((m['lane_or_member'], m['date'], m['shape']) for m in mk if m['what'] == 'lobbyist gift')
    lg = 'lobbyist, Anthropic’s firm' in vis(h) and 'lobbyist or firm PAC, Nvidia’s firm' in vis(h)
    return (want == got and lg and len(want) == 6, f'drawn {len(got)} of {len(want)} in the axis range (one 2023 gift is before it); legend {lg}')
check('C88', 'v9: card 5 draws every counted lobbyist or firm-PAC gift in its range, diamond for Anthropic’s firms, hexagon for Nvidia’s, both in the legend (control: the v8 marks)', c_lobmarks,
      (MK, HN[5]), (MK8, H8[5]))
SGR = rd(T / 'small_gift_rule.tsv')
def c_small(texts):
    var = [i for i, t in texts.items() if re.search(r'\$200 or less|Gifts not listed by name', t)]
    ok = all(r['found'] == 'yes' for r in SGR) and len(SGR) == 6 and SMALL9 in texts[1] and SMALL9 in texts[7] and not var
    ok &= all(hashlib.sha256((P / r['page']).read_bytes()).hexdigest() == SRC[r['page']]['sha256'] for r in SGR)
    return (ok, f'FEC page parts found {sum(r["found"] == "yes" for r in SGR)}/6; old variants on cards {var}')
check('C89', 'v9 (brief C): the one small-gift sentence on cards 1 and 7, every part found on the saved FEC pages, no other variant (control: the v8 build)', c_small, TEXT, PREV8)
def c_pair(ps):
    ok = True
    for r in ps:
        k = r['key']
        ok &= (r.get('lobbyists_anthropic_firms_usd') == LBT9[(k, 'anthropic')]['usd'] and r.get('lobbyists_nvidia_firms_usd') == LBT9[(k, 'nvidia')]['usd']
               and r.get('lobbyists_nvidia_firms_usd_from_2024') == LBT9[(k, 'nvidia')]['usd_from_2024'] and r.get('nvidia_employees_usd') == NVS[k]['nvidia_usd']
               and r.get('lobbyist_usd') == LBT9[(k, 'anthropic')]['usd'])
    return (ok and len(ps) == 2, 'pair_summary lobbyist and Nvidia columns equal the tables')
check('C90', 'v9 (brief D): tables/pair_summary.tsv carries both companies’ lobbyist figures and the like-for-like Nvidia figure (control: the v8 pair_summary)', c_pair,
      rd(T / 'pair_summary.tsv'), rd(HERE / 'tables-v8/pair_summary.tsv'))
V9F = ['lobbyists-both-by_member.tsv', 'lobbyists-both-gifts.tsv', 'lobbyists-both-roster.tsv', 'lobbyists-both-READ_SUMMARY.txt', 'fec-1995534.fec', 'fec-2037456.fec', 'fec-1965764.fec',
       'fec-2014801.fec', 'ld203-reg85071-2026-p001.json', 'ld203-reg401104288-2026-p001.json', 'ld203-reg20744-2026-p001.json', 'ld203-reg20744-2023-p001.json', 'ld203-reg7257-2026-p003.json',
       'ld203-reg7257-2026-p004.json', 'ld203-reg400534596-2026-p002.json', 'fec-help-cand-individual-contributions.html', 'fec-help-recording-receipts.html', 'fec-help-pac-earmarked-v2.html']
def c_src9(srcs):
    bad = [f for f in V9F if f not in srcs or hashlib.sha256((P / f).read_bytes()).hexdigest() != srcs[f]['sha256']]
    return (not bad, f'{len(V9F)} v9 sources; missing or sha256 differs: {bad}')
check('C91', 'v9: every source of this round in pages/SOURCES.tsv with its sha256 (control: one sha256 altered)', c_src9, SRC,
      dict(SRC, **{'fec-1995534.fec': dict(SRC.get('fec-1995534.fec', {}), sha256='0' * 64)}))
def c_tiber(arg):
    t2, t7 = arg
    t = LBT9[('crawford', 'nvidia')]
    r = next(x for x in RCN if 'TIBER' in x['lines'])
    ok = (f"${round(float(t['usd'])):,}" in t2 and f"${round(float(t['usd']) - float(t['usd_from_2024'])):,} in 2023, ${round(float(t['usd_from_2024'])):,} since 2024" in t2 and abs(float(r['repository_usd']) - float(t['usd_from_2024'])) < 0.005
          and f"it counts from 2024, so Tiber Creek Group’s are ${round(float(r['repository_usd'])):,}" in t7)
    return (ok, f'Tiber Creek: {t["usd"]} from 2023, {t["usd_from_2024"]} from 2024 (repository {r["repository_usd"]})')
check('C93', 'v9: the Tiber Creek basis printed (from 2023 on card 2, from 2024 as the repository counts, card 7), recomputed (control: the v8 build)', c_tiber, (TEXT[2], TEXT[7]), (PREV8[2], PREV8[7]))
DSP4 = HERE / 'audit-r4' / 'dispositions.tsv'
PL4 = [r for r in rd(HERE.parent / 'audit-r4-controls' / 'r4-planted.tsv') if r['set'] == 'hpsci']
def c_disp4(rows):
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r4' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    names = {r[0] for r in RES} | {'C92'}
    have = [r['finding_key'] for r in rows]
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names for c in r['check'].split(';'))]
    def cardt(pg):
        return TEXT[int(pg.split('-')[1].split('.')[0])].replace('huang-hearings-eight-leaders', '')   # the repository name in the footer is not the word planted
    planted_ok = all(p['original'] in cardt(p['page']) and p['planted'] not in cardt(p['page']) for p in PL4) and len(PL4) == 4
    ok = set(keys) <= set(have) and len(have) == len(set(have)) and not bad and planted_ok and all(r['class'] and r['what_was_done'] and r['record'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; rows {len(rows)}; unknown checks {bad}; planted texts absent from the build {planted_ok}')
D4R = rd(DSP4) if DSP4.exists() else []
check('C92', 'v9: every non-confirmed audit-r4 finding dispositioned once (planted controls confirmed absent from the build), with record and check (control: one row removed)', c_disp4, D4R, D4R[1:])

# ================= v10 checks (audit-r5 fixes; the corrected lobbyist measurement v2; employer source rule), each with a control
PREV9 = {int(r['card']): r['text'] for r in rd(HERE / 'build-v9/cards_text.tsv')}
CT9 = {int(r['card']): r for r in rd(HERE / 'build-v9/cards_text.tsv')}
H9 = {int(p.stem.split('-')[1]): p.read_text() for p in (HERE / 'build-v9').glob('hpsci-*.html')}
MK9 = rd(HERE / 'build-v9/marks.tsv')
FB10 = rd(T / 'chairmen_four_both_sides.tsv')
W10 = {2: 'two', 3: 'three', 4: 'four'}
def c_h3v10(h):
    ch = [r for r in FB10 if r['in_chairmen_nov12'] == 'yes']; hk = [r for r in ch if r['in_heck_nov22'] == 'yes']
    qq = {q['qid']: q['quote'] for q in Q}
    on_pages = all(r['family'] in qq['C2'] for r in ch) and all(r['family'] in qq['A1'] for r in hk)
    rel = norm(page_text(P / 'hfac-20261112-release.html')); emb = (P / 'heck-20261122-embed.json').read_text()
    pages_ok = all(norm(r['family']) in rel for r in ch) and 'November 22, 2026' in emb and 'Sarah' in emb
    dq = {q['qid']: q['date'] for q in Q}
    ok = (on_pages and pages_ok and f'Crawford and two other chairmen urged passage of {W10[len(ch)]} chip-export bills on {mdf(dq["C2"])[:-6]}' in h
          and f'Anthropic’s Sarah Heck urged {W10[len(hk)]} of them on {mdf(dq["A1"])[:-6]}' in h and 'with two other chairmen, and' not in h and 'the same' not in h)
    return (ok, f'chairmen {len(ch)} (release Nov. 12), Heck {len(hk)} (post Nov. 22); subjects apart {"with two other chairmen, and" not in h}')
check('C94', 'v10 (audit-r5 read_s-008): card 3 headline gives each subject its own date (chairmen four, Nov. 12; Heck three, Nov. 22), no joint-action reading, no "the same"; checked on the saved release and post (control: the v9 headline)', c_h3v10, CT[3]['headline'], CT9[3]['headline'])
def c_h4v10(arg):
    h, t = arg
    mine = {b['family'] for b in cbn}; hk = {r['family'] for r in FB10 if r['in_heck_nov22'] == 'yes'}
    (extra,) = sorted(mine - hk)
    ok = ('(' not in h and h.startswith('Anthropic’s lobbying reports name four of the five chip-export bills Crawford cosponsors; ') and 'Nvidia’s name three;' in h
          and f'Crawford’s chip-export bills: the {W10[len(hk & mine)]} Heck named, the {extra}, and one no report names' in t)   # v11 wording
    return (ok, f'Crawford’s four = Heck’s {len(hk & mine)} + {extra}; parenthesis in headline {"(" in h}')
check('C95', 'v10 (audit-r5 read_s-007): card 4 headline without the parenthesis; "which four" in the table label, recomputed (control: the v9 card 4)', c_h4v10, (CT[4]['headline'], TEXT[4]), (CT9[4]['headline'], PREV9[4]))
def c_lob1(t1):
    lob = {sd: {c['giver'] for c in LCF9 if c['side'] == sd and c['split'] != 'firm PAC'} for sd in ('anthropic', 'nvidia')}
    nam = {sd: {c['giver'] for c in LCF9 if c['side'] == sd and c['split'] == 'named'} for sd in lob}
    most = all(2 * len(nam[sd]) < len(lob[sd]) for sd in lob)
    ok = most and '(card 2). A lobbyist’s gift is the lobbyist’s own money; most were not named for the company; firms lobby for many clients.' in t1 and 'Crawford $1,500, Himes $2,000' in t1   # v11 wording
    return (ok, f'named / lobbyists: Anthropic {len(nam["anthropic"])}/{len(lob["anthropic"])}, Nvidia {len(nam["nvidia"])}/{len(lob["nvidia"])}; limits on card 1')
check('C96', 'v10 (audit-r5 read_s-006): card 1’s lobbyist line names each member on both sides and carries its limits; "most not named" true for each company (control: the v9 card 1)', c_lob1, TEXT[1], PREV9[1])
def c_earm(texts):
    bad = [i for i, t in texts.items() if re.search(r'earmark', t, re.I)]
    ok = not bad and all('the gifts passed on through ActBlue and WinRed' in texts[i] for i in (1, 7))
    return (ok, f'"earmark" on cards {bad}')
check('C97', 'v10 (audit-r5 read_s-009): no "earmarks" on any card; cards 1 and 7 say "the gifts passed on through ActBlue and WinRed" (control: the v9 build)', c_earm, TEXT, PREV9)
LANE10 = {}
def c_marks10(arg):
    mk, h = arg
    lg = [m for m in mk if m['what'] == 'lobbyist gift']
    gd = {(c['member'], c['giver'].title()[:8]): c for c in LCF9}
    pac = [c for c in LCF9 if c['split'] == 'firm PAC']
    pac_ok = all(c['pac_report_confirmed'] == 'yes' and c['gift_date'] == c['pac_report_date'] for c in pac) and any(m['date'] == c['pac_report_date'] and m['lane_or_member'] == c['member'] for c in pac for m in lg)
    # every lobbyist mark sits on its gift row or ABOVE it (y not larger than the row's base y: the lowest mark of that member's lobbyist marks at the same row)
    rows = {}
    for m in mk:
        if m['what'] == 'gift' and m['shape'] in ('circle', 'bull') and m.get('y'):
            pass
    base = {k: max(float(m['y']) for m in lg if m['lane_or_member'] == k) for k in {m['lane_or_member'] for m in lg}}
    acts_top = min(float(m['y']) for m in mk if m['what'] == 'landmark' and m['lane_or_member'] == 'ca' and m['svg'] == 'main')
    up = all(float(m['y']) <= base[m['lane_or_member']] + 0.01 for m in lg) and all(float(m['y']) + 6 < acts_top - 20 for m in lg)
    big = all(float(m['r']) >= 4.5 for m in lg) and all(float(m['r']) >= 4.2 for m in mk if m['what'] == 'other money')
    leg = 'Anthropic report naming Crawford’s bills' in vis(h) and 'naming his bills' not in vis(h)
    return (pac_ok and up and big and leg, f'firm PAC drawn at its own report date {pac_ok}; stacked upward / clear of acts {up}; mark sizes {big}; legend {leg}')
check('C98', 'v10 (audit-r5 read_s-003/-004/-010; brief): card 5 lobbyist marks at the gift’s date by the rule (firm PAC by its own report, confirmed on it), stacked upward away from the acts rows, enlarged; legend names Crawford (control: the v9 card 5)', c_marks10, (MK, HN[5]), (MK9, H9[5]))
def c_offax(t5):
    off = [c for c in LCF9 if c['gift_date'] < '2025-05-01']
    want = '; '.join(f"{c['member'].title()}: ${round(float(c['usd'])):,} in {c['gift_date'][:4]} from a lobbyist at Nvidia’s firm Tiber Creek Group" for c in off if c['firm'] == 'TIBER CREEK GROUP')
    ok = len(off) == 1 and f'Lobbyists’ gifts before the axis are not drawn ({want}).' in t5
    return (ok, f'{len(off)} counted lobbyist gift before the axis: {want}')
check('C99', 'v10 (audit-r5 read_s-005): card 5 says which counted lobbyist gift falls before its axis, from the rows (control: the v9 card 5)', c_offax, TEXT[5], PREV9[5])
BM10 = {r['member']: r for r in rd(P / 'lobbyists-both-by_member.tsv')}
def c_bases(bm):
    # HEADLINE RULE: a headline with a lobbyist figure must hold on every basis; here no headline carries one, and every printed figure equals every basis it is printed for
    heads = [CT[i]['headline'] for i in CT]
    lob_in_head = [h for h in heads if re.search(r'lobbyist', h, re.I)]
    ok = not lob_in_head
    for k in ('crawford', 'himes'):
        for sd in ('anthropic', 'nvidia'):
            b = bm[k]
            tot, own, wc = float(b[f'{sd}_total_usd']), float(b[f'{sd}_lobbyist_reports_basis_usd']), float(b[f'{sd}_with_committee_reports_usd'])
            f24, o24 = float(b[f'{sd}_from2024_total_usd']), float(b[f'{sd}_from2024_lobbyist_reports_basis_usd'])
            v = f'${round(tot):,}'
            ok &= tot == own == wc and f24 == o24 and float(LBT9[(k, sd)]['usd']) == tot
            ok &= (f'{k.title()} {v}' in TEXT[1]) and v in TEXT[2]
            if f24 != tot:
                ok &= f'${round(f24):,} since 2024' in TEXT[2]   # v11 wording
    return (ok, f'lobbyist figures in headlines: {len(lob_in_head)}; printed figures equal the totals, the lobbyists’ own reports and with the committees’ reports; from-2024 printed where it differs')
pl10 = {k: dict(v) for k, v in BM10.items()}; pl10['crawford']['nvidia_lobbyist_reports_basis_usd'] = '1000.00'
check('C100', 'v10 (brief B, headline rule): every lobbyist figure printed holds on every basis of by_member.tsv (own reports alone, with the committees’ reports; from 2023 / 2024 where printed); no headline carries one (control: one basis altered)', c_bases, BM10, pl10)
COV10 = [r for r in rd(P / 'lobbyists-both-coverage.tsv') if r['member'] in ('crawford', 'himes')]
def c_cov(texts):
    a, b = min(r['coverage_end'] for r in COV10), max(r['coverage_end'] for r in COV10)
    want = f'committees’ reports and 48-hour notices through {mdf(a)[:-6]}–{int(b[8:])}, {b[:4]}'
    old = [i for i, t in texts.items() if re.search(r'committees’ to Oct\. 14|committee’s FEC report \(to Oct\. 14', t)]
    nil = [i for i, t in texts.items() for m in re.finditer(r'[^.;]*lobbyist[^.;]*', t, re.I) if re.search(r'\b(none|nothing|\$0)\b', m.group(0))]
    ok = want in texts[2] and want.replace('committees’', 'committees’ own') in texts[7] and not old and not nil and len(COV10) == 5
    return (ok, f'coverage by committee {a}..{b} ({len(COV10)} committees); old wording on {old}; lobbyist "none/$0" statements {nil}')
check('C101', 'v10 (brief B, coverage rule): the committees’ side of the lobbyist count stated as coverage.tsv gives it (every report and notice, through Oct. 14–30, 2026), no "none/$0" lobbyist statement on another period (control: the v9 build)', c_cov, TEXT, PREV9)
LV2 = M / 'special/huang-hearings/lobbyists-both-20261130'
V10F = {'lobbyists-both-by_member.tsv': LV2 / 'tables/by_member.tsv', 'lobbyists-both-gifts.tsv': LV2 / 'tables/gifts.tsv', 'lobbyists-both-READ_SUMMARY.txt': LV2 / 'READ_SUMMARY.txt',
        'lobbyists-both-CHANGES_v2.tsv': LV2 / 'CHANGES_v2.tsv', 'lobbyists-both-coverage.tsv': LV2 / 'tables/coverage.tsv', 'lobbyists-both-checks2.py': LV2 / 'tools/checks2.py',
        'fec-1947386.fec': LV2 / 'fec/files/C00390583/1947386.fec'}
def c_src10(srcs):
    bad = [f for f, o in V10F.items() if f not in srcs or srcs[f]['sha256'] != hashlib.sha256(o.read_bytes()).hexdigest() or hashlib.sha256((P / f).read_bytes()).hexdigest() != srcs[f]['sha256']]
    v2 = 'v2' in (P / 'lobbyists-both-READ_SUMMARY.txt').read_text()[:200]
    return (not bad and v2, f'{len(V10F)} v2 sources; stale or missing: {bad}; summary is v2 {v2}')
check('C102', 'v10: the corrected measurement’s files cited with their current sha256 (the v1 summary no longer cited) and the firm PAC’s report (control: the v9 SOURCES.tsv)', c_src10, SRC,
      {r['file']: r for r in rd(P / 'SOURCES_v9.tsv.txt')})
ES = rd(T / 'employer_sources_summary.tsv')
def c_emp(es):
    run = subprocess.run(['python3', '-I', str(HERE / 'tools/employer_sources.py'), '--plant'], capture_output=True, text=True).stdout.split('\n')
    plant_diff = int(run[0].split('\t')[3]) if run and run[0].startswith('anthropic') else -1
    a = next(r for r in es if r['company'] == 'anthropic'); n = next(r for r in es if r['company'] == 'nvidia')
    ok = (a['counted_gift_lines'] == str(len(G)) and int(a['with_a_conduit_line']) > 0 and a['sources_differ'] == '0' and n['counted_gift_lines'] == '0' and n['sources_differ'] == '0'
          and n['other_lines_naming_company'] == '0' and plant_diff == 1)
    return (ok, f'Anthropic: {a["counted_gift_lines"]} counted lines, {a["with_a_conduit_line"]} with a conduit line, differ {a["sources_differ"]}; Nvidia: lines {n["counted_gift_lines"]}, other {n["other_lines_naming_company"]}; planted conduit employer found {plant_diff}')
check('C103', 'v10 (brief C): employer source rule, both companies: every counted gift with a conduit line compared with the committee’s line; differ 0 for Anthropic, no Nvidia line on either source; a planted conduit employer is found (control: a summary claiming no conduit match)', c_emp, ES,
      [dict(r, with_a_conduit_line='0') if r['company'] == 'anthropic' else r for r in ES])
def c_pacl(texts):
    ok = 'Lobbyists and firm PACs, one rule for both companies' in texts[2] and 'Gifts from lobbyists and firm PACs (card 2)' in texts[7] and 'lobbyists at firms registered for Nvidia and one firm’s PAC' in texts[1]   # v11 wording
    return (ok, 'labels include firm PACs where a sum does')
check('C104', 'v10 (brief B6): "lobbyists and firm PACs" wherever a sum includes a firm PAC (cards 1, 2, 7) (control: the v9 build)', c_pacl, TEXT, PREV9)
def c_pair10(ps):
    ok = len(ps) == 2
    for r in ps:
        k = r['key']
        for sd in ('anthropic', 'nvidia'):
            t = LBT9[(k, sd)]
            ok &= (r.get(f'lobbyists_{sd}_firms_usd_lobbyist_reports_only') == t['usd_lobbyist_reports_only'] and r.get(f'lobbyists_{sd}_firms_usd_from_2024_lobbyist_reports_only') == t['usd_from_2024_lobbyist_reports_only']
                   and r.get(f'lobbyists_{sd}_firm_pac_usd') == t['firm_pac_usd'] and r.get(f'lobbyists_{sd}_firms_usd') == t['usd'])
        ok &= 'by committee' in r.get('lobbyists_window', '') and 'v2' in r.get('lobbyists_measurement', '')
    return (ok, 'pair_summary carries the v2 bases (own reports only, from 2024, firm PAC) and the coverage window')
check('C105', 'v10 (brief D): tables/pair_summary.tsv carries the v2 lobbyist fields incl. the lobbyists’-own-reports figures (control: the v9 pair_summary)', c_pair10, rd(T / 'pair_summary.tsv'), rd(HERE / 'tables-v9/pair_summary.tsv'))
DSP5 = HERE / 'audit-r5' / 'dispositions.tsv'
PL5 = [r for r in rd(HERE.parent / 'audit-r5-controls' / 'r5-planted.tsv') if r['set'] == 'hpsci']
def c_disp5(rows):
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r5' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    names = {r[0] for r in RES} | {'C106'}
    have = [r['finding_key'] for r in rows]
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names for c in r['check'].split(';'))]
    def cardt(pg):
        return TEXT[int(pg.split('-')[1].split('.')[0])].replace('huang-hearings-eight-leaders', '')
    planted_ok = all(p['original'] in cardt(p['page']) and p['planted'] not in cardt(p['page']) for p in PL5) and len(PL5) == 4
    npl = sum(1 for r in rows if r['class'].startswith('planted control, caught'))
    ok = set(keys) <= set(have) and len(have) == len(set(have)) and not bad and planted_ok and npl == len(PL5) and all(r['class'] and r['what_was_done'] and r['record'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; rows {len(rows)}; planted dispositioned {npl}/{len(PL5)}; unknown checks {bad}; planted texts absent from the build {planted_ok}')
D5R = rd(DSP5) if DSP5.exists() else []
check('C106', 'v10: every non-confirmed audit-r5 finding dispositioned once (the four planted controls confirmed absent from the build), with record and check (control: one row removed)', c_disp5, D5R, D5R[1:])


# ================= v11 checks (audit-r6 fixes; brief B1-B3, C), each with a control (the v10 build or a planted row)
CT10 = {int(r['card']): r for r in rd(HERE / 'build-v10/cards_text.tsv')}
PREV10 = {i: r['text'] for i, r in CT10.items()}
MK10 = rd(HERE / 'build-v10/marks.tsv')
CGL = rd(P / 'chipgap-leaders.tsv')
def c_chip5(arg):
    h, t, bl = arg
    lc = sorted(r['bill'] for r in CGL if r['leader'] == 'crawford'); lh = [r for r in CGL if r['leader'] == 'himes']
    mine = sorted(b['bill'] for b in bl if b['member'] == 'crawford')
    named = [b for b in bl if b['member'] == 'crawford' and int(b['anthropic_reports_either']) > 0]
    nvn = [b for b in bl if b['member'] == 'crawford' and int(b['nvidia_reports_either']) > 0]
    # every report filed for either company, searched for H.R. 6322, its Senate companion S. 1473 and its title; control: the same search finds H.R. 6875
    hit = {sd: sum(1 for r in _apil(sd) if _bpat('H.R. 6322', 'S. 1473').search(_AT(r)) or 'stop stealing' in _AT(r).lower()) for sd in ('anthropic', 'nvidia')}
    ctl = sum(1 for r in _apil('anthropic') if _bpat('H.R. 6875', 'S. 4456').search(_AT(r)))
    st = (P / 'BILLSTATUS-119hr6322.xml').read_text()
    role = re.search(r'<bioguideId>C001087</bioguideId>.*?<sponsorshipDate>([\d-]+)</sponsorshipDate>', st, re.S)
    rows = all(f'{b} ' in t for b in lc) and '0 0 Reports naming any' in t
    ok = (mine == lc and not lh and hit == {'anthropic': 0, 'nvidia': 0} and ctl > 0 and role and role.group(1) == '2026-04-21'
          and f'name {W11[len(named)]} of the {W11[len(lc)]} chip-export bills Crawford cosponsors' in h and f'Nvidia’s name {W11[len(nvn)]};' in h
          and 'the GAIN AI Act, and one no report names' in t and 'none names all five' in t and rows)
    return (ok, f'leaders.tsv Crawford {lc}, Himes {len(lh)}; table {mine}; reports naming H.R. 6322 {hit} (control H.R. 6875: {ctl}); role {role.group(1) if role else None}')
check('C107', 'v11 (audit-r6 read_n-048/-052; brief B1): card 4 counts Crawford’s five chip-export bills from the measurement (H.R. 6322 a table row; no report of either company names it, searched with a control); headline "four of the five" (control: the v10 card 4 and table)',
      c_chip5, (CT[4]['headline'], TEXT[4], BL), (CT10[4]['headline'], PREV10[4], rd(HERE / 'tables-v10/bills.tsv')))
def c_by3(arg):
    h, h10 = arg
    return ('since' not in h and ' by July 20, 2026' in h and ' by April 20, 2026' in h and len(h) < len(h10) - 15, f'{len(h)} characters (v10 {len(h10)})')
check('C108', 'v11 (audit-r6 read_s-005): card 3 headline says "by", not "since", and is shorter than v10 (control: the v10 headline)', c_by3, (CT[3]['headline'], CT10[3]['headline']), (CT10[3]['headline'], CT10[3]['headline']))
def c_own(t1):
    own = [m.start() for m in re.finditer(r'own money', t1)]
    ctx = [t1[max(0, i - 40):i] for i in own]
    ok = ('their own money' not in t1 and all('lobbyist’s own money' in t1[i - 20:i + 10] or 'person’s own money' in t1[i - 20:i + 10] for i in own)
          and 'none of it passed on through Oct. 14, 2026' in t1 and 'passed on to Oct.' not in t1 and 'firm PAC at' not in t1)
    return (ok, f'"own money" contexts: {ctx}')
check('C109', 'v11 (audit-r6 read_s-003/-004): card 1 says "own money" of lobbyists and people only, never of a list with a firm PAC; "through Oct. 14" (control: the v10 card 1)', c_own, TEXT[1], PREV10[1])
def c_tib11(t2):
    ls = [r for r in LCF9 if r['member'] == 'crawford' and r['side'] == 'nvidia']
    a = sum(float(r['usd']) for r in ls if r['gift_date'] < '2024-01-01'); b = sum(float(r['usd']) for r in ls if r['gift_date'] >= '2024-01-01')
    want = f'Tiber Creek Group: {len({r["giver"] for r in ls})} lobbyists; ${round(a):,} in 2023, ${round(b):,} since 2024'
    return (want in t2 and '2023–2026' not in t2, want)
check('C110', 'v11 (audit-r6 read_s-006): card 2’s Tiber Creek cell gives both parts in dollars, from the gift rows (control: the v10 card 2)', c_tib11, TEXT[2], PREV10[2])
def c_nov17(arg):
    t5, mk, bl = arg
    apr = sorted(b['bill'] for b in bl if b['member'] == 'crawford' and b['role_date'] == '2026-04-21')
    drawn = sorted(m['source'].split('bills.tsv ')[1] for m in mk if m['what'] == 'landmark' and m['date'] == '2026-04-21' and m['source'].startswith('bills.tsv'))
    ys = [float(m['y']) for m in mk if m['what'] == 'landmark' and m['date'] == '2026-04-21' and m['source'].startswith('bills.tsv')]
    ok = ('17 release that Huang will appear' in t5 and 'Huang agrees' not in t5 and 'Crawford: chip-export bill cosponsored; H.R. 9624 introduced' in t5
          and apr == drawn and len(set(ys)) == len(ys))
    return (ok, f'April 21 bills {apr}; drawn {drawn} at y {ys}')
check('C111', 'v11 (audit-r6 read_s-007; launch point 5): Nov. 17 is the release that Huang will appear; every chip-export cosponsorship of April 21 drawn apart, legend says what the triangles are (control: the v10 card 5 and marks)', c_nov17,
      (TEXT[5], rd(B / 'marks.tsv'), BL), (PREV10[5], MK10, rd(HERE / 'tables-v10/bills.tsv')))
def c_rep7(t7):
    return ('published report' not in t7 and 'The report “' in t7 and 'draft of Nov. 30, 2026' in t7 and '(through Sept. 30)' in t7, 'card 7 report wording')
check('C112', 'v11 (audit-r6 read_s-008): card 7 does not call a draft "published"; "through Sept. 30" (control: the v10 card 7)', c_rep7, TEXT[7], PREV10[7])
MONR = r'(Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.)'
def c_rulec(texts):
    bad = []
    for i, t in texts.items():
        h = CT[i]['headline'] if texts is TEXT else CT10[i]['headline']
        bad += [(i, m.group(0)) for m in re.finditer(r'\b(?:gifts?|money|gave) for (?:Anthropic|Nvidia)\b', t)]
        bad += [(i, 'just') for _ in re.finditer(r'\bjust\b', h, re.I)]
        bad += [(i, m.group(0)) for m in re.finditer(r'was billed to|billed to', t)]
        bad += [(i, m.group(0)) for m in re.finditer(r'(?<![–\d]) to ' + MONR + r' \d', t)]
        bad += [(i, m.group(0)) for m in re.finditer(r'\btheir own money\b', t)]
        bad += [(i, m.group(0)) for m in re.finditer(r'\$(?:20|40) million', t) if 'announced' not in t[max(0, m.start() - 80):m.end() + 40]]
    return (not bad, f'rule-C wording hits: {bad[:6]}')
check('C113', 'v11 (brief C, set-wide by search): no "gifts for <company>", no "just" in a headline, no "billed to", "through <date>" not "to <date>", "their own money" nowhere, "$40 million" only as announced (control: the v10 build)', c_rulec, TEXT, PREV10)
SP2 = {r['member']: r for r in rd(P / 'nvspell2-by_member_v2.tsv')} if (P / 'nvspell2-by_member_v2.tsv').exists() else {}
def c_b23(conf):
    hp = [r for r in rd(P / 'nvspell2-cards_affected.tsv') if r['set'] == 'hpsci']
    sp_ok = bool(hp) and all(r['new'] == 'unchanged' for r in hp)
    sp_zero = all(float(v) == 0 for k in ('crawford', 'himes') for c, v in SP2[k].items() if c != 'member' and re.fullmatch(r'-?\d+(\.\d+)?', v or 'x') and c not in list(SP2[k])[-1:])
    mine = [r for r in conf if r['member_key'] in ('crawford', 'himes')]
    ctl = sum(1 for r in conf if r['member_key'] == 'meeks')
    pr = [r for r in rd(P / 'emprev-pairs.tsv') if r['member_key'] in ('crawford', 'himes')]
    diff = [r for r in pr if r['klass'] not in ('same', 'not through a conduit')]
    ok = sp_ok and sp_zero and not mine and ctl > 0 and len(pr) == len(G) and not diff
    return (ok, f'spelling v2 hpsci rows unchanged {sp_ok}, zeros {sp_zero}; conflicts for the pair {len(mine)} (Meeks control {ctl}); pairs {len(pr)} of {len(G)} counted lines, differing {len(diff)}')
CONF = rd(P / 'emprev-conflicts.tsv')
check('C114', 'v11 (brief B2/B3): Nvidia spelling v2 leaves both members at $0 in both periods; no committee-vs-conduit employer conflict among the 11 counted lines (rule R201), with Meeks as the control (control: a planted Crawford conflict row)', c_b23, CONF,
      CONF + [dict(CONF[0], member_key='crawford')])
DSP6 = HERE / 'audit-r6' / 'dispositions.tsv'
PL6 = [r for r in rd(HERE.parent / 'audit-r6-controls' / 'r6-planted.tsv') if r['set'] == 'hpsci']
def c_disp6(rows):
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r6' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    names = {r[0] for r in RES} | {'C115', 'C116', 'C117'}
    have = [r['finding_key'] for r in rows]
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names for c in r['check'].split(';'))]
    def cardt(pg):   # v12: judged on the build the round-6 readers read (v11); a later change of the same words is the next round's
        return PREV11[int(pg.split('-')[1].split('.')[0])].replace('huang-hearings-eight-leaders', '')
    planted_ok = all(p['original'] in cardt(p['page']) and p['planted'] not in cardt(p['page']) for p in PL6) and len(PL6) == 4
    npl = sum(1 for r in rows if r['class'].startswith('planted control, caught'))
    ok = set(keys) == set(have) and len(have) == len(set(have)) and not bad and planted_ok and npl == len(PL6) and all(r['class'] and r['what_was_done'] and r['record'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; rows {len(rows)}; planted dispositioned {npl}/{len(PL6)}; unknown checks {bad}; planted texts absent from the build {planted_ok}')
D6R = rd(DSP6) if DSP6.exists() else []
check('C115', 'v11: every non-confirmed audit-r6 finding dispositioned once (the four planted controls confirmed absent from the build), with record and check (control: one row removed)', c_disp6, D6R, D6R[1:])
def c_pair11(ps):
    ok = len(ps) == 2
    for r in ps:
        lc = [x['bill'] for x in CGL if x['leader'] == r['key']]
        ok &= r.get('chip_export_bills_n') == str(len(lc)) and sorted((r.get('chip_export_bills_list') or '').split('; ') if r.get('chip_export_bills_list') else []) == sorted(lc)
        ok &= r.get('bills_named_cosponsored') == str(sum(1 for b in BL if b['member'] == r['key'] and int(b['anthropic_reports_either']) > 0))
    return (ok, 'pair_summary carries the chip-export bills (named or not) beside the bills named in reports')
check('C116', 'v11 (brief B1, tables other sets read): pair_summary.tsv carries every chip-export bill from the measurement and keeps "bills named" to bills a report names (control: the v10 pair_summary)', c_pair11, rd(T / 'pair_summary.tsv'), rd(HERE / 'tables-v10/pair_summary.tsv'))
V11F = ['chipgap-READ_SUMMARY.txt', 'chipgap-leaders.tsv', 'chipgap-contradictions.tsv', 'chipgap-bills.tsv', 'BILLSTATUS-119hr6322.xml', 'nvspell2-READ_SUMMARY.txt', 'nvspell2-by_member_v2.tsv',
        'nvspell2-cards_affected.tsv', 'nvspell2-refunds.tsv', 'nvspell2-first_filed.tsv', 'nvspell2-new_lines.tsv', 'emprev-READ_SUMMARY.txt', 'emprev-conflicts.tsv', 'emprev-card_sentences.tsv', 'emprev-pairs.tsv']
def c_src11(srcs):
    bad = [f for f in V11F if f not in srcs or hashlib.sha256((P / f).read_bytes()).hexdigest() != srcs[f]['sha256'] or
           ('measurement' in srcs[f]['url'] and hashlib.sha256(Path(srcs[f]['origin']).read_bytes()).hexdigest() != srcs[f]['sha256'])]
    return (not bad, f'{len(V11F)} v11 sources; missing or sha256 differs (copy or origin): {bad}')
check('C117', 'v11: the three measurements’ files and H.R. 6322’s status file in pages/SOURCES.tsv with sha256 equal to copy and origin (control: one sha256 altered)', c_src11, SRC,
      dict(SRC, **{'chipgap-leaders.tsv': dict(SRC['chipgap-leaders.tsv'], sha256='0' * 64)}))


# ================= v12 checks (audit-r7 fixes; brief B1-B2 and the height rule), each with a control (the v11 build or a planted row)
CT11 = {int(r['card']): r for r in rd(HERE / 'build-v11/cards_text.tsv')}
H11 = {int(p_.stem.split('-')[1]): p_.read_text() for p_ in (HERE / 'build-v11').glob('hpsci-*.html')}
MK11 = rd(HERE / 'build-v11/marks.tsv')
def c_nvtot(arg):
    h4html, nra = arg
    # recomputed from the saved listings by the card's rule: a report naming any of Crawford's chip-export bills or its Senate companion by number, latest version, once
    L_ = _apil('nvidia')
    hit = {r['filing_uuid'] for r in L_ for b in cb if _bpat(b['bill'], (b['companion'] or 'S. 0').split(';')[0].strip()).search(_AT(r))}
    tot = re.search(r'<tr class="tot">.*?</tr>', h4html, re.S)
    cells_ = re.findall(r'<td class="(a|nv)">(\d*)</td>', tot.group(0)) if tot else []
    ok = len(hit) == len(nra) == 12 and cells_ == [('a', str(len(uu))), ('nv', str(len(hit)))] and {r['uuid'] for r in nra} == hit
    return (ok, f'Nvidia reports naming any of the five, recomputed {len(hit)}, table {len(nra)}; total row cells {cells_}')
NRA = rd(T / 'nvidia_reports_any.tsv')
check('C118', 'v12 (audit-r7 r7s-006): card 4’s total row gives both companies’ totals by the same rule (Anthropic 10, Nvidia 12), Nvidia’s recomputed from the saved listings (control: the v11 card 4, Nvidia cell empty)',
      c_nvtot, (HN[4], NRA), (H11[4], NRA))
LB3 = {r['member']: r for r in rd(P / 'lobbyists-both-by_member.tsv')}
IND = rd(P / 'lobbyists-both-v3-in_doubt.tsv')
def c_lob3(arg):
    bm, ind = arg
    ok = True
    for k in ('crawford', 'himes'):
        for sd in ('anthropic', 'nvidia'):
            ok &= abs(float(bm[k][f'{sd}_total_usd']) - float(LBT9[(k, sd)]['usd'])) < 0.005
    mine = [r for r in ind if r['member'] in ('crawford', 'himes')]
    ctl = sum(1 for r in ind if r['member'] == 'mast')
    ok &= not mine and ctl > 0 and 'v3' in (P / 'lobbyists-both-READ_SUMMARY.txt').read_text()[:200]
    ok &= not re.search(r'in doubt', ' '.join(TEXT.values()))
    return (ok, f'v3 totals equal the set’s for both members and both companies; in-doubt lines for the pair {len(mine)} (Mast control {ctl})')
check('C119', 'v12 (brief B1): lobbyists v3 leave Crawford’s and Himes’s figures unchanged on both sides; neither has an in-doubt line, so no in-doubt sentence (control: a planted Crawford in-doubt row)', c_lob3,
      (LB3, IND), (LB3, IND + [dict(IND[0], member='crawford')]))
def c_band(arg):
    h5, mk = arg
    band = re.search(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)"[^>]*data-band', h5)
    if not band:
        return (False, 'no band')
    x0_, x1_ = float(band.group(1)), float(band.group(1)) + float(band.group(2))
    gm = [m for m in mk if m['what'] == 'gift']
    inside = [m for m in gm if '2026-07-01' <= m['date'] <= '2026-10-31']
    held = all(x0_ <= float(m['x']) <= x1_ for m in inside)   # v13: every window gift's centre (its date) inside the band
    others = [m for m in gm if m not in inside and x0_ <= float(m['x']) <= x1_]
    oct5 = [m for m in gm if m['date'] == '2026-10-05']
    stacked = len(oct5) == 2 and oct5[0]['x'] == oct5[1]['x'] and abs(float(oct5[0]['y']) - float(oct5[1]['y'])) >= float(oct5[0]['r']) + float(oct5[1]['r'])
    tot = sum(float(m['usd']) for m in inside)
    ok = held and not others and stacked and abs(tot - 60500) < 0.005 and '$60,500 shaded' in vis(h5)
    return (ok, f'band {x0_:.1f}-{x1_:.1f}; window gifts inside {held}; other gifts inside {len(others)}; Oct. 5 rings stacked at one x {stacked}; shaded sum {tot:.0f}')
check('C120', 'v12/v13: the shaded band holds every window gift’s date and no other gift; the two Oct. 5 rings stacked at Oct. 5’s x; "$60,500 shaded" recomputed (control: the v12 card 5, rings 14 days apart)', c_band,
      ((B / 'hpsci-5.html').read_text(), rd(B / 'marks.tsv')), ((HERE / 'build-v12/hpsci-5.html').read_text(), rd(HERE / 'build-v12/marks.tsv')))
def c_c5(t5):
    ok = ('asks about Huang’s “interactions' in t5 and 'asks about his “' not in t5 and 'not why anyone gave' not in t5
          and 'and 46 gifts on Sept. 25: one to Himes (received Sept. 30), the rest to 42 other members and 3 other committees' in t5)
    return (ok, 'card 5 letter names Huang; May 12 tag dropped; Sept. 25 sentence')
check('C121', 'v12 (audit-r7 r7s-003/-009/-010): card 5 names Huang in the letter sentence, drops the May 12 tag, parses the Sept. 25 count (control: the v11 card 5)', c_c5, TEXT[5], PREV11[5])
MET = norm(page_text(P / 'metr-about.html'))
def c_metr(t2):
    ok = ('employer filed as “METR”, a separate AI-evaluation nonprofit.' in t2 and 'is a nonprofit that studies the most advanced AI agents' in MET and 'Model Evaluation and Threat Research' in MET
          and 'not Anthropic' not in t2 and 'metr-about.html' in SRC)
    return (ok, 'card 2 METR words rest on METR’s saved about page')
check('C122', 'v12 (audit-r7 r7s-008): card 2 says what METR is, as its own saved page says (a nonprofit; Model Evaluation and Threat Research), and no more (control: the v11 card 2)', c_metr, TEXT[2], PREV11[2])
def c_h4v12(h):
    return ('reports in all' not in h and 'neither company’s reports name any of the 196 bills Himes sponsored or cosponsored' in h and 'Nvidia’s name three;' in h, 'card 4 headline: both totals or neither (neither); Himes clause')
check('C123', 'v12 (audit-r7 r7s-005/-006): card 4 headline gives both companies’ report totals or neither (neither; both in the total row) and says what makes the 196 bills Himes’s (control: the v11 headline)', c_h4v12, CT[4]['headline'], CT11[4]['headline'])
CV3 = rd(P / 'nvcomm3-by_member_v3.tsv')
def c_b2(rows):
    pr = [r for r in rows if r['member'] in ('crawford', 'himes')]
    zero = bool(pr) and all(float(r[c] or 0) == 0 for r in pr if r['company'].startswith('nvid') for c in ('p2526_with_added', 'p2020_24_with_added'))
    an = [r for r in pr if r['company'].startswith('anth')]
    anz = all(float(r['p2020_24_with_added'] or 0) == 0 for r in an)
    ctl = any(r['member'] == 'warren' and r['company'].startswith('nvid') and float(r['p2020_24_with_added']) > 0 for r in rows)
    hp = [r for r in rd(P / 'nvcomm3-cards_affected.tsv') if r['set'] == 'hpsci']
    return (zero and anz and ctl and not hp, f'Nvidia both periods $0 for the pair {zero}; Anthropic 2020-24 $0 {anz}; Warren control {ctl}; hpsci rows in cards_affected {len(hp)}')
check('C124', 'v12 (brief B2): every committee, both periods: people who list Nvidia gave Crawford and Himes $0, people who list Anthropic $0 in the 2020-24 cycles; no hpsci wording changes (control: a planted Crawford line)', c_b2, CV3,
      CV3 + [dict(next(r for r in CV3 if r['member'] == 'crawford' and r['company'].startswith('nvid')), p2020_24_with_added='250.00')])
V12F = ['metr-about.html', 'lobbyists-both-v3-CHANGES_v3.tsv', 'lobbyists-both-v3-in_doubt.tsv', 'lobbyists-both-v3-cards_affected.tsv', 'lobbyists-both-by_member.tsv', 'lobbyists-both-gifts.tsv',
        'lobbyists-both-READ_SUMMARY.txt', 'nvcomm3-READ_SUMMARY.txt', 'nvcomm3-by_member_v3.tsv', 'nvcomm3-committees.tsv', 'nvcomm3-cards_affected.tsv', 'nvcomm3-shared_context.tsv']
def c_src12(srcs):
    bad = [f for f in V12F if f not in srcs or hashlib.sha256((P / f).read_bytes()).hexdigest() != srcs[f]['sha256'] or hashlib.sha256(Path(srcs[f]['origin']).read_bytes()).hexdigest() != srcs[f]['sha256']]
    return (not bad, f'{len(V12F)} v12 sources; missing or sha256 differs (copy or origin): {bad}')
check('C125', 'v12: the re-measurements’ files and METR’s page in pages/SOURCES.tsv with sha256 equal to copy and origin (control: one sha256 altered)', c_src12, SRC,
      dict(SRC, **{'metr-about.html': dict(SRC['metr-about.html'], sha256='0' * 64)}))
DSP7 = HERE / 'audit-r7' / 'dispositions.tsv'
PL7 = [r for r in rd(HERE.parent / 'audit-r7-controls' / 'r7-planted.tsv') if r['set'] == 'hpsci']
def c_disp7(rows):
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r7' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    names = {r[0] for r in RES} | {'C126'}
    have = [r['finding_key'] for r in rows]
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names for c in r['check'].split(';'))]
    def cardt(pg):
        return TEXT[int(pg.split('-')[1].split('.')[0])].replace('huang-hearings-eight-leaders', '')
    planted_ok = all(p['original'] in cardt(p['page']) and p['planted'] not in cardt(p['page']) for p in PL7) and len(PL7) == 4
    npl = sum(1 for r in rows if r['class'].startswith('planted control, caught'))
    ok = set(keys) == set(have) and len(have) == len(set(have)) and not bad and planted_ok and npl == len(PL7) and all(r['class'] and r['what_was_done'] and r['record'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; rows {len(rows)}; planted dispositioned {npl}/{len(PL7)}; unknown checks {bad}; planted texts absent from the build {planted_ok}')
D7R = rd(DSP7) if DSP7.exists() else []
check('C126', 'v12: every non-confirmed audit-r7 finding dispositioned once (the four planted controls confirmed absent from the build), with record and check (control: one row removed)', c_disp7, D7R, D7R[1:])


# ================= v13 checks (audit-r8: the v12 rings; card 1's "none of it"), each with a control (the v12 build)
MK12 = rd(HERE / 'build-v12/marks.tsv')
def c_samex(mk):
    grp = {}
    for m in mk:
        if m['what'] == 'gift' and m['svg'] == 'main':
            grp.setdefault((m['lane_or_member'], m['date']), []).append(m)
    multi = {k: v for k, v in grp.items() if len(v) > 1}
    bad = [k for k, v in multi.items() if len({x['x'] for x in v}) != 1]
    return (bool(multi) and not bad, f'same-day groups {len(multi)} ({sorted(k[1] for k in multi)}); not sharing their x: {bad}')
check('C127', 'v13 (audit-r8 read_n-081/read_s-003): every same-day pair of gifts in the figure shares its date’s x (control: the v12 marks)', c_samex, rd(B / 'marks.tsv'), MK12)
def c_bandd(h5):
    from datetime import date as _d, timedelta as _td
    b = re.search(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)"[^>]*data-band="([\d-]+)\.\.([\d-]+)"(?: data-pad-days="(\d+)")?', h5)
    if not b or not b.group(5):
        return (False, 'band without its tag or padding')
    d0_, d1_ = _d(2025, 5, 1), _d(2026, 11, 1); px = (404 - 66 - 12) / (d1_ - d0_).days
    x0_, x1_ = float(b.group(1)), float(b.group(1)) + float(b.group(2)); pad = int(b.group(5))
    da = d0_ + _td(days=round((x0_ - 66) / px)); db = d0_ + _td(days=round((x1_ - 66) / px))
    f_, l_ = _d.fromisoformat(b.group(3)), _d.fromisoformat(b.group(4))
    win = sorted(g['date'] for g in G if '2026-07-01' <= g['date'] <= '2026-10-31')
    ok = (b.group(3) == win[0] and b.group(4) == win[-1] and abs((f_ - da).days - pad) <= 1 and abs((db - l_).days - pad) <= 1 and db <= _d(2026, 10, 14) and pad <= 7
          and 'July 14–Oct. 5, 2026' in CT[5]['headline'])
    return (ok, f'band drawn {da}..{db}; tagged {f_}..{l_}; padding {pad} days each side; ends by Oct. 14 {db <= _d(2026, 10, 14)}')
check('C128', 'v13 (coordinator): the shaded band runs from its first to its last tagged gift date with the same padding each side, never past Oct. 14; its drawn extent matches its label within the padding (control: the v12 card 5)',
      c_bandd, (B / 'hpsci-5.html').read_text(), (HERE / 'build-v12/hpsci-5.html').read_text())
def c_ofit(t1):
    cvc = rd(T / 'jfc.tsv')[0]
    ok = float(cvc['reported_to_own_committees']) == 0 and 'none of it passed on through Oct. 14, 2026' in t1 and 'none passed on' not in t1
    return (ok, 'card 1: "none of it passed on" (the $35,000; the committee itself passed $26,600 to the NRCC on March 12, 2026, FEC 1966848 SB22.4102)')
check('C129', 'v13 (audit-r8 read_n-020): card 1 says none of the gifts was passed on, not that the committee passed on nothing (control: the v12 card 1)', c_ofit, TEXT[1], rd(HERE / 'build-v12/cards_text.tsv')[0]['text'])
DSP8 = HERE / 'audit-r8' / 'dispositions.tsv'
PL8 = [r for r in rd(HERE.parent / 'audit-r8-controls' / 'r8-planted.tsv') if r['set'] == 'hpsci']
def c_disp8(rows):
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r8' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    names = {r[0] for r in RES} | {'C130'}
    have = [r['finding_key'] for r in rows]
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names for c in r['check'].split(';'))]
    def cardt(pg):
        return TEXT[int(pg.split('-')[1].split('.')[0])].replace('huang-hearings-eight-leaders', '')
    planted_ok = all(p['original'] in cardt(p['page']) and p['planted'] not in cardt(p['page']) for p in PL8) and len(PL8) == 4
    npl = sum(1 for r in rows if r['class'].startswith('planted control, caught'))
    ok = set(keys) == set(have) and len(have) == len(set(have)) and not bad and planted_ok and npl == len(PL8) and all(r['class'] and r['what_was_done'] and r['record'] for r in rows)
    return (ok, f'{len(keys)} non-confirmed findings; rows {len(rows)}; planted dispositioned {npl}/{len(PL8)}; unknown checks {bad}; planted texts absent from the build {planted_ok}')
D8R = rd(DSP8) if DSP8.exists() else []
check('C130', 'v13: every non-confirmed audit-r8 finding dispositioned once (the four planted controls confirmed absent from the build), with record and check (control: one row removed)', c_disp8, D8R, D8R[1:])

with open(OUTD / 'checks.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['check', 'status', 'what', 'detail']); w.writerows(RES)
for r in RES:
    print('\t'.join(r))
nf = sum(1 for r in RES if r[1] == 'FAIL')
print(f'checks: {len(RES)}, FAIL {nf}')
raise SystemExit(1 if nf else 0)
