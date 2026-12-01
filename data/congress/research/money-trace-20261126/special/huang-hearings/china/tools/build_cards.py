"""Build the China-committee pair set (Moolenaar, chair; Khanna, ranking member) as HTML from tables/ only; numbers by script.
Run: python3 -I tools/build_cards.py [--out DIR]   -> DIR/china-<n>.html, DIR/cards_text.tsv, DIR/timeline_marks.tsv, DIR/jobs.json
PNG: <owner's machine>/python /mnt/data/projects/anthropic/congress/scripts/alt_member_dossier_x_capture.py DIR/jobs.json
Style: tools/card_style.css (copied from the project's card files). Marker shapes: scripts/dot_timeline.py shape()/icon(), imported read-only."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, datetime as dt, html, json, math, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[4]
M = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from dot_timeline import shape, icon  # noqa: E402  (read-only import of the shared marker shapes)

T = HERE / 'tables'
OUT = HERE / 'build'
if '--out' in sys.argv:
    OUT = Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
CSS = (HERE / 'tools/card_style.css').read_text()
ACC, ACCD, INK, MUT, MUT2, RULE, NAVY, CARD = '#C96442', '#9A3E20', '#141413', '#4A4843', '#77736A', '#E1DCD0', '#3D4F6B', '#FFFFFF'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
KEYS = ['moolenaar', 'khanna']
SUR = {'moolenaar': 'Moolenaar', 'khanna': 'Khanna'}
FAIR = 'A person’s gift is that person’s own money. A record shows a date, not a motive.'
EXTRA = """
.duo{display:grid;grid-template-columns:1fr 1fr;gap:0 14px;margin-top:16px}
.duo .c{padding-left:11px;border-left:3px solid #C96442}
.duo .who2{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:19px;line-height:1.15}
.duo .rl{font-size:10.2px;color:#4A4843;margin-top:3px;line-height:1.3;font-weight:500}
.duo .n{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:38px;letter-spacing:-1px;line-height:1.05;margin-top:8px}
.duo .l{font-size:11.6px;font-weight:600;margin-top:3px;line-height:1.3}
.duo .l em{font-style:normal;color:#9A3E20}
.duo .s{font-size:10.2px;color:#4A4843;margin-top:4px;line-height:1.38}
.big2{margin-top:14px;font-size:12.4px;line-height:1.45;color:#141413;border-top:1px solid #E1DCD0;padding-top:9px}
.q{font-size:12.2px;line-height:1.45;padding:6px 0 6px 11px;border-left:2px solid #E1DCD0;margin-top:7px}
.q.a{border-left-color:#C96442}
.q .w{display:block;font-size:9.6px;color:#77736A;margin-top:3px;line-height:1.35}
.q .sp{display:block;font-size:9.2px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#4A4843;margin-bottom:2px}
.lgd{display:flex;flex-wrap:wrap;gap:2px 10px;font-size:9.2px;color:#4A4843;margin:6px 13px 2px}
.lgd span{display:inline-flex;align-items:center;gap:4px}
.dl{display:grid;grid-template-columns:96px 14px 1fr;gap:0 5px;align-items:baseline;font-size:10.8px;line-height:1.38;padding:3.5px 0;border-top:1px solid #EEEBE2}
.dl .dd{font-weight:700;color:#4A4843;font-size:10.2px}
.dl svg{vertical-align:-1px}
.bk{padding:8px 0 8px;border-top:1px solid #EEEBE2}
.bk:first-of-type{border-top:0}
.bk .h{display:grid;grid-template-columns:1fr 54px 50px;gap:0 6px;align-items:baseline}
.bk .bn{font-weight:700;font-size:12.8px}
.bk .bt{font-size:11.6px;font-weight:600}
.bk .of{display:block;font-size:9.6px;color:#77736A;line-height:1.35;margin-top:2px}
.bk .na,.bk .nn{text-align:right;font-weight:700;font-size:15px}
.bk .na{color:#9A3E20} .bk .nn{color:#6F7B62} .bk .z{color:#77736A;font-weight:400}
.bk .roles{margin-top:4px;font-size:10.2px;color:#4A4843;line-height:1.5}
.bk .tag{display:inline-block;font-size:7.6px;letter-spacing:0.6px;font-weight:700;text-transform:uppercase;padding:1.2px 4px;border-radius:3px;border:1px solid #3D4F6B;color:#3D4F6B;margin-left:4px;vertical-align:1.5px}
.bk .cnt{font-size:9.4px;color:#77736A;margin-top:2px;line-height:1.3}
.colh{display:grid;grid-template-columns:1fr 54px 50px;gap:0 6px;font-size:8.2px;letter-spacing:0.7px;text-transform:uppercase;color:#77736A;font-weight:700;padding-bottom:5px;border-bottom:1px solid #E1DCD0;line-height:1.25}
.colh span+span{text-align:right}
.gt{display:grid;grid-template-columns:1fr 58px 58px 46px;gap:0 6px;align-items:baseline;font-size:11.2px;padding:2px 0;border-top:1px solid #EEEBE2;line-height:1.3}
.gt.hd{font-size:8.2px;letter-spacing:0.7px;text-transform:uppercase;color:#77736A;font-weight:700;border-top:0;padding-bottom:5px;border-bottom:1px solid #E1DCD0}
.gt .r{text-align:right;font-weight:700}
.gt .z{color:#B5B0A5;font-weight:400}
.gt .o{display:block;font-size:9.2px;color:#77736A;font-weight:400}
.gt .nm{font-weight:600}
.gt.top .nm:before{content:"▲ ";font-size:8px;color:#9A3E20}
.gt.sum{border-top:1.5px solid #E1DCD0;font-weight:700}
.src{font-size:10.2px;line-height:1.45;color:#4A4843;padding:5px 0;border-top:1px solid #EEEBE2}
.src b{color:#141413}
.box.tight .src{padding:3px 0;line-height:1.4}
.ic{display:inline-block}
.duo .nv{font-size:10.6px;color:#141413;margin-top:6px;line-height:1.35;padding-top:5px;border-top:1px dashed #E1DCD0}
.cmp{display:grid;grid-template-columns:1fr 92px 92px;gap:0 8px;align-items:baseline;font-size:11.4px;padding:3px 0;border-top:1px solid #EEEBE2;line-height:1.3}
.cmp.hd{font-size:8.2px;letter-spacing:0.7px;text-transform:uppercase;color:#77736A;font-weight:700;border-top:0;padding-bottom:5px;border-bottom:1px solid #E1DCD0}
.cmp .r{text-align:right;font-weight:700}
.nt{display:grid;grid-template-columns:1fr 34px 62px;gap:0 6px;align-items:baseline;font-size:11.2px;padding:2px 0;border-top:1px solid #EEEBE2;line-height:1.3}
.nt.hd{font-size:8.2px;letter-spacing:0.7px;text-transform:uppercase;color:#77736A;font-weight:700;border-top:0;padding-bottom:5px;border-bottom:1px solid #E1DCD0}
.nt .r{text-align:right;font-weight:700}
.nt .o{display:block;font-size:9.2px;color:#77736A;font-weight:400}
.nt .nm{font-weight:600}
.nt.sum{border-top:1.5px solid #E1DCD0;font-weight:700}
"""
_TEXT = []   # (card, kind, text) for cards_text.tsv


def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def usd(v):
    return f'${v:,.0f}'


def dlong(s):
    d = dt.date.fromisoformat(s)
    return f'{MON[d.month - 1]} {d.day}, {d.year}'


def thru(a, b):
    """v11 (wording rule C): a date range reads "<a> through <b>"; the first year is dropped when both share it."""
    da, db = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    return (f'{MON[da.month - 1]} {da.day}' if da.year == db.year else dlong(a)) + ' through ' + dlong(b)


def dshort(s):
    d = dt.date.fromisoformat(s)
    return f'{MON[d.month - 1]} {d.day}'


def esc(s):
    return html.escape(s, quote=False)


def num_word(n):
    return ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] if n <= 10 else str(n)


SUM = {r['key']: r for r in rd('pair_summary.tsv')}
G = rd('gifts.tsv')
GV = rd('givers.tsv')
BL = rd('bills.tsv')
REP = rd('anthropic_reports.tsv')
OTH = rd('other_subject_bills.tsv')
POSTS = rd('posts.tsv')
NV = {r['key']: r for r in rd('nvidia.tsv')}
JFC = rd('jfc.tsv')                       # v4 (X04)
NVW = rd('nvidia_lobbyists_wider.tsv')    # v4 (X05)
LOC = rd('lobbyist_other_clients.tsv')    # v4 (X12)
LM = tsv(HERE / 'tools/landmarks_manual.tsv')
Q = {r['id']: r for r in tsv(HERE / 'tools/quotes.tsv')}
STORY = {r['card']: r for r in tsv(HERE / 'story.tsv')}
BUILT = dt.date.today().isoformat()   # local calendar day (America/Chicago), as the project's cards print it
# v6: "FEC reports on file" = each committee's latest report's coverage-through date, as the reports state it (tables/filings_coverage.tsv);
# never the files' modification times (v1-v5 printed the newest file time, Nov. 26, 2026)
COV = {r['member_key']: r for r in rd('filings_coverage.tsv')}
RA = [r for r in rd('reattributed.tsv') if r['member_key']]       # v6 (R200): reattributed lines, counted for the person named
RA_IDS = {r['gift_id'] for r in RA}
FLAG = [r for r in rd('flagged.tsv') if r['member_key']]          # v6: counted lines the committee flags for refund or reattribution
GNN = rd('gain_no_number.tsv')                                    # v6: reports naming the GAIN AI Act without a number
NS = {r['member_key']: r for r in rd('nvside_summary.tsv')}      # v8: Nvidia's side, copied by tools/nvside_tables.py from the measurement
NSG = rd('nvside_givers.tsv')
NSL = rd('nvside_gifts.tsv')
# v9 (brief C): one wording in all five sets, after the FEC's own pages (pages/fec-*.html; tools/v9_pages.py asserts their words)
UNDER200 = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online '
            'giving platform (ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')
LB = {r['member_key']: r for r in rd('lobbyists_both.tsv')}       # v9: both companies' lobbyists, one rule (../lobbyists-both-20261130)
LBG = rd('lobbyists_both_gifts.tsv')
LCOV = rd('lobbyists_coverage.tsv')                                    # v10: per committee, every report and 48-hour notice on file Nov. 30, 2026
ES = rd('employer_source.tsv')                                          # v10: employer source rule (tools/emp_source.py; rulings R10, R36)
ROLE_W = {'campaign': 'campaign', 'leadership PAC': 'leadership PAC', 'joint fundraising': 'joint fund'}


def lob_cov(k, full=True):
    """v10 (coverage rule): the committees' reading period for one leader, from tables/lobbyists_coverage.tsv, latest first."""
    rs = sorted([r for r in LCOV if r['member_key'] == k], key=lambda r: r['coverage_end'], reverse=True)
    if len(rs) == 1:
        return f'{SUR[k]}’s {ROLE_W[rs[0]["role"]]} through {dlong(rs[0]["coverage_end"])}'
    return (f'{SUR[k]}’s {ROLE_W[rs[0]["role"]]} through {dlong(rs[0]["coverage_end"])}, '
            + ', '.join(f'his {ROLE_W[r["role"]]} {dshort(r["coverage_end"])}' for r in rs[1:]))


def es_rows(side):
    return [r for r in ES if r['side'] == side and r['employers_differ'] == 'yes']


def cov_text():
    th = {k: COV[k]['coverage_through'] for k in KEYS}
    if len(set(th.values())) == 1:
        return f'the latest of each covering through {dlong(th["moolenaar"])}'
    return 'the latest covering through ' + ' and '.join(f'{dlong(th[k])} ({SUR[k]})' for k in KEYS)


TOT = {k: float(SUM[k]['counted_usd']) for k in KEYS}
PAIR = sum(TOT.values())
N = 10
# v7 (audit-r3 ruling): the givers card moves to second place; every cross-reference reads its number from POS
# v8 (Nvidia-side round): Nvidia's side of the givers gets its own card, third, beside the givers card; the rest move down one
POS = {'lead': 1, 'givers': 2, 'nvside': 3, 'timeline': 4, 'bills': 5, 'bills2': 6, 'hearing': 7, 'words': 8, 'pressed': 9, 'sources': 10}
REPO = 'github.com/kevinnbass/huang-hearings-eight-leaders'


def cr(k):
    return f'card {POS[k]}'
_th = sorted({COV[k]['coverage_through'] for k in KEYS})
SOURCES_LINE = (f'Sources: FEC reports on file, covering through {" and ".join(dlong(t) for t in _th)}; lobbying filings; letters, releases, '
                f'the transcript, posts on X. Built {dlong(BUILT)}. Records, checks and every correction: {REPO}')


def q(i):
    return esc(Q[i]['quote'])


def page(i, kicker, headline, body, lead=False):
    assert STORY[str(i)]['headline'] == headline, (i, headline, STORY[str(i)]['headline'])
    _TEXT.append((i, 'headline', headline))
    h = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
         f'<div class="mast"><span>CHINA COMMITTEE · ANTHROPIC &amp; CONGRESS</span>'
         f'<span class="pg">{i} / {N}</span></div>')
    if not lead:
        h += f'<div class="ph"><div class="k">{esc(kicker)}</div><h2>{esc(headline)}</h2></div>'
    h += body
    h += f'<div class="sp"></div><div class="foot"><b>{FAIR}</b><br>{esc(SOURCES_LINE)}</div></body></html>'
    (OUT / f'china-{i}.html').write_text(h, encoding='utf-8')


# ---------------------------------------------------------------- card 1: lead
def card1():
    k_m, k_k = SUM['moolenaar'], SUM['khanna']
    people = len({g['person_key'] for g in G})
    gifts = len(G)
    cols = ''
    for k, role in [('moolenaar', 'R-Mich. · Chair'), ('khanna', 'D-Calif. · Ranking member (senior member of the minority party)')]:
        s = SUM[k]
        cols += (f'<div class="c"><div class="who2">Rep. {esc(s["name"])}</div><div class="rl">{role}</div>'
                 f'<div class="n">{usd(TOT[k])}</div><div class="l">from {s["givers"]} <em>people who list Anthropic as their employer</em></div>'
                 f'<div class="s">{s["gifts"]} gifts, {dlong(s["first_date"])}–{dlong(s["last_date"])} · {esc(s["rank_text"])} in such gifts</div>'
                 f'<div class="nv">{nv_col(k)}<br>{lob_col(k)}</div></div>')
    hl = STORY[str(POS['lead'])]['headline']
    # v6: the headline's number is recomputed here and must equal story.tsv's
    nv_pair = sum(float(NS[k]['nv_usd']) for k in KEYS)
    assert float(NS['moolenaar']['nv_usd']) == 0 and float(NS['khanna']['nv_usd']) == nv_pair   # v8: "all to Khanna"
    assert hl == (f'{usd(PAIR)} from people who list Anthropic as their employer to the two leaders of the committee Jensen Huang faces on Dec. 1; '
                  f'people who list Nvidia gave them {usd(nv_pair)}, all to Khanna'), hl
    body = (f'<div class="who"><div class="name" style="font-size:23px">{esc(hl)}</div>'
            f'<div class="role">House Select Committee on the Chinese Communist Party (the China committee)</div></div>'
            f'<div class="duo">{cols}</div>'
            f'<div class="big2">Together {usd(PAIR)} from {people} people in {gifts} gifts, all to their own campaign committees. '
            f'Counted the same way, people who list Nvidia as their employer gave {usd(nv_pair)}, all to Khanna ({cr("nvside")}). '
            f'Lobbyists’ gifts are never added. '
            f'Anthropic’s PAC: nothing for either; {nvpac_line()} {UNDER200}</div>'
            '<ul class="pts">'
            f'<li>On Dec. 1, Nvidia’s Jensen Huang is due before the China committee and the Foreign Affairs and Intelligence committees: '
            f'on Nov. 12 the chairmen asked him for “{q("Q21")}.”</li>'
            f'<li>Anthropic’s co-founder testified to the same committee on June 25, 2025. Both men questioned him.</li>'
            f'<li>Anthropic’s lobbying reports name {num_word(n_release_named())} of the {num_word(n_release())} chip bills the chairmen urged Congress '
            f'to pass on Nov. 12, 2026; {nv_too()}.</li></ul>')
    _TEXT.append((1, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(1, '', hl, body, lead=True)


def nv_col(k):
    """v8: Nvidia's side under each leader's Anthropic figure, same basis (tables/nvside_summary.tsv)."""
    n = NS[k]
    if float(n['nv_usd']) == 0:
        return 'People who list Nvidia as their employer: <b>$0</b>'
    return (f'People who list Nvidia as their employer: <b>{usd(float(n["nv_usd"]))}</b> from {n["nv_people"]} people, {n["nv_gifts"]} gifts, '
            f'{dlong(n["nv_first"])}–{dlong(n["nv_last"])}' + (f' (the last on a 48-hour notice, {cr("nvside")})' if n['nv_last'] == n['nv_notice_date'] else ''))


def lob_col(k):
    """v9: both companies' lobbyists under each leader (tables/lobbyists_both.tsv), counted apart from the employer figures."""
    a, n = float(LB[k]['anthropic_total_usd']), float(LB[k]['nvidia_total_usd'])
    if a == 0 and n == 0:
        return 'Lobbyists at firms registered for either company: <b>$0</b>'
    return (f'Lobbyists at firms registered for Nvidia: <b>{usd(n)}</b>; for Anthropic: <b>{usd(a)}</b>')


def lob_note():
    """v9 (reader S2; brief B): both companies' lobbyists for the pair, one rule, with the limits; every figure from tables/lobbyists_both*.tsv."""
    m, k = LB['moolenaar'], LB['khanna']
    assert all(float(LB[x]['anthropic_total_usd']) == 0 for x in KEYS) and float(k['nvidia_total_usd']) == 0
    cg = [r for r in LBG if r['member_key'] == 'moolenaar' and r['counted'] == 'yes' and r['client_side'] == 'nvidia']
    nm = [r for r in cg if r['named_for_client_that_quarter'] == 'yes']
    un = [r for r in cg if r['named_for_client_that_quarter'] != 'yes']
    assert len({r['giver'] for r in nm}) == 1 and len({r['giver'] for r in un}) == 1 and len({r['firm'] for r in nm}) == 1
    assert abs(sum(float(r['amount']) for r in nm) - float(m['nvidia_named_usd'])) < 0.005 and abs(sum(float(r['amount']) for r in cg) - float(m['nvidia_total_usd'])) < 0.005
    # v10 headline/basis rule: Moolenaar's Nvidia figure is the same on every basis the card's words cover (own reports alone; with committees; from 2024)
    assert all(float(m[f]) == float(m['nvidia_total_usd']) for f in ('nvidia_lobbyist_reports_basis_usd', 'nvidia_with_committee_reports_usd', 'nvidia_from2024_total_usd'))
    assert float(m['nvidia_lobbyist_reports_basis_named_usd']) == float(m['nvidia_from2024_named_usd']) == float(m['nvidia_named_usd'])
    assert all(float(LB[x][f'anthropic_{f}']) == 0 for x in KEYS for f in ('total_usd', 'with_committee_reports_usd', 'from2024_total_usd'))
    firm = lambda r: re.sub(r'\s*\(.*', '', r['firm']).title().replace('Bgr', 'BGR')
    return (f'Lobbyists, counted apart: at firms registered for Nvidia, Moolenaar got {usd(float(m["nvidia_total_usd"]))} in {num_word(len(cg))} gifts: '
            f'{usd(float(m["nvidia_named_usd"]))} from {person_t(nm[0]["giver"])} of {firm(nm[0])}, whom the firm’s Nvidia filings named as a lobbyist at the time of the gifts, and '
            f'{usd(sum(float(r["amount"]) for r in un))} from a {firm(un[0])} lobbyist whom the firm’s Nvidia filings do not name. Khanna got nothing; '
            f'nor did either from firms registered for Anthropic ({cr("sources")}). '
            'A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.')


def person_t(s_):
    return ' '.join(w.capitalize() for w in s_.split())


def nvpac_line():
    """v8: Nvidia's own PAC, from its own filings (Form 1 date; its one report's coverage; no line giving to a candidate or committee)."""
    n = NS['khanna']
    assert int(n['nvpac_gift_lines']) == 0 and n['nvpac_form1_date'] == '2026-08-27'
    return (f'Nvidia’s own PAC, registered with the FEC on {dlong(n["nvpac_form1_date"])}, reported no gifts to anyone through '
            f'{dlong(n["nvpac_report_through"])}.')


def nv_too():
    """v7 (rule 1): the same fact for Nvidia, from the same table column the card's Nvidia column prints."""
    a = {b['code'] for b in BL if b['in_nov12_release'] == 'yes' and int(b['anthropic_reports_either']) > 0}
    n = {b['code'] for b in BL if b['in_nov12_release'] == 'yes' and int(b['nvidia_reports_either']) > 0}
    return f'Nvidia’s name {num_word(len(n))} of the {num_word(n_release())} too' + (' (not the same ' + num_word(len(n)) + ')' if n != a else '')


def n_release():
    return sum(b['in_nov12_release'] == 'yes' for b in BL)


def n_release_named(side='anthropic'):
    return sum(b['in_nov12_release'] == 'yes' and int(b[f'{side}_reports_either']) > 0 for b in BL)


# ---------------------------------------------------------------- card 2: two-lane dot timeline (v2: no overlapping marks, one mark per report)
MARKS = []
LANES_OUT = {'committee': (36, 70), 'moolenaar': (70, 166), 'khanna': (166, 286), 'anthropic': (286, 324)}   # must equal LANES in card2
PLACED = []   # (x, y, r, kind, ref) of every mark, for the overlap check


def place(cands, base_y, step, taken, lo=-1e9, hi=1e9):
    """Greedy: put each mark (x, r, payload) at the free slot nearest base_y (0, -step, +step, -2step, ...) where it overlaps no mark
    already placed in this band (centre distance >= r1 + r2 + 0.8) and lies wholly inside [lo, hi] (v3: inside its own lane)."""
    out = []
    for x, r, payload in sorted(cands, key=lambda c: (c[0], -c[1])):
        k = 0
        while True:
            off = 0 if k == 0 else ((k + 1) // 2) * step * (-1 if k % 2 else 1)
            y = base_y + off
            if lo <= y - r and y + r <= hi and all(math.hypot(x - tx, y - ty) >= r + tr + 0.8 for tx, ty, tr in taken):
                break
            k += 1
            if k > 60:
                raise SystemExit(f'no room in lane for mark at x={x:.1f} base={base_y} lo={lo} hi={hi} r={r} taken={[(round(a),round(b)) for a,b,c in taken if abs(a-x)<12]}')
        taken.append((x, y, r))
        out.append((x, y, r, payload))
    return out


def card2():
    W, LX, RX = 388, 70, 380
    d0, d1 = dt.date(2025, 1, 1), dt.date(2026, 12, 31)
    span = (d1 - d0).days

    def X(s):
        return LX + (RX - LX) * (dt.date.fromisoformat(s) - d0).days / span
    rows = {'labels': 4, 'committee': 54, 'moolenaar_g': 98, 'moolenaar_a': 148, 'khanna_g': 208, 'khanna_a': 264, 'anth': 305, 'axis': 330}
    LANES = {'committee': (36, 70), 'moolenaar': (70, 166), 'khanna': (166, 286), 'anthropic': (286, 324)}   # lane rules at 70, 166, 286
    GB = {'moolenaar': (72, 141), 'khanna': (168, 256)}; AB = {'committee': (37, 69.5), 'moolenaar': (141, 154), 'khanna': (249, 273)}
    POSTY = {'moolenaar': 159, 'khanna': 280}
    H = 344
    svg = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-figure="timeline">']
    m = dt.date(2025, 1, 1)
    while m <= d1:
        x = X(m.isoformat())
        if m.month in (1, 4, 7, 10):
            svg.append(f'<line x1="{x:.1f}" y1="44" x2="{x:.1f}" y2="{rows["axis"] - 6}" stroke="#EEEBE2" stroke-width="{1.2 if m.month == 1 else 0.8}"/>')
            lab = str(m.year) if m.month == 1 else ['', 'Jan', '', '', 'Apr', '', '', 'Jul', '', '', 'Oct'][m.month]
            svg.append(f'<text x="{x:.1f}" y="{rows["axis"] + 8}" font-size="8.6" text-anchor="middle" fill="{MUT}" font-weight="{700 if m.month == 1 else 400}">{lab}</text>')
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    svg.append(f'<line x1="{LX}" y1="{rows["axis"] - 6}" x2="{RX}" y2="{rows["axis"] - 6}" stroke="{RULE}" stroke-width="1"/>')
    for y, t1, t2 in [(rows['committee'], 'Their', 'committee'), (rows['moolenaar_g'] + 10, 'Moolenaar', ''), (rows['khanna_g'] + 10, 'Khanna', ''),
                      (rows['anth'], 'Anthropic', 'reports')]:
        svg.append(f'<text x="2" y="{y - (3 if t2 else -3):.1f}" font-size="9.4" font-weight="700" fill="{INK}">{t1}</text>')
        if t2:
            svg.append(f'<text x="2" y="{y + 8:.1f}" font-size="9" fill="{MUT}">{t2}</text>')
    for y in (70, 166, 286):
        svg.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#EEEBE2" stroke-width="0.8"/>')
    # gifts: one dot per gift, area by dollars; no dot overlaps another
    rmax = 5.5
    TAKEN = {'committee': [], 'moolenaar': [], 'khanna': []}   # gifts and actions of one member share a list: none overlaps
    for k in KEYS:
        taken = TAKEN[k]
        cands = [(X(g['date']), max(2.6, rmax * math.sqrt(float(g['usd']) / 7000)), g) for g in G if g['member_key'] == k]
        for x, y, r, g in place(cands, rows[f'{k}_g'], 11, taken, *GB[k]):
            v = float(g['usd'])
            if g['gift_id'] in RA_IDS:   # v6 (R200): a reattributed gift, its own open marker, same area rule, counted once
                svg.append(shape('circle_o', x, y, r, ACCD, CARD, False, f'data-gift="{g["gift_id"]}" data-usd="{v:.2f}" data-date="{g["date"]}" data-reattributed="yes"'))
            else:
                svg.append(shape('gift', x, y, r, ACC, CARD, False, f'data-gift="{g["gift_id"]}" data-usd="{v:.2f}" data-date="{g["date"]}"'))
            MARKS.append({'kind': 'gift_reattributed' if g['gift_id'] in RA_IDS else 'gift', 'lane': k, 'date': g['date'], 'usd': f'{v:.2f}', 'ref': g['gift_id']})
            PLACED.append((x, y, r, 'gift', g['gift_id'], k))
        svg.append(f'<text x="2" y="{rows[f"{k}_g"] + 22:.1f}" font-size="9.2" font-weight="700" fill="{ACCD}">{usd(TOT[k])}</text>')
        # v7 (reader S13): the actions row of each lane carries its own label
        svg.append(f'<text x="2" y="{rows[f"{k}_a"] + 3:.1f}" font-size="8.6" fill="{MUT}">bills, events</text>')
    # member actions and committee events: bills (tri_up), letters/statements/events (plus), ads (pent), hearing (tri_down)
    acts = {'committee': [], 'moolenaar': [], 'khanna': []}
    for b in BL:
        for k in KEYS:
            if b[f'role_{k}']:
                d = b[f'role_date_{k}']
                acts[k].append((X(d), 4.6, ('tri_up', NAVY, False, f'data-bill="{b["code"]}" data-date="{d}"', 'bill', d, f'{b["bill"]} {b[f"role_{k}"]}')))
    for r in LM:
        sh = {'hearing': 'tri_down', 'ads': 'pent'}.get(r['kind'], 'plus')
        col = INK if r['lane'] == 'committee' else (ACCD if r['kind'] == 'ads' else NAVY)
        acts[r['lane']].append((X(r['date']), 4.6, (sh, col, r['id'] == 'L09', f'data-landmark="{r["id"]}" data-date="{r["date"]}"', r['kind'], r['date'], r['id'])))
    for lane, base in [('committee', rows['committee']), ('moolenaar', rows['moolenaar_a']), ('khanna', rows['khanna_a'])]:
        taken = TAKEN[lane]
        for x, y, r, (sh, col, hol, extra, kind, d, ref) in place(acts[lane], base, 10, taken, *AB[lane]):
            svg.append(shape(sh, x, y, 4.4, col, CARD, hol, extra))
            MARKS.append({'kind': kind, 'lane': lane, 'date': d, 'usd': '', 'ref': ref})
            PLACED.append((x, y, r, kind, ref, lane))
    for k in KEYS:
        ps = [p for p in POSTS if p['member_key'] == k and 'huang_nvidia' in p['kinds']]
        a, b = min(p['date'] for p in ps), max(p['date'] for p in ps)
        xa, xb = X(a), X(b)
        y = POSTY[k]
        PLACED.append(((xa + xb) / 2, y, 3.6, 'posts', k, k))
        svg.append(f'<g data-posts="{k}" data-from="{a}" data-to="{b}"><rect x="{xa - 1:.1f}" y="{y - 2.2:.1f}" width="{xb - xa + 2:.1f}" height="4.4" rx="2.2" fill="{NAVY}" fill-opacity="0.75"/>'
                   f'<line x1="{xa - 1:.1f}" y1="{y - 3.6:.1f}" x2="{xa - 1:.1f}" y2="{y + 3.6:.1f}" stroke="{NAVY}" stroke-width="1.3"/>'
                   f'<line x1="{xb + 1:.1f}" y1="{y - 3.6:.1f}" x2="{xb + 1:.1f}" y2="{y + 3.6:.1f}" stroke="{NAVY}" stroke-width="1.3"/></g>')
        MARKS.append({'kind': 'posts', 'lane': k, 'date': f'{a}..{b}', 'usd': '', 'ref': f'{len(ps)} posts naming Huang or Nvidia'})
    # Anthropic's lobbying reports: one mark per report, none overlapping
    taken = []
    for x, y, r, rr in place([(X(r['posted']), 4.0, r) for r in REP], rows['anth'], 9, taken, 288, 322):
        svg.append(shape('doc', x, y, 3.4, ACCD, CARD, False, f'data-report="{rr["uuid"]}" data-date="{rr["posted"]}"'))
        MARKS.append({'kind': 'report', 'lane': 'anthropic', 'date': rr['posted'], 'usd': '', 'ref': rr['uuid']})
        PLACED.append((x, y, r, 'report', rr['uuid'], 'anthropic'))
    # labels, each with a dashed guide
    gk = [g for g in G if g['member_key'] == 'khanna']
    last_k = max(g['date'] for g in gk)
    mb = next(b for b in BL if b['code'] == 'hr8170')
    match_d = mb['role_date_khanna']
    def top_burst(k):
        gs = sorted([g for g in G if g['member_key'] == k], key=lambda g: g['date'])
        bs, cur = [], []
        for g in gs:
            if cur and (dt.date.fromisoformat(g['date']) - dt.date.fromisoformat(cur[-1]['date'])).days > 7:
                bs.append(cur); cur = []
            cur.append(g)
        bs.append(cur)
        bu = max(bs, key=lambda b: sum(float(g['usd']) for g in b))
        a, b = bu[0]['date'], bu[-1]['date']
        when = dlong(a) if a == b else (f'{dshort(a)}–{dt.date.fromisoformat(b).day}, {b[:4]}' if a[:7] == b[:7] else f'{dshort(a)}–{dlong(b)}')
        return a, f'{SUR[k]}: {usd(sum(float(g["usd"]) for g in bu))}, {when}'
    bk, bm = top_burst('khanna'), top_burst('moolenaar')
    # v6: the card 2 headline's two bursts are recomputed here and must stand in story.tsv's headline
    assert f'{bk[1].split(": ")[1].split(", ")[0]} to Khanna on {bk[1].split(", ", 1)[1]}' in STORY[str(POS['timeline'])]['headline'], (bk, STORY[str(POS['timeline'])]['headline'])
    assert f'{bm[1].split(": ")[1].split(", ")[0]} to Moolenaar on {bm[1].split(", ", 1)[1]}' in STORY[str(POS['timeline'])]['headline'], (bm, STORY[str(POS['timeline'])]['headline'])
    labs = [('L09', 'Huang’s interview, Dec. 1', 0, '2026-12-01', 'end'), ('BM', bm[1], 1, bm[0], 'end'),
            ('BK', bk[1], 2, bk[0], 'end')]   # rows ordered so no guide crosses another label
    for lid, text, row, d, anchor in labs:
        x = X(d)
        ty = rows['labels'] + 12 * row + 6
        tx = x + (3 if anchor == 'start' else -3)
        svg.append(f'<text x="{tx:.1f}" y="{ty}" font-size="9.2" font-weight="600" fill="{INK}" text-anchor="{anchor}">{esc(text)}</text>')
        svg.append(f'<line x1="{x:.1f}" y1="{ty + 3}" x2="{x:.1f}" y2="{rows["anth"] + 10}" stroke="{MUT2}" stroke-width="0.8" stroke-dasharray="2 2"/>')
    svg.append('</svg>')
    lg = ''.join(f'<span>{icon(sh, col, CARD, hol)} {esc(t)}</span>' for sh, col, hol, t in [
        ('gift', ACC, False, 'A gift, area by dollars')] + ([('circle_o', ACCD, False, 'Reattributed from a spouse’s earlier gift')] if RA else []) + [
        ('tri_up', NAVY, False, 'He sponsors or cosponsors a bill'),
        ('plus', NAVY, False, 'Letter, statement or event'), ('span', NAVY, False, f'Posts naming Huang or Nvidia (Khanna: {SUM["khanna"]["posts_huang_nvidia_own"]} own, {SUM["khanna"]["posts_huang_nvidia_reposts"]} repost; Moolenaar: {SUM["moolenaar"]["posts_huang_nvidia_reposts"]} reposts)'),
        ('tri_down', INK, False, 'Hearing'), ('tri_down', INK, True, 'Dec. 1 interview (to come)'),
        ('pent', ACCD, False, 'Ad by Public First Action naming him (below)'),
        ('doc', ACCD, False, f'Anthropic lobbying report naming their bill or its Senate twin ({len(REP)} reports)')])
    # dated list (the figure's text version)
    items = []
    for r in LM:
        if r['id'] in ('L09',):
            sh = {'hearing': 'tri_down', 'ads': 'pent'}.get(r['kind'], 'plus')
            col = INK if r['lane'] == 'committee' else (ACCD if r['kind'] == 'ads' else NAVY)
            items.append((r['date'], dlong(r['date']), sh, col, r['id'] == 'L09', r['list_text']))
    for k in KEYS:
        gs = sorted([g for g in G if g['member_key'] == k], key=lambda g: g['date'])
        bursts, cur = [], []
        for g in gs:
            if cur and (dt.date.fromisoformat(g['date']) - dt.date.fromisoformat(cur[-1]['date'])).days > 7:
                bursts.append(cur); cur = []
            cur.append(g)
        bursts.append(cur)
        for bu in bursts:
            s = sum(float(g['usd']) for g in bu)
            if s >= 10000:
                a, b = bu[0]['date'], bu[-1]['date']
                when = dlong(a) if a == b else (f'{dshort(a)}–{dt.date.fromisoformat(b).day}, {b[:4]}' if a[:7] == b[:7] else f'{dshort(a)}–{dlong(b)}')
                items.append((a, when, 'gift', ACC, False, f'{SUR[k]}: {usd(s)} in {len(bu)} gifts'))
    by_then = len({r['uuid'] for r in REP if 'H.R. 8170' in r['bills'] and r['posted'] < match_d})
    days = (dt.date.fromisoformat(match_d) - dt.date.fromisoformat(last_k)).days
    # v7 (ruling on reader S3, rule 1): no bill-action row in the dated list (neither member's); bill dates are on the bills cards
    assert LANES == LANES_OUT
    gifts_i = sorted([it for it in items if it[2] == 'gift'], key=lambda t: t[0])
    acts_i = sorted([it for it in items if it[2] != 'gift'], key=lambda t: t[0])
    def rows_of(lst):
        return ''.join(f'<div class="dl"><span class="dd">{esc(w)}</span>{icon(sh, col, CARD, hol)}<span>{esc(t)}</span></div>' for d, w, sh, col, hol, t in lst)
    dl = (f'<div class="sec" data-group="gifts">Gifts: $10,000 or more within a week</div>{rows_of(gifts_i)}'
          '')   # v12: the Dec. 1 row ({len(acts_i)}) left to card 1's first bullet and the figure's own Dec. 1 label (height rule)
    # v6 (R200): the v5 "Not counted: $7,000 ..." note is gone (now false); the reattributed lines are dots and are explained on card 8
    ncl = [r for r in rd('not_counted.tsv') if r['member_key'] == 'khanna']
    assert not ncl, 'a reattribution line filed with Anthropic is not counted: the card wording assumes none'
    nc_note = (f' Open marks: {usd(sum(float(r["usd"]) for r in RA))} reattributed from a spouse’s gift ({cr("givers")}).') if RA else ''
    hl = STORY[str(POS['timeline'])]['headline']
    body = (f'<div class="box chart"><div class="sec in">Gifts, actions and reports, Jan. 2025 through Dec. 2026</div>{"".join(svg)}'
            f'<div class="lgd">{lg}</div></div>'
            f'<div class="box">{dl}'
            f'<div class="note">{nv_burst_line()} {pfa_line()}</div></div>')   # v9: the open-mark note left to the legend and card 2 (card height)
    _TEXT.append((POS['timeline'], 'body', re.sub(r'<[^>]+>', ' ', re.sub(r'<svg.*?</svg>', ' ', body, flags=re.S))))
    _TEXT.append((POS['timeline'], 'figure', ' | '.join(re.findall(r'<text[^>]*>([^<]*)</text>', ''.join(svg)))))
    page(POS['timeline'], 'On one time axis', hl, body)


def nv_burst_line():
    """v8: the same kind of fact for Nvidia's side, by the same burst rule the list uses (gifts no more than 7 days apart), in the body only."""
    best = 0.0
    for k in KEYS:
        gs = sorted([r for r in NSL if r['member'] == k and r['kind'].startswith('counted')], key=lambda r: r['date'])
        cur = []
        for g in gs:
            if cur and (dt.date.fromisoformat(g['date']) - dt.date.fromisoformat(cur[-1]['date'])).days > 7:
                best = max(best, sum(float(x['amount']) for x in cur)); cur = []
            cur.append(g)
        best = max(best, sum(float(x['amount']) for x in cur))
    assert best < 10000, best
    return f'Nvidia’s side ({cr("nvside")}) is not drawn on this axis; in no week did its gifts reach $10,000.'


def pfa_line():
    """v7 (reader S5): Public First Action explained where it first appears, from the saved pages: Anthropic's announcement ($40 million; its
    words on the gifts), Google's ad report (dates, district) and the ad's on-screen words (praise for his chip bills)."""
    a = (HERE / 'pages/anthropic-20260721-pfa.html').read_text(errors='replace')
    assert 'bringing our total support to $40 million' in a
    at = re.sub(r'\s+', ' ', (HERE / 'pages/anthropic-20260721-pfa.txt').read_text(errors='replace'))   # v11: the two dates of the announcements
    assert 'Feb 12, 2026 Anthropic is donating $20 million' in at and 'Published Jul 21, 2026' in at and 'Our first donation in February 2026' in at
    ad = (HERE / 'pages/repo-ad-moolenaar-mi2.txt').read_text()
    assert 'CONGRESSMAN JOHN MOOLENAAR BACKING LEGISLATION TO PUT EXPORT CONTROLS ON ADVANCED CHIPS' in ad and 'TELL HIM TO KEEP FIGHTING' in ad
    row = next(r for r in csv.DictReader(open(HERE / 'pages/xc7-google-political-ads-creative-stats.csv', newline='', encoding='utf-8'))
               if r['Ad_ID'] == 'CR04292619503667249153')
    assert row['Advertiser_Name'] == 'Public First Action Inc' and row['Geo_Targeting_Included'].startswith('MI-2')
    # v9 (reader S3): the days as Google's own ad page prints them (Pacific time: first Aug. 5, last Aug. 24); the report's UTC end (Aug. 25, 05:00) is the same moment
    fs, ls = (re.search(lab + r': (\w{3}) (\d{1,2}), (\d{4})', ad).groups() for lab in ('First shown', 'Last shown'))
    md = {m_[:3]: m_ for m_ in MON}
    a0, a1 = f'{md[fs[0]]} {fs[1]}', f'{md[ls[0]]} {ls[1]}, {ls[2]}'
    assert row['Date_Range_Start'] == f'{fs[2]}-08-0{fs[1]}' and row['Last_Served_Timestamp'] == '2026-08-25T05:00' and (fs[0], ls[0]) == ('Aug', 'Aug')
    assert 'CALL CONGRESSMAN JOHN MOOLENAAR' in ad
    return (f'Anthropic announced $40 million for Public First Action ($20 million each, Feb. 12 and July 21, 2026), “{q("Q26")}”, money that “{q("Q20")}”. '
            f'The group’s ad in Moolenaar’s district (Google’s ad page: first shown {a0}, last {a1}) says on screen he is '
            f'“{q("Q27")}” and asks viewers to call him; the record does not show what funds it drew on.')


# ---------------------------------------------------------------- cards 3 and 4: the bills
def bill_block(b):
    roles = []
    for k in KEYS:
        if b[f'role_{k}']:
            roles.append(f'<b>{SUR[k]}</b>: {b[f"role_{k}"]}, {dlong(b[f"role_date_{k}"])}')
    a_c, a_e = int(b['anthropic_reports_companion_only']), int(b['anthropic_reports_either'])
    cnt = ''
    if a_e:
        cnt = (f'Anthropic: {b["anthropic_in_house_own"]} in-house, {b["anthropic_outside_own"]} by firms it hired, filed '
               + (thru(b['anthropic_first_posted'], b['anthropic_last_posted']) if b['anthropic_last_posted'] != b['anthropic_first_posted'] else dlong(b['anthropic_first_posted']))
               + (f'; {a_c} more name{"s" if a_c == 1 else ""} only its Senate twin, {b["companion"]}' if a_c else ''))
    fa, fn = int(b['anthropic_family_extra']), int(b['nvidia_family_extra'])
    if fa or fn:
        # v6: one basis for the columns (number or other-chamber version); the reports naming the act without a number listed apart, with periods
        ga = [r for r in GNN if r['side'] == 'anthropic' and r['uuid'] in b['family_extra_uuids_anthropic'].split()]
        gn = [r for r in GNN if r['side'] == 'nvidia' and r['uuid'] in b['family_extra_uuids_nvidia'].split()]
        assert len(ga) == fa and len(gn) == fn

        def who(r):
            return 'Anthropic’s own report' if r['registrant'].lower() == 'anthropic' else f'{re.sub(r",? (LLC|INC\.?)$", "", r["registrant"], flags=re.I).title()}’s report'

        def how(r):
            return 'as Senate amendment 3505 to S. 2296' if r['how_named'].startswith('Senate amendment 3505 to') else ('by name' if r['how_named'] == 'by name' else r['how_named'])
        # v7 (reader S12): short form; who filed each Anthropic one and the quarters, by script
        def per(rs, firm):
            out = []
            for r in sorted(rs, key=lambda r: (r['year'], r['quarter'])):
                out.append(r['period'] + (', by a firm it hired' if firm and r['registrant'].lower() != 'anthropic' else ''))
            return '; '.join(out)
        same = sorted(r['period'] for r in ga) == sorted(r['period'] for r in gn)
        # v9 (reader N4): Anthropic's two name the act; Nvidia's two cite it only as Senate amendment 3505 inside their defense-bill line
        assert all(r['how_named'] != 'Senate amendment 3505, without the act’s name' for r in ga) and all(r['how_named'] == 'Senate amendment 3505, without the act’s name' for r in gn)
        cnt += (f'. {num_word(fa + fn).capitalize()} more reports, not counted above, refer to the act without its House number. '
                f'{num_word(fa).capitalize()} are Anthropic’s and name it ({per(ga, True)}). {num_word(fn).capitalize()} are Nvidia’s, for '
                + ('the same quarters' if same else per(gn, False)) + ', and cite it only as Senate amendment 3505 in a line on the defense bill.')
    tag = ''   # v7 (reader S20): the "Named Nov. 12" badge dropped; the quotation above the table names all four
    return (f'<div class="bk"><div class="h"><span><span class="bn">{b["bill"]}</span> <span class="bt">{esc(b["short_title"])}</span>{tag}'
            f'<span class="of">{esc(b["official_title"])}</span></span>'
            f'<span class="na{" z" if not a_e else ""}">{a_e}</span><span class="nn{" z" if not int(b["nvidia_reports_either"]) else ""}">{b["nvidia_reports_either"]}</span></div>'
            f'<div class="roles">{" · ".join(roles)}</div>' + (f'<div class="cnt">{esc(cnt)}</div>' if cnt else '') + '</div>')


def bills_note():
    last_q = max(f'{r["year"]} {r["quarter"]}' for r in REP)
    last_posted = max(r['posted'] for r in REP)
    return (f'<div class="note">Both columns count lobbying reports naming the bill or its Senate twin, each report once '
            f'(Anthropic’s filed through {dlong(last_posted)}, for quarters through {last_q}). '
            f'A lobbying report names a bill, not a position or the office contacted.</div>')


COLH = '<div class="colh"><span>Bill · who backs it</span><span>Anthropic reports</span><span>Nvidia reports</span></div>'


def card3():
    blocks = ''.join(bill_block(b) for b in BL if b['in_nov12_release'] == 'yes')
    hl = STORY[str(POS['bills'])]['headline']
    body = (f'<div class="q a">“{q("Q03")}.”<span class="w">Mast, Crawford and Moolenaar, chairmen of the Foreign Affairs, Intelligence and China committees, '
            f'in the China committee’s release of Nov. 12, 2026, as they asked Huang a second time to appear. The NDAA is the annual defense policy bill.</span></div>'
            f'<div class="box">{COLH}{blocks}{bills_note()}</div>')
    _TEXT.append((POS['bills'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['bills'], 'The business before them', hl, body)


BILLS_SRC = ('Congress.gov status files for each bill (sponsor, cosponsors and dates). Lobbying reports: those filed with '
             'the Senate by Anthropic, the firms it hired, and Nvidia. Bills on AI or chips: each member’s bills whose title or Congress’s '
             'summary (or the sponsor’s release) mentions artificial intelligence or chip exports.')   # v12: moved here from the sources card (height rule)


def card4():
    blocks = ''.join(bill_block(b) for b in BL if b['in_nov12_release'] != 'yes')
    oth = ''
    for k in KEYS:
        os_ = [o for o in OTH if o['member_key'] == k]
        sp = [o for o in os_ if o['role'] == 'sponsor']
        co = [o for o in os_ if o['role'] != 'sponsor']
        oth += (f'<div class="src"><b>{SUR[k]}</b>: {len(os_)} more. Sponsor: '
                + '; '.join((f'{o["bill"]} {esc(o["title"])}' if len(o['title']) < 60 else o['bill']) for o in sp)
                + '. Cosponsor: ' + ', '.join((f'{o["bill"]} ({esc(o["title"])}, {dlong(o["date"])})' if o['code'] == 'hr6322' else o['bill']) for o in co) + '.</div>')
    named_k = [b for b in BL if b['role_khanna'] and int(b['anthropic_reports_either']) > 0]
    hl = STORY[str(POS['bills2'])]['headline']
    assert len(named_k) == 1 and named_k[0]['code'] == 'hr8170'
    body = (f'<div class="box">{COLH}{blocks}{bills_note()}</div>'
            f'<div class="box"><div class="sec">Their other bills on AI or chips, none named in Anthropic’s reports</div>'
            f'<div class="note" style="margin-top:0">Khanna: the only bill of his that Anthropic’s reports name is the MATCH Act ({cr("bills")}).</div>{oth}'
            f'<div class="src"><b>Sources.</b> {esc(BILLS_SRC)}</div></div>')
    _TEXT.append((POS['bills2'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['bills2'], 'His own bill', hl, body)


# ---------------------------------------------------------------- card 5: Clark hearing
def card5():
    hl = STORY[str(POS['hearing'])]['headline']
    body = ('<div class="box"><div class="sec">Algorithms and Authoritarians: Why U.S. AI Must Lead · June 25, 2025</div>'
            '<div class="note" style="margin-top:0">Jack Clark, a co-founder of Anthropic and then its head of policy, testified with two other witnesses. '
            'Moolenaar chaired; Khanna sat as a member (he became ranking member on Jan. 7, 2026).</div>'
            f'<div class="q"><span class="sp">Moolenaar asks</span>“{q("Q04")}”</div>'
            f'<div class="q a"><span class="sp">Clark answers</span>“{q("Q05")}”</div>'
            f'<div class="q"><span class="sp">Khanna asks</span>Whether, “{q("Q07")} …” (He had opened: “{q("Q06")}”)</div>'
            f'<div class="q a"><span class="sp">Clark answers</span>“…{q("Q08")} …”</div>'
            '<div class="note">Quoted from the committee’s published transcript of June 25, 2025. Each exchange is a short excerpt of longer questioning. '
            'PRC: the People’s Republic of China.</div></div>')
    _TEXT.append((POS['hearing'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['hearing'], 'Before Huang', hl, body)


# ---------------------------------------------------------------- card 6: what they said about Huang / Nvidia
def card6():
    s_m, s_k = SUM['moolenaar'], SUM['khanna']
    global Q13A
    # v7: the headline quotes his second sentence as spoken; the body gives the sentence before it (split from the checked quotation Q13)
    _q = esc(Q['Q13']['quote']); _i = _q.index('technology.') + len('technology.')
    Q13A, Q13B = _q[:_i], _q[_i:].strip()
    assert f'“{Q13B.rstrip(".")}”' in STORY[str(POS['words'])]['headline']
    hl = STORY[str(POS['words'])]['headline']
    win = thru(min(s_m["posts_window_first"], s_k["posts_window_first"]), max(s_m["posts_window_last"], s_k["posts_window_last"]))
    shown = 3
    body = (f'<div class="box"><div class="sec">Khanna · {s_k["posts_huang_nvidia_own"]} own posts on Huang or Nvidia ({shown} shown), '
            f'{s_k["posts_huang_nvidia_reposts"]} repost</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q09"]["date"])}</span>“{q("Q09")}”</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q10"]["date"])}</span>“{q("Q10")}”</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q11"]["date"])}</span>“{q("Q11")}”</div>'
            f'<div class="q a"><span class="sp">An event, not a post · {dlong(Q["Q15"]["date"])}</span>He shared a Stanford stage with Huang: “{q("Q15")}”.</div></div>'
            f'<div class="box"><div class="sec">Moolenaar · his own words</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q13"]["date"])} · his words, posted by the committee he chairs</span>“{Q13A}” '
            'Then the headline’s words.</div>'
            f'<div class="q a"><span class="sp">{dlong(Q["Q14"]["date"])} · his statement</span>“{q("Q14")}”</div>'
            '</div>'
            f'<div class="box"><div class="sec">The committee’s words, reposted by Moolenaar</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q12"]["date"])} · @ChinaSelect post</span>“{q("Q12")}”</div>'
            f'<div class="note">On X he posted nothing of his own naming Huang or Nvidia in these weeks. He reposted the committee '
            f'{s_m["posts_reposts_chinaselect"]} times; {s_m["posts_huang_nvidia_reposts"]} of those name Huang or Nvidia.</div></div>'
            f'<div class="note">Posts on X collected for {win}: {s_k["posts_all"]} on Khanna’s two accounts, {s_m["posts_all"]} on Moolenaar’s. '
            'Counted when the text names Huang, Jensen or Nvidia.</div>')
    _TEXT.append((POS['words'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['words'], 'In their words', hl, body)


# ---------------------------------------------------------------- card 7: Khanna pressed Anthropic
def card7():
    letter = next(r for r in LM if r['id'] == 'L04')['date']
    gk = [g for g in G if g['member_key'] == 'khanna']
    after = [g for g in gk if g['date'] > letter]
    s_after = sum(float(g['usd']) for g in after)
    signers = (HERE / 'pages/khanna-letter-amodei-20260810.txt').read_text().count('Member of Congress')
    sept = next(r for r in LM if r['id'] == 'L05')['date']
    hl = STORY[str(POS['pressed'])]['headline']
    body = ('<div class="box">'
            f'<div class="q"><span class="sp">{dlong(letter)} · letter to Dario Amodei, signed by Khanna and {signers - 1} other members of Congress</span>'
            f'On three incidents in which, the letter says, “{q("Q19")}”: “{q("Q16")} …” And: “{q("Q17")} …”</div>'
            f'<div class="q"><span class="sp">{dlong(sept)} · Khanna, announcing “{q("Q23")}”</span>“{q("Q18")}.”</div></div>'
            '<div class="note">Whether Anthropic replied was not searched.</div>')
    _TEXT.append((POS['pressed'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['pressed'], 'The other direction', hl, body)


# ---------------------------------------------------------------- card 8: givers
def card8():
    rows = ''
    top = sorted(GV, key=lambda r: int(r['donor_rank_members_only']))[:3]
    topk = {r['person_key'] for r in top}
    # v6: the headline ("the three largest givers ... all gave to these two") is recomputed: the givers here hold ranks 1, 2 and 3
    assert sorted(int(r['donor_rank_members_only']) for r in top) == [1, 2, 3], [r['donor_rank_members_only'] for r in top]
    small = [r for r in GV if float(r['usd_pair']) < 300]      # v2 (audit CH-A1-61/62): gifts under $300 folded into one row
    for r in GV:
        if r in small:
            continue
        nm = r['names_as_filed'].split(' | ')[0]
        last, first = [x.strip() for x in nm.split(',', 1)]
        nm = f'{first.title() if first.isupper() else first} {last.title() if last.isupper() else last}'
        occs = []
        for o in r['occupations_as_filed'].split(' | '):
            if o.lower() not in [x.lower() for x in occs]:
                occs.append(o)
        occ = ' / '.join(occs) + (' (as filed by each committee)' if len(occs) > 1 else '')
        cells = ''.join(f'<span class="r{" z" if float(r[f"usd_{k}"]) == 0 else ""}">{usd(float(r[f"usd_{k}"])) if float(r[f"usd_{k}"]) else "–"}</span>' for k in KEYS)
        dag = '†' if any(f['person_key'] == r['person_key'] for f in FLAG) else ''   # v7 (reader S17): the flagged Aug. 19 line
        rows += (f'<div class="gt{" top" if r["person_key"] in topk else ""}"><span><span class="nm">{esc(nm)}{dag}</span><span class="o">{esc(occ)}</span></span>'
                 f'{cells}<span class="r">#{r["donor_rank_members_only"]}</span></div>')
    if small:
        cells = ''.join(f'<span class="r">{usd(sum(float(r[f"usd_{k}"]) for r in small))}</span>' for k in KEYS)
        rows += (f'<div class="gt"><span><span class="nm">{num_word(len(small)).capitalize()} more people</span><span class="o">each gave less than $300 '
                 f'({usd(sum(float(r["usd_pair"]) for r in small))} in all)</span></span>{cells}<span class="r"></span></div>')
    rows += (f'<div class="gt sum"><span>{len(GV)} people</span>' + ''.join(f'<span class="r">{usd(TOT[k])}</span>' for k in KEYS) + '<span></span></div>')
    both = [r for r in GV if r['both'] == 'yes']
    s_top = sum(float(r['usd_pair']) for r in top)
    nv_m, nv_k = NV['moolenaar'], NV['khanna']
    hl = STORY[str(POS['givers'])]['headline']
    # v7: "one or both": each of the three gave to at least one of the two, and not every one gave to both (recomputed here)
    assert all(float(r['usd_pair']) > 0 for r in top) and not all(r['both'] == 'yes' for r in top)
    body = (f'<div class="box"><div class="gt hd"><span>Giver · occupation as filed</span><span style="text-align:right">To Moolenaar</span>'
            f'<span style="text-align:right">To Khanna</span><span style="text-align:right">Giver’s rank</span></div>{rows}'
            f'<div class="note">Giver’s rank: among everyone who filed Anthropic as employer, by dollars to all serving members of Congress (ties share a rank); not a member’s rank. '
            f'▲ The top three; they gave these two {usd(s_top)}. {num_word(len(both)).capitalize()} people gave to both: '
            + ', '.join(r['names_as_filed'].split(', ')[1] + ' ' + r['names_as_filed'].split(', ')[0] for r in both) + '. ' + esc(reattrib_line())
            + ' ' + esc(dagger_line()) + '</div></div>'
            f'<div class="box"><div class="sec">Nvidia’s side</div>'
            f'<div class="note" style="margin-top:0">Counted the same way, people who list Nvidia as their employer gave Khanna {usd(float(NS["khanna"]["nv_usd"]))} '
            f'from {NS["khanna"]["nv_people"]} people and Moolenaar {usd(float(NS["moolenaar"]["nv_usd"]))}: who they are on {cr("nvside")}. '
            f'Lobbyists’ gifts, counted apart, are there too: Moolenaar {usd(float(LB["moolenaar"]["nvidia_total_usd"]))} from lobbyists at firms registered for Nvidia; '
            f'Khanna none from either company’s.</div></div>')
    _TEXT.append((POS['givers'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['givers'], 'Who gave', hl, body)


def dagger_line():
    """v7 (reader S17): the flagged counted line beside the giver's row."""
    out = []
    for f in FLAG:
        tot = sum(float(g['usd']) for g in G if g['person_key'] == f['person_key'] and g['member_key'] == f['member_key'])
        out.append(f'† {usd(float(f["usd"]))} of his {usd(tot)} is marked on {SUR[f["member_key"]]}’s report for refund or reattribution within 60 days ({cr("sources")}).')
    return ' '.join(out)


def lob_sources(n_ld, n_rs):
    """v10 (lobbyist measurement v2): both companies by one rule; coverage per committee; the eight's figures on both bases (pages/lob2-tables-by_member.tsv)."""
    m = LB['moolenaar']
    assert int(m['anthropic_not_counted_before_registration']) == n_ld
    nvb = [r for r in LBG if r['member_key'] == 'moolenaar' and r['counted'] == 'no' and r['shown_apart_as'] == 'before or after registration' and '(nvidia ' in r['reason']]
    assert len(nvb) == int(m['nvidia_not_counted_before_registration'])
    yrs = sorted({r['gift_date'][:4] for r in nvb})
    e8 = {r['member']: r for r in tsv(HERE / 'pages/lob3-tables-by_member.tsv')}   # v12: the v3 measurement
    assert len(e8) == 8
    S8 = lambda f: sum(float(r[f]) for r in e8.values())
    nt, nl, nn = S8('nvidia_total_usd'), S8('nvidia_lobbyist_reports_basis_usd'), S8('nvidia_named_usd')
    at, al, an = S8('anthropic_total_usd'), S8('anthropic_lobbyist_reports_basis_usd'), S8('anthropic_named_usd')
    assert S8('anthropic_firmpac_usd') == 0 and S8('nvidia_firmpac_usd') > 0   # v11: "lobbyists and firm PACs" only where a PAC is in the sum
    assert S8('nvidia_lobbyist_reports_basis_named_usd') == nn and S8('anthropic_lobbyist_reports_basis_named_usd') == an   # named: same on both bases
    return (f'One rule for both companies: a gift counts when the giver is a lobbyist at, or the PAC of, a firm registered to lobby for the company on the '
            f'gift’s date, and it went to the leader’s own committees. '
            f'Read in the lobbyists’ own reports (Jan. 2023 through June 2026; July–Dec. 2026 due Jan. 30, 2027) and every committee report and '
            f'48-hour notice on file Nov. 30, 2026 ({lob_cov("moolenaar")}; {lob_cov("khanna")}). Results on {cr("nvside")}; Moolenaar’s '
            f'{usd(float(m["nvidia_total_usd"]))} is the same in the lobbyists’ own reports alone. '
            f'Not counted, dated before the firm registered for the company: {n_ld} items naming Moolenaar from lobbyists at firms later registered for Anthropic '
            f'(2023–24) and {len(nvb)} from lobbyists or firms later registered for Nvidia ({yrs[0]}–{yrs[-1][2:]}); and {n_rs} lines on the '
            f'committees’ reports that match a lobbyist’s name only (employer and occupation as filed fit neither). Across the eight committee leaders in this series, '
            f'lobbyists and firm PACs of firms registered for Nvidia gave {usd(nt)} ({usd(nl)} in the lobbyists’ own reports alone), {usd(nn)} of it from lobbyists named for Nvidia; lobbyists at firms registered for Anthropic gave {usd(at)} ({usd(al)} in their own reports alone), {usd(an)} of it from lobbyists named for Anthropic. '
            f'{in_doubt_line()}Firms lobby for many clients. '
            'A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.')


def nv_lob_line():
    """v4 (cross-check X05): name the basis. Named part = lobbyists named on their firm's Nvidia filings for the quarter of the gift
    (tables/nvidia.tsv, equal to the named rows of tables/nvidia_lobbyists_wider.tsv); wider = every lobbyist at a firm filing for Nvidia that quarter."""
    reg = [r for r in NVW if r['firm_filed_for_client_that_quarter'] == 'yes' and r['filer_type'] == 'lobbyist']
    nmd = [r for r in reg if r['lobbyist_named_on_client_filings_that_quarter'] == 'yes']
    un = [r for r in reg if r['lobbyist_named_on_client_filings_that_quarter'] == 'no']
    s_n, s_w = sum(float(r['usd']) for r in nmd), sum(float(r['usd']) for r in reg)
    assert abs(s_n - float(NV['moolenaar']['nv_lob_usd'])) < 0.005
    firms = sorted({r['registrant'].title() for r in un})
    extra = (f'; {usd(s_w)} adding {" and ".join(usd(float(r["usd"])) for r in un)} from {"a" if len(un) == 1 else len(un)} {" and ".join(firms)} '
             f'lobbyist{"s" if len(un) > 1 else ""} not named on its Nvidia filings') if un else ''
    return (f'Nvidia’s lobbyists: Moolenaar {usd(s_n)} in {num_word(len(nmd))} gifts from lobbyists named on their firms’ Nvidia filings{extra}. '
            f'Nvidia lobbyists’ gifts to Khanna were not searched.')


# ---------------------------------------------------------------- v8 card 3: Nvidia's side of the givers
def notice_days():
    """v8: days from the Oct. 19 gift to the notice's filing date (the notice's own F6 line, last field)."""
    f6 = next(ln.split('\x1c') for ln in (HERE / 'pages/xc8-khanna-48h-2034953.fec').read_text(errors='replace').split('\n') if ln.startswith('F6'))
    d = f6[-1].strip()
    return (dt.date(int(d[:4]), int(d[4:6]), int(d[6:8])) - dt.date.fromisoformat(NS['khanna']['nv_notice_date'])).days


BIGG = 5000.0


def card_nv():
    k, m = NS['khanna'], NS['moolenaar']
    hl = STORY[str(POS['nvside'])]['headline']
    ak = [float(g['usd']) for g in G if g['member_key'] == 'khanna']
    at_top = sum(1 for x in ak if x == float(k['an_largest_gift']))
    assert int(k['nv_gifts_at_or_below_median']) * 2 >= int(k['nv_gifts'])
    assert hl == (f'{k["nv_people"]} people who list Nvidia gave Khanna {usd(float(k["nv_usd"]))} in {k["nv_gifts"]} gifts, half of them '
                  f'{usd(float(k["nv_median_gift"]))} or less; {k["an_people"]} who list Anthropic gave him {usd(float(k["an_usd"]))} in {k["an_gifts"]}, '
                  f'{at_top} of them {usd(float(k["an_largest_gift"]))}'), hl
    rows = [('Dollars', usd(float(k['nv_usd'])), usd(float(k['an_usd']))), ('People', k['nv_people'], k['an_people']),
            ('Gifts', k['nv_gifts'], k['an_gifts']),
            ('Half the gifts were this or less', usd(float(k['nv_median_gift'])), usd(float(k['an_median_gift']))),
            ('Largest gift', usd(float(k['nv_largest_gift'])), usd(float(k['an_largest_gift']))),
            ('Givers in California, as filed', f'{k["nv_givers_ca"]} of {k["nv_people"]}', f'{k["an_givers_ca"]} of {k["an_people"]}'),
            ]
    cmp_ = ''.join(f'<div class="cmp"><span>{esc(a)}</span><span class="r">{esc(str(b))}</span><span class="r">{esc(str(c))}</span></div>' for a, b, c in rows)
    assert int(k['nv_conduit_new_people_gifts']) + int(k['nv_conduit_reported_people_gifts']) == int(k['nv_conduit_gifts'])
    assert abs(float(k['nv_conduit_new_people_usd']) + float(k['nv_conduit_reported_people_usd']) - float(k['nv_conduit_usd'])) < 0.005
    split = (f'Nvidia’s side, {thru(k["nv_first"], k["nv_last"])}: {usd(float(k["nv_reports_usd"]))} from {k["nv_reports_people"]} people on his reports; '
             f'{usd(float(k["nv_conduit_usd"]))} in {k["nv_conduit_gifts"]} gifts that only ActBlue, which passed them on, itemises '
             f'({k["nv_conduit_new_people_gifts"]} of them from {k["nv_conduit_new_people"]} people not on his reports); {usd(float(k["nv_notice_usd"]))}, one gift of {dlong(k["nv_notice_date"])}, on a notice filed '
             f'{num_word(notice_days())} days later that no report covers yet.')
    # givers table: $300 or more by name, the rest folded (as the givers card)
    big = sorted([r for r in NSG if float(r['usd']) >= BIGG], key=lambda r: -float(r['usd']))   # v9: $5,000 or more by name (card height)
    small = [r for r in NSG if float(r['usd']) < BIGG]
    assert len(big) + len(small) == int(k['nv_people'])
    trs = ''
    for r in big:
        occs = [o.strip() for o in r['occupations_as_filed'].split(';')]
        occ = ' / '.join(dict.fromkeys(o for o in occs if o.lower() not in [x.lower() for x in occs[:occs.index(o)]]))
        cs = sorted({c.strip() for c in r['city_state_as_filed'].split(';')}, key=lambda c: (c.isupper(), c))   # mixed case first
        city = ' / '.join(dict.fromkeys(next(x for x in cs if x.lower() == c.lower()) for c in cs))
        nms = sorted({x['giver'] for x in NSL if x['giver'].replace(' ', '').upper() == r['giver_as_filed'].replace(' ', '').upper()} | {r['giver_as_filed']},
                     key=lambda s_: (s_.isupper(), s_))
        trs += (f'<div class="nt"><span><span class="nm">{esc(person(nms[0]))}</span><span class="o">{esc(occ)} · {esc(city)}</span></span>'
                f'<span class="r">{r["gifts"]}</span><span class="r">{usd(float(r["usd"]))}</span></div>')
    if small:
        trs += (f'<div class="nt"><span><span class="nm">{num_word(len(small)).capitalize()} more people</span><span class="o">each gave less than {usd(BIGG)}</span></span>'
                f'<span class="r">{sum(int(r["gifts"]) for r in small)}</span><span class="r">{usd(sum(float(r["usd"]) for r in small))}</span></div>')
    trs += (f'<div class="nt sum"><span>{k["nv_people"]} people</span><span class="r">{k["nv_gifts"]}</span><span class="r">{usd(float(k["nv_usd"]))}</span></div>')
    dist = (f'Khanna represents California’s 17th District; his House website says it takes in cities in '
            'Santa Clara and Alameda counties and lists Nvidia’s headquarters among its sites.')   # v11: Nvidia's LDA address sentence cut for height (the HQ is on his page)
    e_first, e_last = k['nv_2020_2024_first'], k['nv_2020_2024_last']
    assert float(k['an_2020_2024_usd']) == 0 and float(m['an_2020_2024_usd']) == 0 and float(m['nv_2020_2024_usd']) == 0
    # v11 (reader N3, B3): three gifts list Nvidia on one of their two filings; each said in which total it is (the earlier $8,250 or the $22,760)
    pr = [r for r in es_rows('nvidia') if r['counted_from'].endswith('(2019-24)')]
    cur = sorted((r for r in es_rows('nvidia') if not r['counted_from'].endswith('(2019-24)')), key=lambda r: r['date'])
    assert len(pr) == 1 and len(cur) == 2 and pr[0]['counted_from'].startswith('conduit') and all(r['counted_from'] == 'committee' for r in cur)
    pr = pr[0]
    co, qa = cur
    assert 'COUNTOURIS' in co['giver_as_filed'].upper() and co['other_source_employers'] == 'NOT EMPLOYED' and 'QADRI' in qa['giver_as_filed'].upper()
    assert all(any(g['date'] == r['date'] and abs(float(g['amount']) - float(r['usd'])) < 0.005 and g['kind'].startswith('counted')
                   for g in NSL if g['giver'].upper().split(',')[0] == r['giver_as_filed'].upper().split(',')[0]) for r in cur)   # both in the $22,760
    earlier = (f'Earlier, kept apart: {usd(float(k["nv_2020_2024_usd"]))} to Khanna from {k["nv_2020_2024_people"]} people who list Nvidia '
               f'(counted by person; one filed under {num_word(int(k["nv_2020_2024_most_name_forms"]))} forms of his name), {e_first[:4]}–{e_last[2:4]}; none to Moolenaar or from people who list Anthropic. Three gifts list Nvidia on one filing only and count ({cr("sources")}): '
               f'in the {usd(float(k["nv_2020_2024_usd"]))}, {usd(float(pr["usd"]))} of {dlong(pr["date"])} (ActBlue: UCI & Nvidia; Khanna’s report: UC Irvine); '
               f'in the {usd(float(k["nv_usd"]))}, {usd(float(co["usd"]))} of {dlong(co["date"])} and {person(qa["giver_as_filed"]).split()[-1]}’s {usd(float(qa["usd"]))} of '
               f'{dlong(qa["date"])} (Khanna’s report: Nvidia for both; ActBlue: not employed, and {qa["other_source_employers"].title()}).')
    assert 'UCI & NVIDIA' in pr['employer_counted_line'].upper() and 'UC IRVINE' in pr['other_source_employers'].upper()
    assert float(m['trade_pac_usd']) == 0 and float(k['trade_pac_usd']) == 0
    moo = ('Moolenaar: no gifts from people who list Nvidia, in the reports of his campaign, joint fund and leadership PAC (a PAC a member runs to give to others), WinRed or ActBlue.')
    assert all(float(SUM[x]['anthropac_usd']) == 0 for x in KEYS)
    pacs = ('PACs of trade groups that include Nvidia (Semiconductor Industry Association, ITI, TechNet): none.')   # v11: both companies' own PACs left to cards 1 and 10 (height)
    body = (f'<div class="box">'
            f'<div class="cmp hd"><span>To Khanna, counted alike</span><span style="text-align:right">List Nvidia</span><span style="text-align:right">List Anthropic</span></div>{cmp_}'
            f'<div class="note">{esc(split)}</div></div>'
            f'<div class="box">'
            f'<div class="nt hd"><span>Who gave on Nvidia’s side · as filed</span><span style="text-align:right">Gifts</span><span style="text-align:right">To Khanna</span></div>{trs}'
            f'<div class="note">{esc(dist)} {esc(moo)} {esc(pacs)}</div>'
            f'<div class="note">{esc(earlier)}</div>'   # v12: the small-gift sentence kept on card 1 (it stood on both; height rule)
            f'<div class="note">{esc(lob_note())}</div></div>')
    _TEXT.append((POS['nvside'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['nvside'], 'Nvidia’s side', hl, body)


# ---------------------------------------------------------------- card 9: sources and method
def ari_line():
    """v4 (cross-check X12): an item from a lobbyist then named on his firm's filings for another client (Americans for Responsible Innovation)."""
    rs = [r for r in LOC if r['lobbyist_named_on_client_filings_that_quarter'] == 'yes']
    return ''.join(f'; one, {usd(float(r["usd"]))} on {dlong(r["date"])}, came from a lobbyist then named on his firm’s filings for Americans for '
                   'Responsible Innovation' for r in rs)


def jfc_line():
    """v4 (cross-check X04): Moolenaar has a joint fundraising committee (FEC designation J); its reports on file hold no Anthropic employee."""
    mine = {k: [r for r in JFC if r['member_key'] == k] for k in KEYS}
    parts = []
    for k in KEYS:
        for r in mine[k]:
            assert int(r['anthropic_lines']) == 0
            parts.append(f'{SUR[k]} has a joint fundraising committee, {r["committee"].title()} (it raises money for several committees at once and passes on each '
                         f'one’s share), but its {mvf_filings()} on file show no gift from anyone who lists Anthropic as their employer')
    none = [SUR[k] for k in KEYS if not mine[k]]
    return '; '.join(parts) + (f'; {" and ".join(none)} {"has" if len(none) == 1 else "have"} none in the record.' if none else '.')


def mvf_filings():
    """v7 (number reader 4): the joint committee's filings by form type, read from the copied .fec files' first form line."""
    forms = []
    for f in sorted((HERE / 'pages').glob('xc-mvf-*.fec')):
        ln = next(x for x in f.read_text(errors='replace').split('\n') if x[:2] in ('F1', 'F3'))
        forms.append(ln.split('\x1c')[0][:2])
    n3, n1 = forms.count('F3'), forms.count('F1')
    assert n3 + n1 == len(forms) == int(JFC[0]['reports_on_file'])
    return (f'{num_word(len(forms))} filings ({num_word(n3)} reports of receipts and {num_word(n1)} statements of organization)')


def person(name_as_filed):
    last, first = [x.strip() for x in name_as_filed.split(',', 1)]
    return f'{first.title() if first.isupper() else first} {last.title() if last.isupper() else last}'


def reattrib_line(short=False):
    """v6 (ruling R200): the reattributed lines on Khanna's report, counted for the person the report names, as the filing lines state them."""
    nc = [r for r in RA if r['member_key'] == 'khanna']
    if not nc:
        return ''
    fec = HERE / 'pages/xc5-khanna-1901934.fec'
    f3 = next(ln.split('\x1c') for ln in fec.read_text(errors='replace').split('\n') if ln.startswith('F3'))
    a, b = (dt.date(int(v[:4]), int(v[4:6]), int(v[6:8])) for v in (f3[15], f3[16]))
    period = f'{MON[a.month - 1]}–{MON[b.month - 1]} {b.year}' if a.year == b.year else thru(a.isoformat(), b.isoformat())
    assert all(r['memo_code'] == 'X' for r in nc) and len({r['date'] for r in nc}) == 1 and len({r['memo_text'] for r in nc}) == 1
    assert len({r['person_key'] for r in nc}) == 1 and all('emp=Anthropic' not in r['counterpart'] for r in nc)
    who = person(next(g['name_as_filed'] for g in G if g['gift_id'] == nc[0]['gift_id']))
    tot = usd(sum(float(r['usd']) for r in nc))
    if short:
        return (f'{who}’s {tot} to Khanna ({cr("givers")}) is a spouse’s earlier gift that his committee’s report reattributes to {who.split()[-1]}; a reattributed gift is counted '
                'for the person the report names.')
    parts = ', '.join(f'{usd(float(r["usd"]))} {r["election"]}' for r in nc)
    # v7 (reader S16): the order of events in plain words
    return (f'{who}’s {tot} ({num_word(len(nc))} lines, {dlong(nc[0]["date"])}) was first filed as her spouse’s gift on {dlong(nc[0]["moved_from_date"])}, under another '
            f'employer; Khanna’s report for {period} reattributes it to her (“{nc[0]["memo_text"].lstrip("* ").strip()}”). A reattributed gift counts '
            'for the person the report names.')


def flag_line():
    """v6: a counted line the committee flags for refund or reattribution; the next report may change it."""
    out = []
    for r in FLAG:
        who = person(r['name_as_filed'])
        same = [g for g in G if g['person_key'] == r['person_key'] and g['member_key'] == r['member_key'] and g['date'] == r['date']]
        lead = (f'One of {who}’s {num_word(len(same))} {usd(float(r["usd"]))} gifts of {dlong(r["date"])}' if len(same) > 1
                else f'{who}’s {usd(float(r["usd"]))} gift of {dlong(r["date"])}')
        out.append(f'{lead} is marked on {SUR[r["member_key"]]}’s report “{r["memo_text"]}”; it is counted, and {SUR[r["member_key"]]}’s next report, due '
                   f'{dlong(r["next_report_due"])}, may change it.')
    return ' '.join(out)


def memo_line():
    """v5 (combined-set number reader): the reattribution memo lines on Khanna's report, as the filing lines state them; not counted.
    v6 (R200): no longer printed (the lines are counted); kept for the v5 record. Returns '' while no such line is uncounted."""
    nc = [r for r in rd('not_counted.tsv') if r['member_key'] == 'khanna']
    if not nc:
        return ''
    fec = HERE / 'pages/xc5-khanna-1901934.fec'
    f3 = next(ln.split('\x1c') for ln in fec.read_text(errors='replace').split('\n') if ln.startswith('F3'))
    cov = [v for v in f3 if re.fullmatch(r'\d{8}', v)][:2]
    a, b = (dt.date(int(v[:4]), int(v[4:6]), int(v[6:8])) for v in cov)
    period = f'{MON[a.month - 1]}–{MON[b.month - 1]} {b.year}' if a.year == b.year else thru(a.isoformat(), b.isoformat())
    assert all(r['memo_code'] == 'X' for r in nc) and len({r['date'] for r in nc}) == 1 and len({r['memo_text'] for r in nc}) == 1
    parts = ', '.join(f'{usd(float(r["usd"]))} {r["election"]}' for r in nc)
    return (f'Not counted: Khanna’s report for {period} lists {usd(sum(float(r["usd"]) for r in nc))} reattributed on {dlong(nc[0]["date"])} to a person '
            f'filed with employer Anthropic, from a spouse’s gift of {dlong(nc[0]["moved_from_date"])}, as {num_word(len(nc))} memo lines ({parts}) marked '
            f'“{nc[0]["memo_text"].lstrip("* ").strip()}”. Memo lines are left out of the count; the project is measuring such lines for all members.')


def conduit_line():
    """v5 (combined-set number reader): the one gift whose date and amount come from the conduit's report, not the receiving committee's."""
    cg = [g for g in G if g['extra_kind'] == 'conduit']
    assert len(cg) == 1 and cg[0]['member_key'] == 'khanna' and cg[0]['via_id'] == 'C00401224'
    g = cg[0]
    return (f'except one: a {usd(float(g["usd"]))} gift to Khanna of {dlong(g["date"])}, which his committee’s reports do not itemise, is dated and counted '
            'from ActBlue’s report of passing it on.')


def nv_method_line():
    """v8: how Nvidia's side was counted (the measurement's rule and its control), and its PAC."""
    n = NS['khanna']
    return (f'Nvidia’s side ({cr("nvside")}): the same rule and code with Nvidia as the employer; run for Anthropic, the code gives every Anthropic '
            f'figure here. Nvidia’s PAC: none (registered {dlong(n["nvpac_form1_date"])}; no gifts through {dlong(n["nvpac_report_through"])}).')


_n4 = re.sub(r'\s+', ' ', (HERE / 'pages/chairmen-letter-20261104.txt').read_text(errors='replace'))
assert 'joint, closed-door briefing' in _n4 and 'November 18, 2026' in _n4 and 'transcribed interview' not in _n4
assert 'closed-door, transcribed interview on December 1, 2026' not in _n4
DEC1_NOV4 = f'“{q("Q28")}” on Nov. 18'


def in_doubt_line():
    """v12 (lobbyist measurement v3, in_doubt.tsv): lines that match a lobbyist's name but give no employer or another, not counted; amounts, no names."""
    d = rd('lobbyists_in_doubt.tsv')
    out = ''
    for k in KEYS:
        dk = sorted((r for r in d if r['member_key'] == k), key=lambda r: -float(r['amount']))
        if dk:
            amts = ' and '.join(usd(float(r['amount'])) for r in dk)
            out += (f'{num_word(len(dk)).capitalize()} lines to {SUR[k]} ({amts}) that match a lobbyist’s name but give no employer or another are not counted. ')
    assert abs(sum(float(r['amount']) for r in d if r['member_key'] == 'khanna') - float(LB['khanna']['nvidia_in_doubt_usd']) - float(LB['khanna']['anthropic_in_doubt_usd'])) < 0.005
    return out


def es_line():
    """v10 (brief C): the employer source rule in a few words, with this set's count from tables/employer_source.tsv."""
    a, n = es_rows('anthropic'), es_rows('nvidia')
    assert not a and len(n) == 3
    return (f'A gift whose two filings differ on employer counts if either lists the company, for both companies: {num_word(len(n))} here, all Nvidia’s.')


def card9():
    hl = STORY[str(POS['sources'])]['headline']
    s_m, s_k = SUM['moolenaar'], SUM['khanna']
    rec = rd('repo_reconcile.tsv')[0]
    win = thru(min(s_m["posts_window_first"], s_k["posts_window_first"]), max(s_m["posts_window_last"], s_k["posts_window_last"]))
    nc_usd = sum(float(r['usd']) for r in rd('not_counted.tsv') if r['usd'])
    lr = rd('anthropic_lobbyist_rows.tsv')
    n_ld = sum(1 for r in lr if r['table'].endswith('lob_not_counted.tsv'))
    n_rs = sum(1 for r in lr if r['table'].endswith('lob_recipient_side.tsv'))
    assert not any(r['status'] == 'counted' for r in lr)
    src = [
        ('The money', f'Gifts filed with Anthropic as the employer, from the committees’ own FEC reports on file, {cov_text()}, each gift counted once '
                      f'and dated as the receiving committee reported it, {conduit_line()} Rank: among all 433 House members, same basis. '
                      f'{jfc_line()} A reattributed gift is counted for the person the report names ({cr("givers")}). {flag_line()} '
                      f'Anthropic’s PAC: nothing found for either. {nv_method_line()} {es_line()} A separate study in this series, of three committee chairmen, gives Moolenaar the same '
                      f'{usd(float(rec["repo_figure_usd"]))} from {rec["repo_people"]} people.'),
        ('Lobbyists', lob_sources(n_ld, n_rs)),
        ('Dec. 1', 'The Intelligence Committee’s release of Nov. 17, 2026 (“transcribed interviews”) and the chairmen’s letter of Nov. 12 '
                   f'(“{q("Q21")}”); their Nov. 4 letter had asked for {DEC1_NOV4}.'),
        ('The hearing and the posts', f'Transcript of the June 25, 2025 hearing, as published by the House. Posts on X for {win}, read in full; '
                                      'reposts are marked as such.'),
        ('Not shown', 'A gift from a person who lists Anthropic or Nvidia as their employer is that person’s own money, not the company’s. A lobbying report names a bill, not a position. '
                      'A contribution is not a vote. Nothing here shows why anyone gave, wrote or acted. Committees report on different schedules, '
                      'so the latest weeks are incomplete.'),
    ]
    rows = ''.join(f'<div class="src"><b>{esc(a)}.</b> {esc(html.unescape(b))}</div>' for a, b in src)
    body = f'<div class="box tight">{rows}</div>'   # v10: card height (sources card only)
    _TEXT.append((POS['sources'], 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(POS['sources'], 'How this was made', hl, body)


def main():
    card1(); card2(); card3(); card4(); card5(); card6(); card7(); card8(); card_nv(); card9()
    with open(OUT / 'cards_text.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['card', 'kind', 'text'])
        for c, kd, t in _TEXT:
            w.writerow([c, kd, html.unescape(re.sub(r'\s+', ' ', t)).strip()])
    with open(OUT / 'timeline_placed.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t'); w.writerow(['x', 'y', 'r', 'kind', 'ref', 'lane', 'lane_top', 'lane_bottom']); w.writerows([(f'{a:.2f}', f'{b:.2f}', f'{c:.2f}', d, e, l, *LANES_OUT[l]) for a, b, c, d, e, l in PLACED])
    with open(OUT / 'timeline_marks.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['kind', 'lane', 'date', 'usd', 'ref'], delimiter='\t'); w.writeheader(); w.writerows(MARKS)
    jobs = [{'html': str(OUT / f'china-{i}.html'), 'png': str(OUT / f'china-{i}.png'), 'width': 430, 'height': None, 'scale': 3} for i in range(1, N + 1)]
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1))
    print('built', N, 'cards to', OUT, 'built', BUILT, 'reports cover through', _th)


if __name__ == '__main__':
    main()
