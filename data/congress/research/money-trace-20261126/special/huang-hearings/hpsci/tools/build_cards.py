"""Build the hpsci pair card set (Crawford, chair; Himes, ranking member; House Intelligence) as HTML from tables/ only.
Run: python3 -I tools/build_cards.py  -> build/hpsci-<n>.html, build/cards_text.tsv, build/facts.tsv, build/marks.tsv, build/jobs.json,
tables/pair_summary.tsv. PNG capture: <owner's machine>/python <congress>/scripts/alt_member_dossier_x_capture.py build/jobs.json
Style: tools/card_style.css (the project card style, copied; the shared builder is not imported or edited)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, html, math, re, json
from datetime import date, timedelta
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

HERE = Path(__file__).resolve().parents[1]
T, OUT = HERE / 'tables', HERE / 'build'
OUT.mkdir(exist_ok=True)
CSS = (HERE / 'tools/card_style.css').read_text()
ACC, ACCD, INK, MUT, MUT2, RULE, NAVY, GREY = '#C96442', '#9A3E20', '#141413', '#4A4843', '#77736A', '#E1DCD0', '#3D4F6B', '#9C978C'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
BUILT = 'Nov. 30, 2026'
VER = 'Independently audited; v6'
N = 7
PG = {'lead': 1, 'who': 2, 'same': 3, 'bills': 4, 'axis': 5, 'words': 6, 'src': 7}   # v6 (audit-r2 ruling): who gave moved up to card 2
csv.field_size_limit(10 ** 9)
EXTRA = """
.q{font-size:12px;line-height:1.45;padding:7px 0 7px 11px;border-left:2.5px solid #E1DCD0;margin-top:9px}
.q.c{border-left-color:#9A3E20}.q.a{border-left-color:#3D4F6B}
.q .w{display:block;font-size:9.6px;color:#77736A;margin-top:3px;line-height:1.35}
.q .who{display:block;font-size:9px;letter-spacing:0.9px;text-transform:uppercase;font-weight:700;color:#4A4843;margin-bottom:3px}
.lgd{display:flex;flex-wrap:wrap;gap:3px 11px;font-size:9.6px;color:#4A4843;margin:6px 13px 0;line-height:1.35}
.lgd span{display:inline-flex;align-items:center;gap:4px}
.cb{display:grid;grid-template-columns:150px 1fr 52px;gap:0 7px;align-items:center;font-size:10.8px;line-height:1.25;padding:2.6px 0}
.cb .n{font-weight:500;white-space:nowrap}
.cb.k .n{font-weight:700}
.cb .t{font-size:7.6px;letter-spacing:0.6px;font-weight:700;text-transform:uppercase;border:1px solid #9A3E20;color:#9A3E20;border-radius:3px;padding:0.5px 3px;margin-left:4px;vertical-align:1px}
.cb .b{height:9px;background:#EEEBE2;border-radius:2px;overflow:hidden}
.cb .b i{display:block;height:100%;background:#B9B3A6;border-radius:2px}
.cb.k .b i{background:#C96442}
.cb .v{text-align:right;font-weight:600}
.cb.k .v{font-weight:700;color:#9A3E20}
.dl{display:grid;grid-template-columns:16px 74px 1fr;gap:0 6px;align-items:baseline;font-size:10.6px;line-height:1.36;padding:3px 0;border-top:1px solid #EEEBE2}
.dl .d{font-weight:700;color:#4A4843;font-size:10px}
.gv{display:grid;grid-template-columns:1fr 62px;gap:0 8px;padding:6px 0;border-top:1px solid #EEEBE2;align-items:baseline}
.gv .g{font-size:12.2px;font-weight:600;line-height:1.3}
.gv .g i{display:block;font-style:normal;font-weight:400;color:#4A4843;font-size:10.4px;margin-top:1px}
.gv .a{text-align:right;font-size:12.6px;font-weight:700}
.gv.top .g,.gv.top .a{color:#9A3E20}
.gv.z .g,.gv.z .a{color:#77736A;font-weight:500}
.src{font-size:10.4px;line-height:1.45;color:#4A4843;padding:6px 0;border-top:1px solid #EEEBE2}.src:first-child{border-top:0;padding-top:0}.src b{color:#141413}
.mini{font-size:9px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#77736A;margin:10px 0 3px}
"""


# ---------------- helpers
def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


def usd(v):
    return f'${v:,.0f}'


def pct0(x):
    return f'{int((Decimal(str(100 * x))).quantize(Decimal(1), rounding=ROUND_HALF_UP))}%'


def D(s):
    return date.fromisoformat(s)


def md(s, year=True):
    d = D(s) if isinstance(s, str) else s
    return f'{MON[d.month - 1]} {d.day}, {d.year}' if year else f'{MON[d.month - 1]} {d.day}'


def esc(s):
    return html.escape(s, quote=False)


def page(i, kicker, head, body, foot=None):
    foot = foot or ('<b>A person’s gift is that person’s own money; employer and occupation as filed. A record shows dates, not a motive.</b><br>'
                    f'Sources: the committees’ own FEC reports (on file Nov. 26, 2026); Senate lobbying filings; committee releases. {VER}. Built {BUILT}.')
    h = f'<div class="ph"><div class="k">{esc(kicker)}</div><h2>{esc(head)}</h2></div>' if head else ''
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
            f'<div class="mast"><span>House Intelligence · Anthropic &amp; Congress</span><span class="pg">{i} / {N}</span></div>'
            f'{h}{body}<div class="foot">{foot}</div></body></html>')


def mark(kind, x, y, r, col):
    if kind == 'circle':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" fill-opacity="0.92" stroke="#fff" stroke-width="0.8"/>'
    if kind == 'ring':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" fill-opacity="0.7" stroke="{col}" stroke-width="1.6"/>'
    if kind == 'bull':
        return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" fill-opacity="0.92" stroke="#fff" stroke-width="0.8"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(1.2, r * 0.38):.1f}" fill="#fff"/>')
    if kind == 'square':
        return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{col}"/>'
    if kind == 'diamond':
        return f'<path d="M{x:.1f},{y - r * 1.25:.1f} L{x + r * 1.25:.1f},{y:.1f} L{x:.1f},{y + r * 1.25:.1f} L{x - r * 1.25:.1f},{y:.1f} Z" fill="{col}"/>'
    if kind == 'tri':
        return f'<path d="M{x:.1f},{y - r:.1f} L{x + r:.1f},{y + r * 0.85:.1f} L{x - r:.1f},{y + r * 0.85:.1f} Z" fill="{col}"/>'
    if kind == 'down':
        return f'<path d="M{x:.1f},{y + r:.1f} L{x + r:.1f},{y - r * 0.85:.1f} L{x - r:.1f},{y - r * 0.85:.1f} Z" fill="{col}"/>'
    if kind == 'plus':
        return (f'<path d="M{x - r:.1f},{y:.1f} H{x + r:.1f} M{x:.1f},{y - r:.1f} V{y + r:.1f}" stroke="{col}" stroke-width="2.2"/>')
    if kind == 'doc':
        return (f'<rect x="{x - r * 0.75:.1f}" y="{y - r:.1f}" width="{1.5 * r:.1f}" height="{2 * r:.1f}" fill="#fff" stroke="{col}" stroke-width="1.3"/>'
                f'<path d="M{x - r * 0.4:.1f},{y - r * 0.35:.1f} H{x + r * 0.4:.1f} M{x - r * 0.4:.1f},{y + r * 0.2:.1f} H{x + r * 0.4:.1f}" stroke="{col}" stroke-width="0.9"/>')
    if kind == 'star':
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r * 1.2 if k % 2 == 0 else r * 0.5
            pts.append(f'{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}')
        return f'<polygon points="{" ".join(pts)}" fill="{col}"/>'
    if kind == 'flag':
        return f'<path d="M{x:.1f},{y + r:.1f} L{x:.1f},{y - r:.1f} L{x + r * 1.3:.1f},{y - r * 0.5:.1f} L{x:.1f},{y:.1f}" fill="{col}" stroke="{col}" stroke-width="1"/>'
    raise ValueError(kind)


def icon(kind, col, r=4.2):
    return f'<svg width="13" height="13" viewBox="0 0 13 13" style="display:inline-block;vertical-align:-2px">{mark(kind, 6.5, 6.5, r, col)}</svg>'


# ---------------- data
G = rd('gifts.tsv')
EMP = {(r['fec_file'], r['fec_tran']): r['employer_as_filed'] for r in rd('gifts_employer_as_filed.tsv')}
OTH = rd('other_money.tsv')
NC = rd('not_counted.tsv')
JFC = rd('jfc.tsv')
RK = {r['member']: r for r in rd('ranks.tsv')}
COM = rd('committee_members.tsv')
HC = rd('house_counted.tsv')[0]
BL = rd('bills.tsv')
REPS = rd('reports.tsv')
SUB = rd('subject_bills.tsv')
CEN = rd('ld2_census.tsv')
Q = {r['qid']: r for r in rd('quotes.tsv')}
PM = rd('posts_matched.tsv')
PS = {r['member']: r for r in rd('posts_span.tsv')}
HBR = rd('himes_bills_vs_reports.tsv')
NVF = {r['bill']: r for r in rd('nvidia_filings_vs_reports.tsv')}
LOBB = rd('lobbyist_basis.tsv')
MEMO = rd('himes_memo_lines.tsv')
PPL = {r['name']: r for r in rd('people_named.tsv')}
assert all(r['found'] == 'yes' for r in PPL.values()), 'a title is not on its page'
assert all(r['found_word_for_word'] == 'yes' for r in Q.values()), 'a quotation is not word for word in its source'
NAME = {'crawford': 'Crawford', 'himes': 'Himes'}

F = {}
for k in ('crawford', 'himes'):
    gs = [g for g in G if g['member'] == k]
    F[f'{k}_usd'] = sum(float(g['usd']) for g in gs)
    F[f'{k}_gifts'] = len(gs)
    F[f'{k}_people'] = len({g['giver_as_filed'] for g in gs})
    for dest in ('campaign', 'joint', 'leadership'):
        F[f'{k}_{dest}'] = sum(float(g['usd']) for g in gs if g['to'] == dest)
    F[f'{k}_rank_text'] = RK[k]['printed_rank_text']
    F[f'{k}_first'] = min(g['date'] for g in gs)
    F[f'{k}_last'] = max(g['date'] for g in gs)
    F[f'{k}_largest'] = max(float(g['usd']) for g in gs)
    assert abs(F[f'{k}_usd'] - float(RK[k]['counted'])) < 0.005
F['pair_usd'] = F['crawford_usd'] + F['himes_usd']
F['pair_people'] = len({g['giver_as_filed'] for g in G})
F['pair_gifts'] = len(G)
voting = [c for c in COM if c['key']]
voting.sort(key=lambda c: (-float(c['counted']), c['name_as_listed']))
F['com_n'] = len(voting)
F['com_any'] = sum(1 for c in voting if float(c['counted']) > 0)
F['com_zero'] = F['com_n'] - F['com_any']
def com_rank(k):
    v = float(next(c['counted'] for c in voting if c['key'] == k))
    return 1 + sum(1 for c in voting if float(c['counted']) > v)
F['crawford_com_rank'] = com_rank('crawford')
F['himes_com_rank'] = com_rank('himes')
F['delegates'] = [c['name_as_listed'] for c in COM if not c['key']]
F['house_n'] = int(HC['n_house'])
F['house_any'] = int(HC['n_with_any'])
# window: the summer and autumn run of gifts
W0, W1 = '2026-07-01', '2026-10-31'
win = [g for g in G if W0 <= g['date'] <= W1]
F['win_usd'] = sum(float(g['usd']) for g in win)
F['win_first'] = min(g['date'] for g in win)
F['win_last'] = max(g['date'] for g in win)
F['win_share'] = F['win_usd'] / F['pair_usd']
F['first_letter'] = Q['D3']['date']                       # released Nov. 5 (letter dated Nov. 4)
F['days_last_gift_to_letter'] = (D(F['first_letter']) - D(F['win_last'])).days
# Lofgren
lof = [g for g in G if g['giver_as_filed'].startswith('LOFGREN')]
F['lof_usd'] = sum(float(g['usd']) for g in lof)
F['lof_gifts'] = len(lof)
F['lof_days'] = len({g['date'] for g in lof})
F['lof_share'] = F['lof_usd'] / F['pair_usd']
F['jfc_passed_on'] = sum(float(r['reported_to_own_committees']) for r in JFC)
# bills
cb = [b for b in BL if b['member'] == 'crawford']
F['c_bills'] = len(cb)
uu = set()
for b in cb:
    uu |= set(b['report_uuids'].split())
F['c_reports'] = len(uu)
F['c_reports_inhouse'] = sum(1 for r in REPS if r['uuid'] in uu and r['in_house'] == '1')
F['c_reports_outside'] = F['c_reports'] - F['c_reports_inhouse']
F['h_bills_named'] = sum(1 for b in BL if b['member'] == 'himes')
F['reports_through'] = max(r['posted'] for r in REPS)
F['census_n'] = len(CEN)
F['census_ld2'] = sum(1 for r in CEN if r['form'] == 'LD-2'); F['census_ld1'] = sum(1 for r in CEN if r['form'] == 'LD-1'); F['census_amd'] = sum(1 for r in CEN if r['amends'] == 'yes')   # v5: filings = reports + registrations
F['census_9624'] = sum(1 for r in CEN if r['names_hr9624'] == 'yes')
F['census_4615'] = sum(1 for r in CEN if r['names_s4615'] == 'yes')
F['census_2683'] = sum(1 for r in CEN if r['names_hr2683_or_remote_access'] == 'yes')
F['census_6875_control'] = sum(1 for r in CEN if r['names_hr6875_control'] == 'yes')
ALL3 = ['AI OVERWATCH Act', 'Chip Security Act', 'MATCH Act']
F['same_bills'] = sum(1 for b in ALL3 if b in Q['C2']['quote'] and b in Q['A1']['quote'])
F['days_c2_a1'] = (D(Q['A1']['date']) - D(Q['C2']['date'])).days
for k in ('crawford', 'himes'):
    F[f'{k}_posts'] = int(PS[k]['rows'])
    F[f'{k}_posts_hit'] = sum(1 for p in PM if p['member'] == k)
    F[f'{k}_posts_hit_own'] = sum(1 for p in PM if p['member'] == k and p['is_repost'] == 'no')
F['posts_first'] = min(r['first'] for r in PS.values())
F['posts_last'] = max(r['last'] for r in PS.values())
CARD_TEXT, MARKS = [], []


def rank_short(k):
    t = F[f'{k}_rank_text']
    return t.replace(' of all 433 House members', '')


# ---------------- card 1: lead
def card1():
    mx = max(float(c['counted']) for c in voting)
    bars = []
    for c in voting:
        v = float(c['counted'])
        if v <= 0:
            continue
        k = c['key']
        tag = {'crawford': 'Chair', 'himes': 'Ranking'}.get(k, '')
        nm = c['name_as_listed'].replace('"', '').replace('Eric A. Rick Crawford', 'Rick Crawford').replace('James A. Himes', 'Jim Himes')
        side = 'R' if c['side'] == 'majority' else 'D'
        bars.append(f'<div class="cb{" k" if tag else ""}"><span class="n">{esc(nm)} <span style="color:#77736A;font-weight:400">{side}</span>'
                    f'{f"<span class=t>{tag}</span>" if tag else ""}</span><span class="b"><i style="width:{100 * v / mx:.1f}%"></i></span><span class="v">{usd(v)}</span></div>')
    dele = '; '.join(F['delegates'])
    body = (f'<div class="who"><div class="name">Rick Crawford &amp; Jim Himes</div>'
            f'<div class="role">Chair (R-Ark.) and ranking member (senior Democrat; D-Conn.), House Permanent Select Committee on Intelligence</div></div>'
            f'<div class="hero"><div class="n">{usd(F["pair_usd"])}</div>'
            f'<div class="l">from {F["pair_people"]} <em>Anthropic employees</em> to the committee’s two leaders</div>'
            f'<div class="s">Crawford {usd(F["crawford_usd"])} from {F["crawford_people"]} people, {rank_short("crawford")} of all {F["house_n"]} House members · '
            f'Himes {usd(F["himes_usd"])} from {F["himes_people"]} people, {rank_short("himes")}</div></div>'
            f'<div class="box"><div class="sec">The committee’s {F["com_n"]} voting members, by gifts from Anthropic employees</div>'
            f'{"".join(bars)}<div class="note" style="margin-top:5px">The chair got the most of any member; the ranking member, the {ordinal(F["himes_com_rank"])} most. '
            f'The other {F["com_zero"]} got none. Not shown: the delegate ({esc(dele)}).</div></div>'
            '<ul class="pts">'
            f'<li><b>Where it went.</b> Crawford: {usd(F["crawford_campaign"])} to his campaign; {usd(F["crawford_joint"])} to his joint fundraising committee, Crawford Victory Committee, '
            f'which has reported passing {"none of it" if F["jfc_passed_on"] == 0 else usd(F["jfc_passed_on"])} on to his committees (latest report, to Oct. 14, 2026). '
            f'Himes: {usd(F["himes_campaign"])} to his campaign; {usd(F["himes_leadership"])} to his leadership PAC, BEEPAC (a member’s committee for giving to other candidates).</li>'
            f'<li><b>Not in these totals.</b> Anthropic’s PAC gave Crawford {usd(oth("crawford", "AnthroPAC"))} and Himes {usd(oth("himes", "AnthroPAC"))}. '
            f'A lobbyist named for Anthropic on Navigators Global’s filings gave Crawford’s leadership PAC {usd(float(lob()["usd"]))}.</li>'
            f'<li><b>Dec. 1.</b> On Nov. 12 Crawford and two other chairmen, Brian Mast (Foreign Affairs) and John Moolenaar (Select Committee on the CCP), '
            f'asked Huang to “appear for a closed-door, transcribed interview on December 1, 2026,” or face a subpoena; on Nov. 17 they said he would.</li></ul>')
    foot = ('<b>A person’s gift is that person’s own money. A record shows dates, not a motive.</b><br>'
            f'Sources: the committees’ own FEC reports (on file Nov. 26, 2026); LD-203 filing; committee rosters (congress-legislators, saved Nov. 29, 2026); '
            f'the chairmen’s letter of Nov. 12 and release of Nov. 17. {VER}. Built {BUILT}.')
    head = f'{usd(F["pair_usd"])} from {F["pair_people"]} Anthropic employees to the committee’s two leaders'
    return page(PG['lead'], '', '', body, foot), head


def ordinal(n):
    return {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth'}[n]


def oth(k, ch):
    return sum(float(r['usd']) for r in OTH if r['member'] == k and r['channel'].startswith(ch))


def lob():
    return next(r for r in OTH if r['channel'].startswith('lobbyist'))


# ---------------- card 2: the same three bills
def card2():
    ACT = rd('hr9624_actions.tsv')
    A9 = {'intro': next(r['date'] for r in ACT if r['action'] == 'Introduced in House'),
          'vote': next(r['date'] for r in ACT if 'by Voice Vote' in r['action']),
          'rep': next(r['date'] for r in ACT if r['action'].startswith('Reported'))}
    bl = {b['family']: b for b in BL if b['member'] == 'crawford'}
    three = '; '.join(f'{b["bill"]}, {fam}, {"original cosponsor" if b["original_cosponsor"] == "True" else "cosponsor"} {md(b["role_date"])}'
                      for fam in ['AI OVERWATCH Act', 'Chip Security Act', 'MATCH Act'] for b in [bl[fam]])   # v6: one bills table in the set (card 4); here the roles only
    n_ch = sum(1 for b in ALL3 + ['Remote Access Security Act'] if b in Q['C2']['quote'])
    head = (f'{"Ten" if F["days_c2_a1"] == 10 else F["days_c2_a1"]} days apart, Crawford and two other chairmen, then Anthropic, urged Congress to pass '
            f'chip-export bills; Anthropic named {"three" if F["same_bills"] == 3 else F["same_bills"]} of the {"four" if n_ch == 4 else n_ch} bills the chairmen listed')   # v6 (audit-r2)
    body = (f'<div class="q c"><span class="who">{md(Q["C2"]["date"])} · {esc(Q["C2"]["venue"])}</span>“{esc(Q["C2"]["quote"])}”</div>'
            f'<div class="q a"><span class="who">{md(Q["A1"]["date"])} · Sarah Heck of Anthropic, on X</span>“{esc(Q["A1"]["quote"])}”</div>'
            f'<div class="box"><div class="det">Crawford cosponsors all {"three" if F["same_bills"] == 3 else F["same_bills"]}: {esc(three)}. '
            f'Card {PG["bills"]} has the lobbying reports that name them. Himes cosponsors none of the three. '
            f'The chairmen’s fourth, the Remote Access Security Act (H.R. 2683): Crawford is not a cosponsor, '
            f'and {"none" if F["census_2683"] == 0 else F["census_2683"]} of the {F["census_n"]} filings for Anthropic on file name it.</div></div>'
            f'<div class="note">Anthropic and Nvidia are partners: on {md(Q["A2"]["date"])}, Anthropic announced “a deep technology partnership” with Nvidia, whose chief executive gives the Dec. 1 interview. '
            f'On Heck: an April 2026 conference agenda in a House travel filing prints her as “{esc(Q["T1"]["quote"])}”; an Atlantic Council roster of Nov. 2025 prints “{esc(Q["T2"]["quote"])}”.</div>'
            '<div class="box"><div class="sec">The committee’s own bill</div>'   # v6: moved from card 4 (height); the bill the chairman himself introduced
            f'<div class="det">Crawford introduced H.R. 9624, the House intelligence authorization for 2027 ({md(A9["intro"], False)}; approved by the committee by voice vote {md(A9["vote"], False)}; reported {md(A9["rep"])}). '   # v5 (X09)
            f'Anthropic’s April–June 2026 report names the Senate’s (S. 4615) for “provisions related to Artificial Intelligence”; '
            f'{"none" if F["census_9624"] == 0 else F["census_9624"]} of the {F["census_n"]} filings for Anthropic on file names H.R. 9624.</div></div>'
            '<div class="note"><b>A lobbying report names a bill, not a position.</b></div>')
    foot = ('<b>A record shows dates, not a motive.</b><br>Sources: Foreign Affairs Committee release, Nov. 12, 2026; Sarah Heck on X, Nov. 22, 2026 (saved page; X embed for author and date); '
            f'Senate lobbying filings (LD-2); bill status files (govinfo). {VER}. Built {BUILT}.')
    return page(PG['same'], 'The same bills', head, body, foot), head


# ---------------- card 3: the bills table
def card3():
    rows = ''
    for b in [x for x in BL if x['member'] == 'crawford']:
        role = ('Original cosponsor' if b['original_cosponsor'] == 'True' else 'Cosponsor') + ' ' + md(b['role_date'])
        q = b['quarters'].replace('–', '–')
        q0, q1 = q.split('–')[0], q.split('–')[-1]
        q = q0 if q0 == q1 else (f'{q0}–{q1[5:]}' if q0[:4] == q1[:4] else f'{q0}–{q1}')   # v4: "2026 Q2–Q3"
        rows += (f'<tr><td><span class="bn">{esc(b["bill"])}</span> {esc(b["family"])}'
                 f'<span class="nm">{esc(b["plain"])}</span><span class="hw">{role} · {b["in_house"]} in-house, {b["outside"]} by firms · {q}</span></td>'
                 f'<td class="a">{b["anthropic_reports_either"]}</td><td class="nv">{b["nvidia_reports_either"]}</td></tr>')
    rows += (f'<tr class="tot"><td>Reports naming any, each once ({F["c_reports_inhouse"]} in-house, {F["c_reports_outside"]} by firms); none names all four</td>'
             f'<td class="a">{F["c_reports"]}</td><td></td></tr>')
    UN = rd('bill_reports_no_number.tsv')
    ua = [r for r in UN if r['side'] == 'anthropic']; un_ = [r for r in UN if r['side'] == 'nvidia']
    nw = {1: 'one', 2: 'two', 3: 'three'}
    hw = {r['how_named'].split(' (')[0] for r in ua}
    nv34 = NVF['H.R. 3447']
    unnum = (f'<div class="note">Counted: reports naming the bill or its Senate companion by number, through {md(F["reports_through"])}; “in-house” is Anthropic’s own. '
             f'Nvidia: each report once, latest version (H.R. 3447: {nv34["filings_any_version"]} filings with amendments). '
             f'Not counted: {nw.get(len(ua), len(ua))} more Anthropic reports name the GAIN AI Act without its number ({F["c_reports"] + len(ua)} Anthropic reports with them), '
             f'{"one by name, one as Senate amendment 3505" if hw == {"name", "Senate amendment"} else "by name or as a Senate amendment"}; '
             f'{nw.get(len(un_), len(un_))} more Nvidia reports name that amendment, which Anthropic’s report lists as the GAIN AI Act.</div>')   # v6 (audit-r2: footnote rewritten; amendments stated)
    oc = [s for s in SUB if s['member'] == 'crawford' and s['named_own'] == 'no' and s['named_companion'] == 'no']
    oh = [s for s in SUB if s['member'] == 'himes' and s['named_own'] == 'no' and s['named_companion'] == 'no']
    def lst(xs):
        out = []
        for s in xs:
            out.append(f'{esc(s["bill"])} ({esc(s["short_title"])}, {md(s["date"])}{"" if s["subject"] == "AI" else "; its summary mentions AI"})')   # v6: short title from the status file
        return '; '.join(out)
    nw2 = {3: 'three', 4: 'four'}
    on_list = sum(1 for b in BL if b['member'] == 'crawford' and b['family'] in Q['C2']['quote'])
    h_named = sum(1 for r in HBR if int(r['anthropic_filings_naming_own_number']) or int(r['anthropic_filings_naming_a_related_bill']) or r['title_matched_bills_named'])
    assert h_named == 0 and F['h_bills_named'] == 0
    head = (f'Crawford cosponsors {nw2.get(F["c_bills"], F["c_bills"])} chip-export bills, {nw2.get(on_list, on_list)} on the chairmen’s list; Anthropic’s lobbying reports name '
            f'each, {F["c_reports"]} reports in all; Himes sponsors or cosponsors no bill these reports name')   # v6 (audit-r2): the two "fours" told apart
    body = ('<div class="box"><table><thead><tr><th>Crawford’s chip-export bills</th><th>Anthropic reports</th><th>Nvidia reports</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>{unnum}</div>'
            '<div class="box"><div class="sec">Their AI bills no report names (date of role)</div>'
            f'<div class="det"><b>Crawford:</b> {lst(oc)}.</div><div class="det"><b>Himes:</b> {lst(oh)}. None of his {len(HBR)} bills (through {md(max(r["date"] for r in HBR))}) is named '
            f'in the {F["census_ld2"]} reports, by number, related bill or title.</div></div>')
    foot = ('<b>A lobbying report names a bill, not a position. A record shows dates, not a motive.</b><br>'
            f'Sources: Senate lobbying filings (LD-2), on file through {md(F["reports_through"])}; bill status files and bill text (govinfo). {VER}. Built {BUILT}.')
    return page(PG['bills'], 'The business before them', head, body, foot), head


# ---------------- card 4: dot timeline, both members on one axis
def card4():
    d0, d1 = date(2025, 5, 1), date(2026, 12, 15)
    Wd, L, R = 404, 62, 12
    pw = Wd - L - R
    X = lambda d: L + pw * ((D(d) if isinstance(d, str) else d) - d0).days / (d1 - d0).days
    y_tot0, y_tot1 = 26, 96          # running totals band
    lanes = {'cg': 122, 'hg': 170, 'ca': 214, 'ha': 240, 'an': 268, 'ev': 294}
    svg = [f'<svg width="{Wd}" height="328" viewBox="0 0 {Wd} 328" font-family="Inter" font-size="8.6">']
    # window shading
    xa, xb = X(F['win_first']), X(F['win_last'])
    svg.append(f'<rect x="{xa:.1f}" y="{y_tot0 - 12}" width="{xb - xa:.1f}" height="{lanes["hg"] + 22 - y_tot0 + 12}" fill="#F8ECE6" opacity="0.8"/>')
    # months grid
    m = date(2025, 5, 1)
    while m <= d1:
        x = X(m)
        if m.month in (1, 4, 7, 10):
            svg.append(f'<line x1="{x:.1f}" y1="{y_tot0 - 4}" x2="{x:.1f}" y2="304" stroke="#EEEBE2" stroke-width="0.8"/>')
            lab = str(m.year) if m.month == 1 else MON[m.month - 1].rstrip('.')
            svg.append(f'<text x="{x:.1f}" y="317" text-anchor="middle" fill="{MUT}" font-weight="{700 if m.month == 1 else 400}">{lab}</text>')
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    # v6 (audit-r2): the band label drawn after the grid, with a halo, so no grid line crosses it
    svg.append(f'<text x="{xa - 4:.1f}" y="{y_tot1 + 13}" text-anchor="end" font-weight="700" fill="{ACCD}" stroke="#FFFFFF" stroke-width="3" paint-order="stroke">{usd(F["win_usd"])} shaded</text>')
    # running totals
    top = max(F['crawford_usd'], F['himes_usd'])
    Y = lambda v: y_tot1 - (y_tot1 - y_tot0) * v / top
    svg.append(f'<line x1="{L}" y1="{y_tot1}" x2="{Wd - R}" y2="{y_tot1}" stroke="{RULE}"/>')
    for k, dash in (('crawford', ''), ('himes', ' stroke-dasharray="4 2.5"')):
        gs = sorted([g for g in G if g['member'] == k], key=lambda g: g['date'])
        pts, run, x_prev = [f'{L},{Y(0):.1f}'], 0.0, L
        for g in gs:
            x = X(g['date'])
            pts.append(f'{x:.1f},{Y(run):.1f}')
            run += float(g['usd'])
            pts.append(f'{x:.1f},{Y(run):.1f}')
        pts.append(f'{X(date(2026, 11, 29)):.1f},{Y(run):.1f}')
        col = ACC if k == 'crawford' else NAVY
        svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="1.8"{dash}/>')
        yy = y_tot0 + (2 if k == 'crawford' else 15)
        svg.append(f'<line x1="{L + 4}" y1="{yy - 3}" x2="{L + 20}" y2="{yy - 3}" stroke="{col}" stroke-width="1.8"{dash}/>')
        svg.append(f'<text x="{L + 24}" y="{yy}" font-weight="700" fill="{col}">{NAME[k]} {usd(run)}</text>')
    svg.append(f'<text x="{L - 4}" y="{y_tot0 + 3}" text-anchor="end" fill="{MUT}">running</text><text x="{L - 4}" y="{y_tot0 + 13}" text-anchor="end" fill="{MUT}">totals</text>')
    # lanes
    lab = {'cg': 'Crawford', 'hg': 'Himes', 'ca': 'Crawford', 'ha': 'Himes', 'an': 'Anthropic', 'ev': 'Dates'}
    sub = {'cg': 'gifts', 'hg': 'gifts', 'ca': 'acts', 'ha': 'acts', 'an': '', 'ev': ''}
    for ln, y in lanes.items():
        svg.append(f'<line x1="{L}" y1="{y}" x2="{Wd - R}" y2="{y}" stroke="#EEEBE2" stroke-width="0.8"/>')
        svg.append(f'<text x="{L - 6}" y="{y + (0 if sub[ln] else 3)}" text-anchor="end" font-weight="700" fill="{INK}">{lab[ln]}</text>')
        if sub[ln]:
            svg.append(f'<text x="{L - 6}" y="{y + 9}" text-anchor="end" fill="{MUT}">{sub[ln]}</text>')
    svg.append(f'<line x1="{L}" y1="{lanes["ca"] - 16}" x2="{Wd - R}" y2="{lanes["ca"] - 16}" stroke="{RULE}" stroke-width="1"/>')
    # gift dots (radius by sqrt of dollars); stack same-day gifts
    rmax = 11
    seen = {}
    for g in G:
        k = g['member']
        y0 = lanes['cg' if k == 'crawford' else 'hg']
        n = seen.get((k, g['date'][:7]), 0)          # gifts in the same month are stacked so that each stays visible
        seen[(k, g['date'][:7])] = n + 1
        r = max(2.6, rmax * math.sqrt(float(g['usd']) / 35000))
        x = X(g['date'])                              # v3 layout fix: no sideways shift; same-month gifts stacked vertically
        y0 = y0 + ([0, -8, 8, -16, 16, -24][n] if g['to'] != 'joint' else [0, -16, 16][n])
        col = ACC if k == 'crawford' else NAVY
        kind = {'campaign': 'circle', 'joint': 'ring', 'leadership': 'bull'}[g['to']]
        svg.append(mark(kind, x, y0, r, col))
        MARKS.append(['gift', k, g['date'], g['usd'], kind, f'gifts.tsv {g["fec_file"]} {g["fec_tran"]}', f'{(x - X(g["date"])) * (d1 - d0).days / pw:.2f}'])
    for o in OTH:
        k = o['member']
        y0 = lanes['cg' if k == 'crawford' else 'hg']
        kind = 'square' if o['channel'].startswith('AnthroPAC') else 'diamond'
        svg.append(mark(kind, X(o['date']), y0, 3.4, INK))
        MARKS.append(['other money', k, o['date'], o['usd'], kind, f'other_money.tsv {o["record"]}', '0.00'])
    # landmarks
    LM = []
    for b in BL:
        LM.append(('ca', b['role_date'], 'tri', ACCD, f'cosponsors {b["bill"]}', f'bills.tsv {b["bill"]}'))
    LM += [('ca', '2026-07-09', 'tri', ACCD, 'introduces H.R. 9624', 'pages/bill-119hr9624-rh.html')]   # v6 (audit-r2): the Nov. 18 "reported" triangle dropped (neither cosponsored nor introduced)
    for qid in ('C1', 'C2', 'C3', 'C4', 'C5'):
        LM.append(('ca', Q[qid]['date'], 'plus', ACCD, Q[qid]['venue'], f'quotes.tsv {qid}'))
    LM.append(('ca', Q['D3']['date'], 'plus', ACCD, 'the three chairmen’s first joint letter to Huang (dated Nov. 4, released Nov. 5)', 'quotes.tsv D3'))   # v5 (X02): at the letter’s date
    for qid in ('H1', 'H2', 'H3', 'H4', 'H5', 'J1'):
        LM.append(('ha', Q[qid]['date'], 'plus', NAVY, Q[qid]['venue'], f'quotes.tsv {qid}'))
    for r in REPS:
        LM.append(('an', r['posted'], 'doc', MUT, f'lobbying report naming his bills ({r["registrant"].title()})', f'reports.tsv {r["uuid"]}'))
    LM.append(('an', Q['A2']['date'], 'star', MUT, 'partnership with Nvidia announced', 'quotes.tsv A2'))
    LM.append(('an', Q['A1']['date'], 'star', MUT, 'Heck urges passage of the three bills', 'quotes.tsv A1'))
    LM.append(('ev', '2026-11-03', 'flag', INK, 'Election Day', 'general election, Nov. 3, 2026'))
    LM.append(('ev', '2026-12-01', 'down', INK, 'Huang’s transcribed interview', 'quotes.tsv D1'))
    cnt = {}
    NOV0, NOV1 = '2026-11-01', '2026-11-30'
    for ln, d, kind, col, what, src in sorted(LM, key=lambda x: x[1]):
        n = cnt.get((ln, d[:7] if NOV0 <= d <= NOV1 and ln in ('ca', 'ha') else d), 0)
        cnt[(ln, d[:7] if NOV0 <= d <= NOV1 and ln in ('ca', 'ha') else d)] = n + 1
        svg.append(mark(kind, X(d), lanes[ln] - 2 + [0, -6, 6, -12][n % 4] if not (NOV0 <= d <= NOV1 and ln in ('ca', 'ha')) else lanes[ln] - 2 + [0, -7, 7][n % 3], 4.0 if not (NOV0 <= d <= NOV1 and ln in ('ca', 'ha')) else 3.2, col))   # v6: November marks spread vertically
        MARKS.append(['landmark', ln, d, '', kind, src, '0.00'])
    for ln in ('ca', 'ha'):   # v6 (audit-r2): the November cluster labelled with its count and dates
        ds = sorted(d for l2, d, *_ in LM if l2 == ln and NOV0 <= d <= NOV1)
        if ds:
            x0 = X(ds[0])
            svg.append(f'<text x="{x0 - 7:.1f}" y="{lanes[ln] + (13 if ln == "ca" else 1):.1f}" text-anchor="end" font-weight="600" fill="{ACCD if ln == "ca" else NAVY}" stroke="#FFFFFF" stroke-width="3" paint-order="stroke" '
                       f'data-cluster="{ln} {len(ds)}">{len(ds)} in {md(ds[0], False)}–{D(ds[-1]).day}</text>')
    # labels (four, with guides)
    labels = [(Q['H2']['date'], lanes['ha'], 'May 12: Himes on Anthropic', 'left'), (Q['D3']['date'], lanes['ca'], f'First joint letter, {md(Q["D3"]["date"], False)} (released Nov. 5)', 'top'),
              (Q['A1']['date'], lanes['an'], 'Heck, Nov. 22', 'below'), ('2026-12-01', lanes['ev'], 'Interview, Dec. 1', 'below')]
    for d, y, t, pos in labels:
        x = X(d)
        if pos == 'top':
            svg.append(f'<line x1="{x:.1f}" y1="{y - 6}" x2="{x:.1f}" y2="{y_tot0 - 2}" stroke="{INK}" stroke-width="0.6" stroke-dasharray="2 2"/>')
            svg.append(f'<text x="{x + 3:.1f}" y="{y_tot0 - 4}" text-anchor="end" font-weight="600" fill="{INK}">{t}</text>')
        elif pos == 'left':   # v2 (audit A22): the label ends at its own mark
            svg.append(f'<text x="{x - 7:.1f}" y="{y + 3:.1f}" text-anchor="end" font-weight="600" fill="{INK}" data-mark-x="{x:.1f}">{t}</text>')
        else:
            anchor = 'end' if x > Wd - 90 else 'start'
            svg.append(f'<text x="{x + (-4 if anchor == "end" else 4):.1f}" y="{y + 12}" text-anchor="{anchor}" font-weight="600" fill="{INK}">{t}</text>')
    svg.append('</svg>')
    lg = ('<div class="lgd">'
          f'<span>{icon("circle", ACC)} gift to his campaign</span><span>{icon("ring", ACC)} to his joint fundraising committee</span>'
          f'<span>{icon("bull", NAVY)} to his leadership PAC</span><span>{icon("square", INK, 3.4)} Anthropic’s PAC (on the day it reported sending)</span><span>{icon("diamond", INK, 3.4)} lobbyist for Anthropic</span>'
          f'<span>{icon("tri", ACCD)} bill cosponsored or introduced</span><span>{icon("plus", NAVY)} letter or statement</span>'
          f'<span>{icon("doc", MUT)} Anthropic lobbying report naming his bills</span><span>{icon("star", MUT)} Anthropic statement</span>'
          f'<span>{icon("flag", INK)} election</span><span>{icon("down", INK)} interview</span>'
          '</div>')
    # dated record (the landmarks that are not gifts), at most 14 rows
    rec = [('2025-05-16', 'plus', NAVY, 'Himes and others back limits on Nvidia chip exports'),
           ('2025-12-19', 'plus', ACCD, f'Crawford: “{Q["C1"]["quote"].split(", and ")[0]} …”'),   # v6 (audit-r2): through "to compete", with the ellipsis
           (Q['H2']['date'], 'plus', NAVY, f'Himes on Anthropic: “{Q["H2"]["quote"]}”'),   # v6: what is to be cultivated
           ('2026-07-09', 'tri', ACCD, 'Crawford introduces H.R. 9624 (intelligence)'),
           ('2026-11-03', 'flag', INK, 'Election Day'),
           (Q['D3']['date'], 'plus', ACCD, 'Three chairmen’s first joint letter (released Nov. 5)'),   # v5 (X02)
           (Q['D4']['date'], 'plus', ACCD, 'Second: an interview on Dec. 1, or a subpoena'),
           (Q['A1']['date'], 'star', MUT, 'Anthropic’s Sarah Heck urges three chip bills'),
           ]
    dl = ''.join(f'<div class="dl"><span>{icon(k, c, 3.8)}</span><span class="d">{md(d)}</span><span>{esc(t)}</span></div>' for d, k, c, t in rec)
    MARKS.extend([['dated row', '', d, '', k, t, ''] for d, k, c, t in rec])
    rest = [g for g in G if not (W0 <= g['date'] <= W1)]
    rm = sorted({g['date'][:7] for g in rest})
    rtxt = (f'{MON[int(rm[0][5:]) - 1]}–{MON[int(rm[-1][5:]) - 1]} {rm[-1][:4]}' if len(rm) > 1 and rm[0][:4] == rm[-1][:4] else f'{MON[int(rm[0][5:]) - 1]} {rm[0][:4]}')
    head = (f'{pct0(F["win_share"])} of the {usd(F["pair_usd"])} arrived from {md(F["win_first"], False)} to {md(F["win_last"])}; '
            f'the other {usd(F["pair_usd"] - F["win_usd"])} came in {rtxt}')   # v2 (audit A21): the gifts' timing only
    body = (f'<div class="box chart"><div class="sec in">Employees’ gifts and the record around them</div>{"".join(svg)}{lg}</div>'
            f'<div class="box"><div class="sec">The dated record</div>{dl}'
            f'<div class="note">Of the shaded {usd(F["win_usd"])}, {usd(sum(float(g["usd"]) for g in win if g["member"] == "crawford"))} went to Crawford and '
            f'{usd(sum(float(g["usd"]) for g in win if g["member"] == "himes"))} to Himes. '
            f'Moolenaar and Krishnamoorthi had written to Huang on {md(Q["D0"]["date"])}. '   # v6 (audit-r2): no pronoun can attach to it
            f'The chairmen’s first joint letter (dated {md(Q["D3"]["date"], False)}) cites “{esc(Q["L2"]["quote"])} …” and asks about his “{esc(Q["L3"]["quote"])},” a Megaspeed executive; the three chairmen signed it, Himes did not.</div></div>')
    return page(PG['axis'], 'The record on one axis', head, body), head


# ---------------- card 5: in their own words on Huang, Nvidia, Lutnick
def card5():
    def qrow(qid, cls, who, lead='', trail=''):
        q = Q[qid]
        return f'<div class="q {cls}"><span class="who">{md(q["date"])} · {esc(who)}</span>“{lead}{esc(q["quote"])}{trail}”<span class="w">{esc(q["venue"])}</span></div>'
    body = (qrow('H3', 'a', 'Himes, on Huang') + qrow('J1', 'a', 'Both, to Lutnick') + qrow('C3', 'c', 'Crawford, on blaming Lutnick') +
            qrow('H4', 'a', 'Himes, on Lutnick', '… ', ' …') + qrow('C4', 'c', 'Crawford, on Nvidia') +

            f'<div class="note">Quoted word for word from the saved page or post; the line under each says where. Of their posts collected {md(F["posts_first"], False)}–{md(F["posts_last"])}, '
            f'{F["crawford_posts_hit"]} of Crawford’s {F["crawford_posts"]} name Huang, Nvidia, chips or Lutnick ({F["crawford_posts_hit_own"]} his own, the rest reposts); '
            f'{F["himes_posts_hit"]} of Himes’s {F["himes_posts"]} ({F["himes_posts_hit_own"]} his own). Before the inquiry both had backed limits on chip exports to China (card {PG["axis"]}).</div>')
    lt = PPL['Howard Lutnick']['title_as_printed']
    head = (f'Together they asked {lt} Howard Lutnick to appear; Crawford said it was “a little premature” to place blame, '
            'Himes said the reporting made Lutnick look like “the barrier”')   # v6 (audit-r2): Lutnick introduced; Crawford's own words
    foot = ('<b>A record shows dates, not a motive.</b><br>Sources: NPR (KUNC transcript); CBS Face the Nation transcript; The Hill (via AOL); committee releases; posts on X. '
            f'{VER}. Built {BUILT}.')
    return page(PG['words'], 'In their own words', head, body, foot), head


# ---------------- card 6: who gave
def card6():
    by = {}
    for g in G:
        p = by.setdefault((g['giver_as_filed'], g['member']), {'usd': 0.0, 'n': 0, 'dates': set(), 'to': set(), 'occ': g['occupation_as_filed'], 'emp': set()})
        p['usd'] += float(g['usd']); p['n'] += 1; p['dates'].add(g['date']); p['to'].add(g['to']); p['emp'].add(EMP[(g['fec_file'], g['fec_tran'])])
    rows = sorted(by.items(), key=lambda x: (-x[1]['usd'], x[0][0]))
    TO = {'campaign': 'his campaign', 'joint': 'his joint fundraising committee', 'leadership': 'his leadership PAC'}
    def nm(s):
        last, first = s.split(',', 1)
        last = 'Goldman-Wetzler' if last == 'GOLDMANWETZLER' else last.title()
        return f'{first.strip().title()} {last}'
    out = ''
    for i, ((giver, k), p) in enumerate(rows):
        ds = sorted(p['dates'])
        dtxt = (md(ds[0]) if len(ds) == 1 else f'{md(ds[0], False)}–{D(ds[-1]).day}, {ds[-1][:4]}' if ds[0][:7] == ds[-1][:7]
                else f'{md(ds[0], False)}–{md(ds[-1])}' if ds[0][:4] == ds[-1][:4] else f'{md(ds[0])} and {md(ds[-1])}')
        out += (f'<div class="gv{" top" if i == 0 else ""}"><span class="g">{esc(nm(giver))} → {NAME[k]}'
                f'<i>{p["n"]} gift{"s" if p["n"] > 1 else ""}, {dtxt}, to {" and ".join(TO[t] for t in sorted(p["to"]))} · as filed: {esc(p["occ"])}, {esc(" / ".join(sorted(p["emp"])))}</i></span>'
                f'<span class="a">{usd(p["usd"])}</span></div>')
    out += f'<div class="gv" style="border-top:1.5px solid #E1DCD0"><span class="g">{F["pair_people"]} people, {F["pair_gifts"]} gifts</span><span class="a">{usd(F["pair_usd"])}</span></div>'
    ncu = sum(float(r['usd']) for r in NC)
    nct = NC[0] if NC else None
    extra = ''
    if nct:
        extra = (f'<div class="gv z"><span class="g">Not counted: one more giver → Crawford'   # v2 (audits A29, A30): no name, no address basis
                 f'<i>{len(NC)} gifts, {md(nct["date"])}, filed with employer “{esc(nct["employer_on_this_line"])}”. '
                 f'A gift is counted only where its own filing says Anthropic.</i></span><span class="a">{usd(ncu)}</span></div>')
    head = (f'One of the {F["pair_people"]} givers, Peter Lofgren, gave {usd(F["lof_usd"])} of the {usd(F["pair_usd"])} ({pct0(F["lof_share"])}) in {F["lof_gifts"]} gifts on '
            f'{"one day" if F["lof_days"] == 1 else str(F["lof_days"]) + " days"} to Crawford’s joint fundraising committee; '
            f'{"none of it is yet reported as passed on" if F["jfc_passed_on"] == 0 else usd(F["jfc_passed_on"]) + " is reported as passed on"}')   # v6 (audit-r2): moved to card 2; no act beside the gift
    body = (f'<div class="box"><div class="sec">Every counted gift, by giver</div>{out}{extra}</div>'
            f'<div class="note">Names, employers and occupations as the committees filed them with the FEC; a filing’s spelling is kept (“ANTRHOPIC”). '
            f'Crawford Victory Committee is his joint fundraising committee (it raises money for several committees and divides it among them); through its latest report (Oct. 1–14, 2026) it shows '
            f'{"no" if F["jfc_passed_on"] == 0 else usd(F["jfc_passed_on"])} transfer to his committees. Not in the totals: Anthropic’s PAC '
            f'({usd(oth("crawford", "AnthroPAC"))} to Crawford, {usd(oth("himes", "AnthroPAC"))} to Himes) and a lobbyist’s {usd(float(lob()["usd"]))} (card 1).</div>')
    return page(PG['who'], 'Who gave', head, body), head


# ---------------- card 7: sources and method
def card7():
    src = [
        ('Money', f'Gifts from people whose filing gives Anthropic as employer, in the reports of each member’s campaign, joint fundraising committee and leadership PAC '
                  f'(FEC, on file Nov. 26, 2026); ranks are among all {F["house_n"]} House members on the same count. Refunds are left out; none here. '
                  f'Anthropic’s PAC and lobbyists are shown apart, in no total. A joint fundraising committee divides what it receives among its participants; '
                  f'Crawford’s reported no transfer through Oct. 14, 2026 (the FEC’s list of its filings checked Nov. 29: no later report). '
                  f'A lobbyist’s gift is shown only if the firm’s lobbying report for Anthropic for the quarter of the gift names that lobbyist: '
                  f'{lb_shown["lobbyist"]}’s {usd(float(lb_shown["usd"]))} ({firm(lb_shown)}) is shown; {lb_not["lobbyist"]}’s {usd(float(lb_not["usd"]))} to Crawford’s campaign '
                  f'({firm(lb_not)}) is not, because the firm’s {qtr(lb_not)} report for Anthropic does not list that lobbyist. '
                  f'Himes for Congress’s July–Sept. 2025 report also carries two memo lines for Steven Bills, dated {md(D8(MEMO[1]["date"]))}, moving '
                  f'{usd(float(MEMO[2]["usd"]))} of his {usd(float(MEMO[0]["usd"]))} gift from the 2026 convention to the 2026 general election '
                  f'(minus and plus {usd(float(MEMO[2]["usd"]))}); they net to zero and change no total. A published report on the three chairmen '
                  f'gives the same {usd(rcn("employees"))} in gifts to Crawford from Anthropic employees and, on wider bases, also lists '
                  f'that {usd(rcn("BALLARD"))} from a lobbyist at a firm registered for Anthropic (Ballard Partners), {usd(rcn("TIBER"))} from one at a firm registered for '
                  f'Nvidia (Tiber Creek Group) and {usd(rcn("Responsible Innovation"))} from the PAC of Americans for Responsible Innovation, a group outside this set’s Anthropic scope.'),
        ('The interview', 'Date and form as the committees state them: House Intelligence and Foreign Affairs releases of Nov. 17 (“transcribed interviews”; Huang Dec. 1, '
                          'Nvidia’s general counsel Dec. 2) and Nov. 23 (“as previously planned”). It is closed; no notice on the House calendar is cited.'),
        ('Bills', f'Bill status files (govinfo) give roles and dates; the counts are of lobbying reports (LD-2) filed for Anthropic and Nvidia that name the bill or its Senate companion, '
                  f'on file through {md(F["reports_through"])}; the {F["census_n"]} saved filings for Anthropic ({F["census_ld2"]} lobbying reports, { {1: "one", 2: "two", 3: "three"}.get(F["census_amd"], F["census_amd"]) } of them an amendment, and {F["census_ld1"]} registrations) were searched for H.R. 9624, S. 4615 and H.R. 2683 '
                  f'(control: {F["census_6875_control"]} name H.R. 6875). Nvidia’s reports are counted once each, in their latest version (an amended report replaces its original).'),
        ('Words', 'Each quotation checked word for word against the saved page or the post as collected; a cut is marked “…”. Posts: the project’s collection of '
                  f'members’ posts on X, {md(F["posts_first"], False)}–{md(F["posts_last"])}, each read in full.'),
        ('Committee', f'Members from the public congress-legislators committee file (the unitedstates project on GitHub), saved Nov. 29, 2026: {F["com_n"]} voting members and one delegate. '
                      'The ranking member is the senior member of the minority party; a leadership PAC is a committee a member runs to give to other candidates.'),
        ('Limits', 'A gift is the giver’s own money, not the company’s. A contribution is not a vote. A lobbying report names a bill, not a position or the office contacted. '
                   'A record shows dates, not a motive.'),
    ]
    body = '<div class="box">' + ''.join(f'<div class="src"><b>{esc(a)}.</b> {esc(b)}</div>' for a, b in src) + '</div>'
    foot = f'Sources: as listed above; every cited page is kept with the set, each with its sha256 checksum. {VER}. Built {BUILT}.'
    return page(PG['src'], 'Sources and method', 'What was counted, and how', body, foot), 'What was counted, and how'


RCN = rd('reconcile_chairmen_repo.tsv')
lb_shown = next(r for r in LOBB if r['listed'] == 'yes'); lb_not = next(r for r in LOBB if r['listed'] == 'no')
assert lb_shown['lobbyist'] != lb_not['lobbyist'] and abs(float(lb_shown['usd']) - float(lob()['usd'])) < 0.01


def firm(r):
    return {'BALLARD PARTNERS': 'Ballard Partners'}.get(r['firm'], 'Navigators Global' if r['firm'].startswith('NAVIGATORS') else r['firm'].title())


def qtr(r):
    return {'Q1': 'January–March', 'Q2': 'April–June', 'Q3': 'July–September', 'Q4': 'October–December'}[r['quarter'][-2:]] + ' ' + r['quarter'][:4]


def D8(s):
    return f'{s[:4]}-{s[4:6]}-{s[6:]}'


def rcn(word):
    return sum(float(r['repository_usd']) for r in RCN if word.lower() in (r['item'] + ' ' + r['lines']).lower() and (word != 'employees' or r['item'].startswith('employees')))


def main():
    order = {PG['lead']: card1, PG['same']: card2, PG['bills']: card3, PG['axis']: card4, PG['words']: card5, PG['who']: card6, PG['src']: card7}   # v6: functions keep their v5 names
    cards = [order[i]() for i in range(1, N + 1)]
    assert len(cards) == N
    jobs, text = [], []
    for i, (h, head) in enumerate(cards, 1):
        p = OUT / f'hpsci-{i}.html'
        p.write_text(h)
        vis = re.sub(r'<style>.*?</style>', '', h, flags=re.S)
        vis = re.sub(r'<[^>]+>', ' ', vis)
        vis = html.unescape(re.sub(r'\s+', ' ', vis)).strip()
        text.append((i, head, vis))
        jobs.append({'html': str(p), 'png': str(OUT / f'hpsci-{i}.png'), 'width': 430, 'height': None, 'scale': 3})
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1))
    with open(OUT / 'cards_text.tsv', 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n'); x.writerow(['card', 'headline', 'text']); x.writerows(text)
    with open(OUT / 'marks.tsv', 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n'); x.writerow(['what', 'lane_or_member', 'date', 'usd', 'shape', 'source', 'x_shift_days']); x.writerows(MARKS)
    with open(OUT / 'facts.tsv', 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n'); x.writerow(['fact', 'value'])
        x.writerows([[k, v if not isinstance(v, float) else f'{v:.6f}'] for k, v in F.items()])
    # pair summary for the combined set
    ps = []
    for k, nm, party, st in (('crawford', 'Rick Crawford', 'R', 'AR'), ('himes', 'Jim Himes', 'D', 'CT')):
        gs = [g for g in G if g['member'] == k]
        bills_named = [b['bill'] for b in BL if b['member'] == k]
        ps.append([k, RK[k]['bioguide'], nm, party, st, 'House Permanent Select Committee on Intelligence', {'crawford': 'Chairman', 'himes': 'Ranking Member'}[k],
                   f'{F[k + "_usd"]:.2f}', RK[k]['rank_counted'], RK[k]['printed_rank_text'], F[k + '_people'], F[k + '_gifts'], F[k + '_first'], F[k + '_last'], f'{F[k + "_largest"]:.2f}',
                   f'{F[k + "_campaign"]:.2f}', f'{F[k + "_joint"]:.2f}', f'{F[k + "_leadership"]:.2f}', f'{oth(k, "AnthroPAC"):.2f}', f'{oth(k, "lobbyist"):.2f}',
                   F[k + '_posts'], F[k + '_posts_hit'], F[k + '_posts_hit_own'], F['posts_first'], F['posts_last'],
                   0, len(bills_named), '; '.join(bills_named), F['c_reports'] if k == 'crawford' else 0, F[k + '_com_rank'], F['com_n'], '2026-12-01 (transcribed interview, closed; committees’ Nov. 17 release)'])
    with open(T / 'pair_summary.tsv', 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n')
        x.writerow(['key', 'bioguide', 'name', 'party', 'state', 'committee', 'post', 'counted_usd', 'rank', 'rank_text', 'givers', 'gifts', 'first_date', 'last_date', 'largest_gift',
                    'to_campaign', 'to_joint', 'to_leadership_pac', 'anthropac_usd', 'lobbyist_usd', 'posts_collected', 'posts_huang_nvidia_chips_lutnick', 'of_which_own',
                    'posts_from', 'posts_to', 'bills_named_sponsored', 'bills_named_cosponsored', 'bills_named_list', 'anthropic_reports_naming_them', 'rank_on_committee',
                    'committee_voting_members', 'hearing'])
        x.writerows(ps)
    for i, head, _ in text:
        print(i, head)


if __name__ == '__main__':
    main()
