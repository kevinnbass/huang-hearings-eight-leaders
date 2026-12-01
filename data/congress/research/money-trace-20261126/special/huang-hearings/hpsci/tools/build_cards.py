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
FOOT = 'Built Nov. 30, 2026. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders'   # v7 (rule 5): no version label, no audit claim on the cards
EMPP = 'people who list Anthropic as their employer'   # v7 (rule 4): the shared phrase of the five sets
N = 7
PG = {'lead': 1, 'who': 2, 'same': 3, 'bills': 4, 'axis': 5, 'words': 6, 'src': 7}   # v6 (audit-r2 ruling): who gave moved up to card 2
csv.field_size_limit(10 ** 9)
EXTRA = """
.q{font-size:12px;line-height:1.45;padding:4.5px 0 4.5px 11px;border-left:2.5px solid #E1DCD0;margin-top:6px}
.q.c{border-left-color:#9A3E20}.q.a{border-left-color:#3D4F6B}
.q .w{display:block;font-size:9.6px;color:#77736A;margin-top:3px;line-height:1.35}
.q .who{display:block;font-size:9px;letter-spacing:0.9px;text-transform:uppercase;font-weight:700;color:#4A4843;margin-bottom:3px}
.lgd{display:flex;flex-wrap:wrap;gap:1px 10px;font-size:9.6px;color:#4A4843;margin:5px 13px 0;line-height:1.27}
.lgd span{display:inline-flex;align-items:center;gap:4px}
.cb{display:grid;grid-template-columns:150px 1fr 52px;gap:0 7px;align-items:center;font-size:10.8px;line-height:1.25;padding:1.1px 0}
.cb .n{font-weight:500;white-space:nowrap}
.cb.k .n{font-weight:700}
.cb .t{font-size:7.6px;letter-spacing:0.6px;font-weight:700;text-transform:uppercase;border:1px solid #9A3E20;color:#9A3E20;border-radius:3px;padding:0.5px 3px;margin-left:4px;vertical-align:1px}
.cb .b{height:9px;background:#EEEBE2;border-radius:2px;overflow:hidden}
.cb .b i{display:block;height:100%;background:#B9B3A6;border-radius:2px}
.cb.k .b i{background:#C96442}
.cb .v{text-align:right;font-weight:600}
.cb.k .v{font-weight:700;color:#9A3E20}
.dl{display:grid;grid-template-columns:16px 74px 1fr;gap:0 6px;align-items:baseline;font-size:10.6px;line-height:1.28;padding:0.4px 0;border-top:1px solid #EEEBE2}
.dl .d{font-weight:700;color:#4A4843;font-size:10px}
.gv{display:grid;grid-template-columns:1fr 62px;gap:0 8px;padding:4.5px 0;border-top:1px solid #EEEBE2;align-items:baseline}
.gv .g{font-size:12.2px;font-weight:600;line-height:1.3}
.gv .g i{display:block;font-style:normal;font-weight:400;color:#4A4843;font-size:10.4px;margin-top:1px}
.gv .a{text-align:right;font-size:12.6px;font-weight:700}
.gv.top .g,.gv.top .a{color:#9A3E20}
.gv.z .g,.gv.z .a{color:#77736A;font-weight:500}
.src{font-size:10.4px;line-height:1.4;color:#4A4843;padding:5px 0;border-top:1px solid #EEEBE2}.src:first-child{border-top:0;padding-top:0}.src b{color:#141413}
.pts li{font-size:12.2px;line-height:1.32;padding:3px 0 3px 15px}.pts li:before{top:9px}
.hero{margin-top:15px}
.lb th{width:auto;text-align:left}.lb th:first-child{width:58px}.lb td .nm{font-weight:400}.lb td{text-align:left;padding:5px 0 5px 6px}.lb td:first-child{padding-left:0}.lb td b{font-size:12.4px}.lb td .nm{font-size:10.4px}
.bt td{padding:6.5px 0 6.5px 6px}
.mini{font-size:9px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#77736A;margin:7px 0 2px}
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
                    f'Sources: the committees’ own FEC reports (on file Nov. 26, 2026); Senate lobbying filings; committee releases. {FOOT}.')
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
    if kind == 'hex':   # v9: a gift from a lobbyist or firm PAC at a firm registered for Nvidia
        pts = ' '.join(f'{x + r * 1.15 * math.cos(math.pi / 6 + k * math.pi / 3):.1f},{y + r * 1.15 * math.sin(math.pi / 6 + k * math.pi / 3):.1f}' for k in range(6))
        return f'<polygon points="{pts}" fill="#fff" stroke="{col}" stroke-width="1.6"/>'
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
TERMS = rd('terms.tsv'); assert all(t['found'] == 'yes' for t in TERMS), 'a defined term is not on its page'
APD = rd('anthropac_days_summary.tsv')
APDAYS = rd('anthropac_days.tsv'); NUMW = {1: 'one', 2: 'two', 3: 'three'}   # v8: AnthroPAC's same-day counts from its own reports (was anthropac_same_day.tsv, from a table with duplicate rows)
NVS = {r['member']: r for r in rd('nvidia_side.tsv')}   # v8: gifts from people who list Nvidia as their employer (nvidia-side measurement, confirmed on the filings)
NVPAC = rd('nvpac.tsv')[0]
FOURT = rd('chairmen_four_both_sides.tsv')
ONF = {r['side']: r for r in rd('lda_on_file.tsv')}
HBN = rd('himes_bills_vs_nvidia.tsv')
CRAW_ACTS = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'D3', 'D2', 'J1']   # v7 (audit-r3): every Crawford act in the quotations, the Nov. 13 letter with Himes included
HIMES_ACTS = ['H1', 'H2', 'H3', 'H4', 'H5', 'J1']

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
F['nv_pair_usd'] = sum(float(NVS[k]['nvidia_usd']) for k in ('crawford', 'himes'))
F['nv_pair_lines'] = sum(int(NVS[k]['counted_lines_in_gifts_nvidia']) + int(NVS[k]['nvidia_lines_on_filings']) for k in ('crawford', 'himes')) + int(NVS['CONDUIT']['nvidia_lines_on_filings'])
F['nv_through'] = max(NVS[k]['reports_through'] for k in ('crawford', 'himes'))
F['nv_filings'] = sum(int(NVS[k]['filings_read_this_round']) for k in ('crawford', 'himes'))
F['nvpac_reg'] = f"{NVPAC['form1_date'][:4]}-{NVPAC['form1_date'][4:6]}-{NVPAC['form1_date'][6:]}"
F['nvpac_from'] = f"{NVPAC['report_cov_from'][:4]}-{NVPAC['report_cov_from'][4:6]}-{NVPAC['report_cov_from'][6:]}"
F['nvpac_through'] = f"{NVPAC['report_cov_through'][:4]}-{NVPAC['report_cov_through'][4:6]}-{NVPAC['report_cov_through'][6:]}"
F['nvpac_gifts'] = int(NVPAC['gift_lines_22_23_24'])
assert F['nv_pair_usd'] == 0 and F['nv_pair_lines'] == 0 and F['nvpac_gifts'] == 0, 'the Nvidia sentences below are written for a zero'
NVSENT = (f'no gift from people who list Nvidia as their employer in either member’s reports or in the gifts passed on through ActBlue and WinRed, '
          f'through {md(F["nv_through"])}; its PAC, registered {md(F["nvpac_reg"])}, reported none through {md(F["nvpac_through"], False)}.')   # v9: shorter (height); the platforms are named in the small-gift sentence
# v9 (brief C): one sentence for the small-gift limit in all five sets, each part found on the FEC's own pages (tables/small_gift_rule.tsv)
SMALL = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online giving platform '
         '(ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')
assert all(r['found'] == 'yes' for r in rd('small_gift_rule.tsv')), 'a part of the small-gift rule is not on the FEC page'
SUB1 = SUB200 = SMALL
# v9 (lobbyists, both companies, one rule): tables/lobbyists_both.tsv, copied from the lobbyists-both measurement and confirmed on the filings
LBT = {(r['member'], r['side']): r for r in rd('lobbyists_both.tsv')}
for k in ('crawford', 'himes'):
    for sd in ('anthropic', 'nvidia'):
        r = LBT[(k, sd)]
        F[f'lob_{k}_{sd}_usd'] = float(r['usd']); F[f'lob_{k}_{sd}_named_usd'] = float(r['named_usd']); F[f'lob_{k}_{sd}_from2024_usd'] = float(r['usd_from_2024'])
        F[f'lob_{k}_{sd}_own_usd'] = float(r['usd_lobbyist_reports_only']); F[f'lob_{k}_{sd}_own2024_usd'] = float(r['usd_from_2024_lobbyist_reports_only'])
        F[f'lob_{k}_{sd}_firmpac_usd'] = float(r['firm_pac_usd'])
        F[f'lob_{k}_cov_from'], F[f'lob_{k}_cov_to'] = r['committee_coverage_from'], r['committee_coverage_to']
F['lob_cov_from'] = min(F[f'lob_{k}_cov_from'] for k in ('crawford', 'himes')); F['lob_cov_to'] = max(F[f'lob_{k}_cov_to'] for k in ('crawford', 'himes'))
# v10 (brief B, coverage rule): the committees' side is every report and 48-hour notice on file Nov. 30, 2026, whose coverage ends Oct. 14-30 by committee (coverage.tsv)
COVTXT = (f'committees’ reports and 48-hour notices through {md(F["lob_cov_from"], False)}–{D(F["lob_cov_to"]).day}, {F["lob_cov_to"][:4]}'
          if F['lob_cov_from'][:7] == F['lob_cov_to'][:7] else None)
assert COVTXT
LOBLIM = ('A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.')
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
F['c_bills'] = len(cb)   # v11 (brief B1): every chip-export bill he cosponsors (chip-bills-gap leaders.tsv), named or not
F['c_bills_named'] = sum(1 for b in cb if int(b['anthropic_reports_either']) > 0)
F['c_bills_nv'] = sum(1 for b in cb if int(b['nvidia_reports_either']) > 0)
uu = set()
for b in cb:
    uu |= set(b['report_uuids'].split())
F['c_reports'] = len(uu)
F['c_reports_inhouse'] = sum(1 for r in REPS if r['uuid'] in uu and r['in_house'] == '1')
F['c_reports_outside'] = F['c_reports'] - F['c_reports_inhouse']
NRA = rd('nvidia_reports_any.tsv')   # v12: Nvidia's reports naming any of Crawford's chip-export bills, each once, latest version
F['nv_reports'] = len(NRA); F['nv_reports_inhouse'] = sum(1 for r in NRA if r['registrant'] == 'NVIDIA CORPORATION')
F['h_bills_named'] = sum(1 for b in BL if b['member'] == 'himes')
F['reports_through'] = ONF['anthropic']['last_posted_date']   # v7 (audit-r3 read_n): the last filing on file (Oct. 21), not the last report naming a bill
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
    return t.replace(' of all 433 House members', '').replace(' of the 433 serving House members', '')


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
            f'<div class="l">from {F["pair_people"]} <em>{EMPP}</em> to the committee’s two leaders</div>'
            f'<div class="s">Crawford {usd(F["crawford_usd"])} from {F["crawford_people"]} people, {rank_short("crawford")} of the {F["house_n"]} serving House members · '
            f'Himes {usd(F["himes_usd"])} from {F["himes_people"]} people, {rank_short("himes")}</div></div>'
            f'<div class="box"><div class="sec">The committee’s {F["com_n"]} voting members, by the same count</div>'
            f'{"".join(bars)}<div class="note" style="margin-top:5px">The chair got the most of any member; the ranking member, the {ordinal(F["himes_com_rank"])} most. '
            f'The other {F["com_zero"]} got none. Not shown: the delegate.</div></div>'
            '<ul class="pts">'
            f'<li><b>Where it went.</b> Crawford: {usd(F["crawford_campaign"])} to his campaign; {usd(F["crawford_joint"])} to his joint fundraising committee, Crawford Victory Committee (it raises money for several committees and splits it; '
            f'{"none of it passed on" if F["jfc_passed_on"] == 0 else usd(F["jfc_passed_on"]) + " of it passed on"} through Oct. 14, 2026). '   # v13 (audit-r8 read_n-020): of the gifts, not the committee (it passed $26,600 to the NRCC on March 12, 2026)
            f'Himes: {usd(F["himes_campaign"])} to his campaign; {usd(F["himes_leadership"])} to his leadership PAC, BEEPAC (a member’s PAC for giving to others).</li>'
            f'<li><b>Not in these totals.</b> Anthropic’s PAC: Crawford {usd(oth("crawford", "AnthroPAC"))}, Himes {usd(oth("himes", "AnthroPAC"))}. '
            f'{lob1()} '
            f'<b>Nvidia, counted the same way:</b> {NVSENT} {SMALL}</li>'
            f'<li><b>Dec. 1.</b> On Nov. 12 three chairmen, Brian Mast (Foreign Affairs), Crawford and John Moolenaar (Select Committee on the Chinese Communist Party), '
            f'asked Huang to “appear for a closed-door, transcribed interview on December 1, 2026,” or face a subpoena; on Nov. 17 they said he would.</li></ul>')
    foot = ('<b>A person’s gift is that person’s own money. A record shows dates, not a motive.</b><br>'
            f'Sources: FEC reports (on file Nov. 26, 2026); lobbyists’ reports; committee rosters (Nov. 29); the chairmen’s Nov. 12 letter, Nov. 17 release. {FOOT}.')
    head = f'{usd(F["pair_usd"])} from {F["pair_people"]} {EMPP} to the committee’s two leaders'
    return page(PG['lead'], '', '', body, foot), head


def lob1():   # v10 (audit-r5 read_s-006): card 1 travels alone, so its lobbyist line carries the limits in a few words
    def who(sd):
        np_ = sum(1 for r in LCF if r['side'] == sd and r['split'] == 'firm PAC')
        return 'Lobbyists' if np_ == 0 else ('lobbyists and a firm PAC' if np_ == 1 else 'lobbyists and firm PACs')
    lob_ = {sd: {r['giver'] for r in LCF if r['side'] == sd and r['split'] != 'firm PAC'} for sd in ('anthropic', 'nvidia')}
    nam_ = {sd: {r['giver'] for r in LCF if r['side'] == sd and r['split'] == 'named'} for sd in ('anthropic', 'nvidia')}
    assert all(2 * len(nam_[sd]) < len(lob_[sd]) for sd in lob_), '"most not named" must hold for each company'
    assert all(F[f'lob_{k}_{sd}_own_usd'] == F[f'lob_{k}_{sd}_usd'] for k in ('crawford', 'himes') for sd in ('anthropic', 'nvidia')), 'card 1 prints one basis: it must equal the lobbyists’ own reports'
    a, n = who('anthropic'), who('nvidia')
    npac = sum(1 for r in LCF if r['side'] == 'nvidia' and r['split'] == 'firm PAC')
    nv_who = 'lobbyists at firms registered for Nvidia' + ('' if npac == 0 else ' and one firm’s PAC,' if npac == 1 else f' and {npac} firm PACs,')
    if npac == 0:
        nv_who += ','
    return (f'{a} at firms registered for Anthropic gave Crawford {usd(F["lob_crawford_anthropic_usd"])}, Himes {usd(F["lob_himes_anthropic_usd"])}; '
            f'{nv_who} Crawford {usd(F["lob_crawford_nvidia_usd"])}, Himes {usd(F["lob_himes_nvidia_usd"])} (card {PG["who"]}). '
            'A lobbyist’s gift is the lobbyist’s own money; most were not named for the company; firms lobby for many clients.')   # v11 (audit-r6 read_s): "own money" of lobbyists only


def ordinal(n):
    return {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth'}[n]


def oth(k, ch):
    return sum(float(r['usd']) for r in OTH if r['member'] == k and r['channel'].startswith(ch))


def lob():
    return next(r for r in OTH if r['channel'].startswith('lobbyist'))


# ---------------- card 2 (printed as card 3): the same bills, both companies' lobbying reports (v7, audit-r3 ruling: no sequence; Nvidia's side stated)
def qm(q):   # "2026 Q2–2026 Q3" -> "April–Sept. 2026"
    a, b = q.split('–')
    s0 = {'Q1': 'Jan.', 'Q2': 'April', 'Q3': 'July', 'Q4': 'Oct.'}[a[-2:]]; e = {'Q1': 'March', 'Q2': 'June', 'Q3': 'Sept.', 'Q4': 'Dec.'}[b[-2:]]
    return f'{s0}–{e} {b[:4]}' if a[:4] == b[:4] else f'{s0} {a[:4]}–{e} {b[:4]}'


def card2():
    fb = {r['family']: r for r in FOURT}
    ch = [r for r in FOURT if r['in_chairmen_nov12'] == 'yes']
    assert len(ch) == 4
    aN = [r for r in ch if int(r['anthropic_reports']) > 0]; nN = [r for r in ch if int(r['nvidia_reports']) > 0]
    a_since = max(r['anthropic_first_posted'] for r in aN); n_since = max(r['nvidia_first_posted'] for r in nN)
    w = {2: 'two', 3: 'three', 4: 'four'}
    heck0 = [r for r in ch if r['in_heck_nov22'] == 'yes']
    assert {r['family'] for r in heck0} == {r['family'] for r in aN}, '"those three": the bills Heck urged are the ones Anthropic’s reports name'
    assert all(b in Q['C2']['quote'] for b in (r['family'] for r in ch)) and all(r['family'] in Q['A1']['quote'] for r in heck0)
    # v10 (audit-r5 read_s-008): separate subjects with their own dates, no "with ... and", no "the same" (true of three of the four)
    # v11 (audit-r6 read_s, launch point 2): "by", not "since" (one bill on each side was named earlier); shorter ("passage of"; "its" = Anthropic's)
    head = (f'Crawford and two other chairmen urged passage of {w[len(ch)]} chip-export bills on {md(Q["C2"]["date"], False)}; '
            f'Anthropic’s Sarah Heck urged {w[len(heck0)]} of them on {md(Q["A1"]["date"], False)}; '
            f'its lobbying reports had named those {w[len(aN)]} by {md(a_since)}, Nvidia’s {w[len(nN)]} of the {w[len(ch)]} by {md(n_since)}')
    def side(rs, k):
        by = {}
        for r in rs:
            by.setdefault(r[k], []).append(r['family'])
        parts = []
        for d in sorted(by):
            fs = by[d]
            parts.append(f'{(", ".join(fs[:-1]) + " and " + fs[-1]) if len(fs) > 1 else fs[0]} (since {md(d)})')
        return '; '.join(parts)
    never_a = [r['family'] for r in ch if r not in aN]; never_n = [r['family'] for r in ch if r not in nN]
    heck = [r['family'] for r in ch if r['in_heck_nov22'] == 'yes']
    crc = [r['family'] for r in ch if r['crawford_cosponsor'] == 'yes']
    named = (f'<div class="box"><div class="sec">Named in lobbying reports</div>'
             f'<div class="det"><b>Filed for Anthropic:</b> {esc(side(aN, "anthropic_first_posted"))}; none names the {esc(", ".join(never_a))} ({next(r["bill"] for r in ch if r["family"] == never_a[0])}).</div>'
             f'<div class="det"><b>Filed for Nvidia:</b> {esc(side(nN, "nvidia_first_posted"))}; none names the {esc(", ".join(never_n))}.</div>'
             f'<div class="det">Crawford cosponsors the {w[len(crc)]} Heck named{", not the fourth" if len(crc) == 3 else ""}; Himes cosponsors none of the four. '
             f'Card {PG["bills"]} counts the reports. A lobbying report names a bill, not a position.</div></div>')
    assert set(heck) == set(crc)
    ACT = rd('hr9624_actions.tsv')
    A9 = {'intro': next(r['date'] for r in ACT if r['action'] == 'Introduced in House'),
          'vote': next(r['date'] for r in ACT if 'by Voice Vote' in r['action']),
          'rep': next(r['date'] for r in ACT if r['action'].startswith('Reported'))}
    own = ('<div class="box"><div class="sec">The committee’s own bill</div>'   # v6: on card 3 for height (v7 kept here)
           f'<div class="det">Crawford introduced H.R. 9624, the House intelligence authorization for 2027 ({md(A9["intro"], False)}; approved by the committee by voice vote {md(A9["vote"], False)}; reported {md(A9["rep"])}). '
           f'Anthropic’s April–June 2026 report names the Senate’s (S. 4615) for “provisions related to Artificial Intelligence”; '
           f'{"none" if F["census_9624"] == 0 else F["census_9624"]} of the {F["census_ld2"]} lobbying reports filed for Anthropic names H.R. 9624.</div></div>')
    body = (f'<div class="q c"><span class="who">{md(Q["C2"]["date"])} · Chairmen Mast, Crawford and Moolenaar (Foreign Affairs release)</span>“{esc(Q["C2"]["quote"])}”</div>'
            f'<div class="q a"><span class="who">{md(Q["A1"]["date"])} · Sarah Heck of Anthropic, on X</span>“{esc(Q["A1"]["quote"])}”</div>'
            f'<div class="note">The NDAA is the National Defense Authorization Act, the yearly defense bill.</div>'
            f'{named}{own}'
            f'<div class="note">Anthropic and Nvidia are partners: on {md(Q["A2"]["date"])}, Anthropic announced “a deep technology partnership” with Nvidia, whose chief executive gives the Dec. 1 interview. '

            f'On Heck: an April 2026 conference agenda in a House travel filing prints her as “{esc(Q["T1"]["quote"])}”; an Atlantic Council roster of Nov. 2025 prints “{esc(Q["T2"]["quote"])}”.</div>')
    foot = ('<b>A record shows dates, not a motive.</b><br>Sources: Foreign Affairs Committee release, Nov. 12, 2026; Sarah Heck on X, Nov. 22, 2026 (saved page; X embed for author and date); '
            f'Senate lobbying reports filed for Anthropic and Nvidia, on file through {md(F["reports_through"])}; bill status files (govinfo). {FOOT}.')
    return page(PG['same'], 'The bills they urged', head, body, foot), head   # v10: kicker without "the same" (true of three of the four)


# ---------------- card 3: the bills table
def card3():
    nw5 = {3: 'three', 4: 'four', 5: 'five', 6: 'six'}
    rows = ''
    for b in [x for x in BL if x['member'] == 'crawford']:
        role = ('Original cosponsor' if b['original_cosponsor'] == 'True' else 'Cosponsor') + ' ' + md(b['role_date'])
        q = b['quarters'].replace('–', '–')
        q0, q1 = q.split('–')[0], q.split('–')[-1]
        q = q0 if q0 == q1 else (f'{q0}–{q1[5:]}' if q0[:4] == q1[:4] else f'{q0}–{q1}')   # v4: "2026 Q2–Q3"
        rows += (f'<tr><td><span class="bn">{esc(b["bill"])}</span> {esc(b["family"])}'
                 f'<span class="nm">{esc(b["plain"])}</span><span class="hw">{role} · '
                 + (f'{b["in_house"]} by Anthropic, {b["outside"]} by its firms · for {qm(b["quarters"])}' if b['quarters'] else 'in no report')   # v11: H.R. 6322
                 + '</span></td>'
                 f'<td class="a">{b["anthropic_reports_either"]}</td><td class="nv">{b["nvidia_reports_either"]}</td></tr>')
    # v12 (audit-r7 r7s-006): Nvidia's total by the same rule (tables/nvidia_reports_any.tsv), its own and its firms' apart
    rows += (f'<tr class="tot"><td>Reports naming any, each once ({F["c_reports_inhouse"]} by Anthropic, {F["c_reports_outside"]} by its outside firms); none names all {nw5.get(F["c_bills"], F["c_bills"])}</td>'
             f'<td class="a">{F["c_reports"]}</td><td class="nv">{F["nv_reports"]}</td></tr>')
    UN = rd('bill_reports_no_number.tsv')
    ua = [r for r in UN if r['side'] == 'anthropic']; un_ = [r for r in UN if r['side'] == 'nvidia']
    nw = {1: 'one', 2: 'two', 3: 'three'}
    hw = {r['how_named'].split(' (')[0] for r in ua}
    nv34 = NVF['H.R. 3447']
    unnum = (f'<div class="note">Counted: reports naming the bill or its Senate companion by number; Nvidia’s in their latest version (H.R. 3447: {nv34["filings_any_version"]} filings with amendments). '
             f'Not counted: {nw.get(len(ua), len(ua))} more Anthropic reports name the GAIN AI Act without its bill number ({F["c_reports"] + len(ua)} with them); '
             f'{nw.get(len(un_), len(un_))} more Nvidia reports name Senate amendment 3505, which one Anthropic report calls the GAIN AI Act.</div>')   # v7 (audit-r3 read_s): one reading
    inbl = {b['bill'] for b in BL}   # v11: a chip-export bill named in no report is a table row (H.R. 6322), not listed again here
    oc = [s for s in SUB if s['member'] == 'crawford' and s['named_own'] == 'no' and s['named_companion'] == 'no' and s['bill'] not in inbl]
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
    n_nv = F['c_bills_nv']
    h_nv = sum(int(r['nvidia_filings_naming_it_or_a_related_bill']) for r in HBN if not r['bill'].startswith('CONTROL'))
    assert h_nv == 0 and int(HBN[-1]['nvidia_filings_naming_it_or_a_related_bill']) > 0
    chm = {r['family'] for r in FOURT if r['in_chairmen_nov12'] == 'yes'}; mine = {b['family'] for b in BL if b['member'] == 'crawford' and int(b['anthropic_reports_either']) > 0}
    unnamed = [b for b in BL if b['member'] == 'crawford' and int(b['anthropic_reports_either']) == 0 and int(b['nvidia_reports_either']) == 0]
    (only_mine,), (only_ch,) = sorted(mine - chm), sorted(chm - mine)   # v9 (audit-r4 read_s): name how this four differs from card 3's four
    assert len(mine) == F['c_bills_named'] and len(mine) + len(unnamed) == F['c_bills']
    heckset = {r['family'] for r in FOURT if r['in_heck_nov22'] == 'yes'}
    assert heckset == mine - {only_mine} and len(heckset) == 3
    # v10 (audit-r5 read_s-007): no parenthesis in the headline (it read as five bills); which four goes in the table label
    # v11 (audit-r6 read_n hpsci-4-48/-52; brief B1): he cosponsors five chip-export bills; H.R. 6322 is named in no report of either company
    # v12 (audit-r7 r7s-005/-006): both companies' report totals stand side by side in the table's total row; the headline gives neither
    #      ("10 reports in all; Nvidia's ..., 12 reports in all" ran the card 38 px past 3,300 with no block that could move)
    head = (f'Anthropic’s lobbying reports name {nw5[F["c_bills_named"]]} of the {nw5[F["c_bills"]]} chip-export bills Crawford cosponsors; '
            f'Nvidia’s name {nw5.get(n_nv, n_nv)}; neither company’s reports name any of the {len(HBR)} bills Himes sponsored or cosponsored')
    assert len(unnamed) == 1
    tlabel = f'Crawford’s chip-export bills: the {nw2[len(heckset)]} Heck named, the {only_mine}, and one no report names'   # v7 (audit-r3): one subject; Nvidia's side
    body = (f'<div class="box"><table class="bt"><thead><tr><th>{tlabel}</th><th>Anthropic reports</th><th>Nvidia reports</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>{unnum}</div>'
            '<div class="box"><div class="sec">Their AI bills no report names (date of role)</div>'
            f'<div class="det"><b>Crawford:</b> {lst(oc)}.</div><div class="det"><b>Himes:</b> {lst(oh)}. None of his {len(HBR)} bills (through {md(max(r["date"] for r in HBR))}) is named '
            f'in either company’s reports.</div></div>')   # v11: shorter (height); the headline says it, card 7 gives the census
    foot = ('<b>A lobbying report names a bill, not a position. A record shows dates, not a motive.</b><br>'
            f'Sources: Senate lobbying reports, on file through {md(F["reports_through"])}; bill status files and bill text (govinfo). {FOOT}.')
    return page(PG['bills'], 'The business before them', head, body, foot), head


# ---------------- card 4: dot timeline, both members on one axis (v7, audit-r3: November drawn day by day in its own strip; labels off the gift lanes)
FS = 9.8                                  # v7: svg text size for phone width (was 8.6)
RLOB, RPAC, RMIN, RLM = 4.6, 4.3, 3.4, 4.4   # v10 (audit-r5 read_s-004): marks larger for phone width (were 3.6, 3.6, 2.8, 4.0)
NOV0, NOV1 = '2026-11-01', '2026-12-02'   # the strip below the main axis


def _stack(items, X, min_dx=9.0):
    """items: (lane, date, ...) sorted by date; returns per-item vertical slot so marks closer than min_dx px in one lane do not overlap"""
    slots, last = [], {}
    for it in items:
        ln, d = it[0], it[1]
        prev = last.get(ln, [])
        x = X(d)
        used = {s for (px, s) in prev if abs(px - x) < min_dx}
        s = next(k for k in range(8) if k not in used)
        prev = [(px, s2) for (px, s2) in prev if abs(px - x) < min_dx] + [(x, s)]
        last[ln] = prev
        slots.append(s)
    return slots


def card4():
    d0, d1 = date(2025, 5, 1), date(2026, 11, 1)
    Wd, L, R = 404, 66, 12
    pw = Wd - L - R
    X = lambda d: L + pw * ((D(d) if isinstance(d, str) else d) - d0).days / (d1 - d0).days
    y_tot0, y_tot1 = 20, 62   # v10: totals area 8 px shorter (height), gift rows moved up with it
    lanes = {'cg': 86, 'hg': 122, 'ca': 160, 'ha': 186, 'an': 208}   # v10 (audit-r5 read_s-003): acts rows 6 px further from the gift rows than in v9
    H = 224   # v12: 2 px shorter (height; the PAC sentence's added words)
    svg = [f'<svg width="{Wd}" height="{H}" viewBox="0 0 {Wd} {H}" font-family="Inter" font-size="{FS}">']
    xa, xb = X(F['win_first']), X(F['win_last'])
    BAND_AT = len(svg); svg.append('')   # v12 (audit-r7 r7s-004): the band is filled in after the gifts are drawn, wide enough to hold every window gift's mark
    m = date(2025, 5, 1)
    while m <= d1:
        x = X(m)
        if m.month in (1, 4, 7, 10):
            svg.append(f'<line x1="{x:.1f}" y1="{y_tot0 - 4}" x2="{x:.1f}" y2="{H - 17}" stroke="#EEEBE2" stroke-width="0.8"/>')
            lab = str(m.year) if m.month == 1 else f'{MON[m.month - 1].rstrip(".")} {m.year}' if m == d0 or m.month == 7 else MON[m.month - 1].rstrip('.')
            svg.append(f'<text x="{x:.1f}" y="{H - 4}" text-anchor="middle" fill="{MUT}" font-weight="{700 if m.month == 1 else 400}">{lab}</text>')
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    svg.append(f'<text x="{xa - 4:.1f}" y="{y_tot0 + 22}" text-anchor="end" font-weight="700" fill="{ACCD}" stroke="#FFFFFF" stroke-width="3" paint-order="stroke">{usd(F["win_usd"])} shaded</text>')   # v10: above the totals' baseline, off the gift lanes
    top = max(F['crawford_usd'], F['himes_usd'])
    Y = lambda v: y_tot1 - (y_tot1 - y_tot0) * v / top
    svg.append(f'<line x1="{L}" y1="{y_tot1}" x2="{Wd - R}" y2="{y_tot1}" stroke="{RULE}"/>')
    for k, dash in (('crawford', ''), ('himes', ' stroke-dasharray="4 2.5"')):
        gs = sorted([g for g in G if g['member'] == k], key=lambda g: g['date'])
        pts, run = [f'{L},{Y(0):.1f}'], 0.0
        for g in gs:
            x = X(g['date'])
            pts.append(f'{x:.1f},{Y(run):.1f}')
            run += float(g['usd'])
            pts.append(f'{x:.1f},{Y(run):.1f}')
        pts.append(f'{Wd - R:.1f},{Y(run):.1f}')
        col = ACC if k == 'crawford' else NAVY
        svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="1.8"{dash}/>')
        yy = y_tot0 + (2 if k == 'crawford' else 16)
        svg.append(f'<line x1="{L + 4}" y1="{yy - 3}" x2="{L + 20}" y2="{yy - 3}" stroke="{col}" stroke-width="1.8"{dash}/>')
        svg.append(f'<text x="{L + 24}" y="{yy}" font-weight="700" fill="{col}">{NAME[k]} {usd(run)}</text>')
    svg.append(f'<text x="{L - 5}" y="{y_tot0 + 3}" text-anchor="end" fill="{MUT}">running</text><text x="{L - 5}" y="{y_tot0 + 14}" text-anchor="end" fill="{MUT}">totals</text>')
    lab = {'cg': 'Crawford', 'hg': 'Himes', 'ca': 'Crawford', 'ha': 'Himes', 'an': 'Anthropic'}
    sub = {'cg': 'gifts', 'hg': 'gifts', 'ca': 'acts', 'ha': 'acts', 'an': ''}
    def lanes_draw(sv, ls, x0, x1, one=False):
        for ln, y in ls.items():
            sv.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#EEEBE2" stroke-width="0.8"/>')
            if sub.get(ln) and not one:
                sv.append(f'<text x="{x0 - 6}" y="{y - 1}" text-anchor="end" font-weight="700" fill="{INK}">{lab[ln]}</text><text x="{x0 - 6}" y="{y + 10}" text-anchor="end" fill="{MUT}">{sub[ln]}</text>')
            else:
                t = {'ca': 'Crawford', 'ha': 'Himes', 'an': 'Anthropic', 'ev': 'Dates'}[ln]
                sv.append(f'<text x="{x0 - 6}" y="{y + 3.5}" text-anchor="end" font-weight="700" fill="{INK}">{t}</text>')
    lanes_draw(svg, lanes, L, Wd - R)
    svg.append(f'<line x1="{L}" y1="{lanes["ca"] - 17}" x2="{Wd - R}" y2="{lanes["ca"] - 17}" stroke="{RULE}" stroke-width="1"/>')
    seen = {}
    for g in G:
        k = g['member']
        y0 = lanes['cg' if k == 'crawford' else 'hg']
        n = seen.get((k, g['date'][:7]), 0)
        seen[(k, g['date'][:7])] = n + 1
        r = max(RMIN, 11 * math.sqrt(float(g['usd']) / 35000))
        x = X(g['date'])
        pair = [h for h in G if h['member'] == k and h['date'] == g['date'] and h['to'] == 'joint'] if g['to'] == 'joint' else []
        if len(pair) == 2:   # v13 (audit-r8 read_n-081/read_s-003): a same-day pair at its date's x, stacked vertically, touching, not overlapping (v12 drew them 14 days apart)
            rr = [max(RMIN, 11 * math.sqrt(float(h['usd']) / 35000)) for h in pair]
            sep = rr[0] + rr[1] + 1.5
            y0 = y0 + (-sep / 2 if g is pair[0] else sep / 2)
        else:
            y0 = y0 + ([0, -8, 8, -16, 16, -24][n] if g['to'] != 'joint' else [0, -15, 15][n])
        col = ACC if k == 'crawford' else NAVY
        kind = {'campaign': 'circle', 'joint': 'ring', 'leadership': 'bull'}[g['to']]
        svg.append(mark(kind, x, y0, r, col))
        MARKS.append(['gift', k, g['date'], g['usd'], kind, f'gifts.tsv {g["fec_file"]} {g["fec_tran"]}', f'{(x - X(g["date"])) * (d1 - d0).days / pw:.2f}', 'main', f'{x:.1f}', f'{y0:.1f}', f'{r:.1f}'])
    # v13 (coordinator, audit-r8): the band runs from the first to the last gift date it is tagged with, the same small padding each side, never past Oct. 14
    BPAD = 4
    bl, br = D(F['win_first']) - timedelta(days=BPAD), D(F['win_last']) + timedelta(days=BPAD)
    assert br <= date(2026, 10, 14)
    xa, xb = X(bl), X(br)
    outside = [m for m in MARKS if m[0] == 'gift' and not (W0 <= m[2] <= W1) and xa <= float(m[8]) <= xb]
    assert not outside, 'the band holds only the window’s gifts'
    svg[BAND_AT] = f'<rect x="{xa:.1f}" y="{y_tot0 - 12}" width="{xb - xa:.1f}" height="{lanes["hg"] + 22 - y_tot0 + 12}" fill="#F8ECE6" opacity="0.8" data-band="{F["win_first"]}..{F["win_last"]}" data-pad-days="{BPAD}"/>'
    for o in OTH:
        if not o['channel'].startswith('AnthroPAC'):
            continue   # v9: lobbyists' gifts are drawn below, both companies' firms, from tables/lobby_confirm.tsv
        k = o['member']
        y0 = lanes['cg' if k == 'crawford' else 'hg']
        svg.append(mark('square', X(o['date']), y0, RPAC, INK))
        MARKS.append(['other money', k, o['date'], o['usd'], 'square', f'other_money.tsv {o["record"]}', '0.00', 'main', f'{X(o["date"]):.1f}', f'{y0:.1f}', f'{RPAC}'])
    # v9: every counted lobbyist's or firm PAC's gift on the axis (filled diamond: firm registered for Anthropic; open hexagon: for Nvidia), stacked when close
    # v10 (audit-r5 read_s-003/-004; brief): drawn at the gift's date by the rule (an individual's by the committee's line, a PAC's by its own report),
    # stacked UPWARD, away from the acts rows below, and larger for phone width
    lgs = sorted([r for r in LCF if d0 <= D(r['gift_date']) <= d1], key=lambda r: r['gift_date'])
    LOB_OFF_AXIS = [r for r in LCF if not (d0 <= D(r['gift_date']) <= d1)]
    for r, sl in zip(lgs, _stack([('cg' if r['member'] == 'crawford' else 'hg', r['gift_date']) for r in lgs], X, 12.5)):
        y0 = lanes['cg' if r['member'] == 'crawford' else 'hg'] + [0, -12, -24][sl]
        kind = 'diamond' if r['side'] == 'anthropic' else 'hex'
        svg.append(mark(kind, X(r['gift_date']), y0, RLOB, INK))
        MARKS.append(['lobbyist gift', r['member'], r['gift_date'], r['usd'], kind, f'lobby_confirm.tsv {r["giver"]} ({r["side"]})', '0.00', 'main', f'{X(r["gift_date"]):.1f}', f'{y0:.1f}', f'{RLOB}'])
    F['lob_off_axis'] = len(LOB_OFF_AXIS)
    # landmarks: every act in the record's quotes for each man; November in the strip below
    LM = []
    for b in BL:
        LM.append(('ca', b['role_date'], 'tri', ACCD, f'cosponsors {b["bill"]}', f'bills.tsv {b["bill"]}'))
    LM += [('ca', '2026-07-09', 'tri', ACCD, 'introduces H.R. 9624', 'pages/bill-119hr9624-rh.html')]
    for qid in CRAW_ACTS:
        LM.append(('ca', Q[qid]['date'], 'plus', ACCD, Q[qid]['venue'], f'quotes.tsv {qid}'))
    for qid in HIMES_ACTS:
        LM.append(('ha', Q[qid]['date'], 'plus', NAVY, Q[qid]['venue'], f'quotes.tsv {qid}'))
    for r in REPS:
        LM.append(('an', r['posted'], 'doc', MUT, f'lobbying report naming Crawford’s bills ({r["registrant"].title()})', f'reports.tsv {r["uuid"]}'))
    LM.append(('an', Q['A2']['date'], 'star', MUT, 'partnership with Nvidia announced', 'quotes.tsv A2'))
    LM.append(('an', Q['A1']['date'], 'star', MUT, 'Heck urges passage of the three bills', 'quotes.tsv A1'))
    LM.append(('ev', '2026-11-03', 'flag', INK, 'Election Day', 'general election, Nov. 3, 2026'))
    LM.append(('ev', '2026-12-01', 'down', INK, 'Huang’s transcribed interview', 'quotes.tsv D1'))
    LM.sort(key=lambda x: x[1])
    main = [l for l in LM if l[1] < NOV0]
    strip = [l for l in LM if l[1] >= NOV0]
    assert all(l[0] != 'ev' for l in main)
    for (ln, d, kind, col, what, src), s in zip(main, _stack(main, X)):
        yy = lanes[ln] - 1 + ([0, -8, -16, -24] if ln == 'an' else [0, -8, 8, -16])[s]
        svg.append(mark(kind, X(d), yy, RLM, col))
        MARKS.append(['landmark', ln, d, '', kind, src, '0.00', 'main', f'{X(d):.1f}', f'{yy:.1f}', f'{RLM}'])
    # the November pointer at the right edge of the acts lanes
    svg.append('</svg>')
    # ---- the November strip
    W2, H2 = Wd, 88   # v11: 4 px shorter (height; the Nov. row's added words)
    x0, x1 = L, Wd - 16
    XS = lambda d: x0 + (x1 - x0) * ((D(d) if isinstance(d, str) else d) - D(NOV0)).days / (D(NOV1) - D(NOV0)).days
    l2 = {'ca': 20, 'ha': 35, 'an': 50, 'ev': 65}   # v10: 2 px tighter (height)
    sv = [f'<svg width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}" font-family="Inter" font-size="{FS}">']
    for dd in (1, 5, 10, 15, 20, 25):
        x = XS(f'2026-11-{dd:02d}')
        sv.append(f'<line x1="{x:.1f}" y1="8" x2="{x:.1f}" y2="{H2 - 18}" stroke="#EEEBE2" stroke-width="0.8"/>')
        sv.append(f'<text x="{x:.1f}" y="{H2 - 5}" text-anchor="middle" fill="{MUT}" font-weight="{700 if dd == 1 else 400}">{"Nov. 1" if dd == 1 else dd}</text>')
    xd = XS('2026-12-01')
    sv.append(f'<line x1="{xd:.1f}" y1="8" x2="{xd:.1f}" y2="{H2 - 18}" stroke="#EEEBE2" stroke-width="0.8"/><text x="{xd:.1f}" y="{H2 - 5}" text-anchor="end" fill="{MUT}" font-weight="700">Dec. 1</text>')
    lanes_draw(sv, l2, x0, x1, one=True)
    sl = _stack(strip, XS, 8.0)
    for (ln, d, kind, col, what, src), s in zip(strip, sl):
        yy = l2[ln] + [0, -8, 8, -16][s]
        sv.append(mark(kind, XS(d), yy, 3.8, col))
        MARKS.append(['landmark', ln, d, '', kind, src, '0.00', 'november', f'{XS(d):.1f}', f'{yy:.1f}', '3.8'])
    # labels in the strip: each sits beside its own mark, on its own lane, never on a gift lane
    xl = XS(Q['D3']['date'])
    # v9 (audit-r4 read_s): the label starts at its own mark, date first, with a leader line down to the Nov. 4 cross
    sv.append(f'<line x1="{xl:.1f}" y1="{l2["ca"] - 9:.1f}" x2="{xl:.1f}" y2="{l2["ca"] - 4.6:.1f}" stroke="{INK}" stroke-width="0.8" data-leader="nov4"/>'
              f'<text x="{xl - 3:.1f}" y="{l2["ca"] - 11:.1f}" font-weight="600" fill="{INK}" data-mark-x="{xl:.1f}">Nov. 4: first joint letter</text>')
    xh = XS(Q['A1']['date'])
    sv.append(f'<text x="{xh - 7:.1f}" y="{l2["an"] + 3.5:.1f}" text-anchor="end" font-weight="600" fill="{INK}" data-mark-x="{xh:.1f}">Heck, Nov. 22</text>')
    xe = XS('2026-11-03')
    sv.append(f'<text x="{xe + 9:.1f}" y="{l2["ev"] + 3.5:.1f}" font-weight="600" fill="{INK}" data-mark-x="{xe:.1f}">Election Day</text>')
    xi = XS('2026-12-01')
    sv.append(f'<text x="{xi - 8:.1f}" y="{l2["ev"] + 3.5:.1f}" text-anchor="end" font-weight="600" fill="{INK}" data-mark-x="{xi:.1f}">Interview, Dec. 1</text>')
    sv.append('</svg>')
    lg = ('<div class="lgd">'
          f'<span>gift to his: {icon("circle", ACC)} campaign</span><span>{icon("ring", ACC)} joint fundraising committee</span><span>{icon("bull", NAVY)} leadership PAC</span>'
          f'<span>{icon("square", INK, 3.8)} Anthropic’s PAC (day it reported sending)</span><span>{icon("diamond", INK, 3.8)} lobbyist, Anthropic’s firm</span>'
          f'<span>{icon("hex", INK, 3.8)} lobbyist or firm PAC, Nvidia’s firm (card {PG["who"]})</span><span>{icon("star", MUT)} Anthropic statement</span>'
          f'<span>{icon("tri", ACCD)} Crawford: chip-export bill cosponsored; H.R. 9624 introduced</span><span>{icon("flag", INK)} election</span><span>{icon("down", INK)} interview</span>'
          f'<span>{icon("plus", NAVY)} letter, statement, interview (selected)</span><span>{icon("doc", MUT)} Anthropic report naming Crawford’s bills</span>'
          '</div>')
    def offax():   # v10 (audit-r5 read_s-005; brief): say which counted lobbyists' gifts fall before the axis
        if not LOB_OFF_AXIS:
            return ''
        fn = {'TIBER CREEK GROUP': 'Tiber Creek Group', 'BALLARD PARTNERS': 'Ballard Partners', 'THORN RUN PARTNERS': 'Thorn Run Partners',
              'BROWNSTEIN HYATT FARBER SCHRECK, LLP': 'Brownstein Hyatt Farber Schreck', 'NAVIGATORS GLOBAL LLC (FORMERLY DC NAVIGATORS, LLC)': 'Navigators Global'}
        assert all(D(r['gift_date']) < d0 for r in LOB_OFF_AXIS)
        its = '; '.join(f'{NAME[r["member"]]}: {usd(float(r["usd"]))} in {r["gift_date"][:4]} from a {"lobbyist" if r["split"] != "firm PAC" else "firm PAC"} at '
                        f'{"Nvidia" if r["side"] == "nvidia" else "Anthropic"}’s firm {fn[r["firm"]]}' for r in LOB_OFF_AXIS)
        return f'<div class="note" style="margin:3px 13px 0;line-height:1.38">Lobbyists’ gifts before the axis are not drawn ({its}).</div>'
    occ = 'at a Politico summit, on the administration’s conflict with Anthropic'   # terms.tsv (MeriTalk page)
    assert all(t['found'] == 'yes' for t in TERMS if t['term'].startswith('Himes May 12'))
    rec = [('2025-05-16', 'plus', NAVY, 'Himes and others back limits on Nvidia chip exports'),
           (Q['A2']['date'], 'star', MUT, 'Anthropic–Nvidia partnership announced'),
           ('2025-12-19', 'plus', ACCD, f'Crawford: “{Q["C1"]["quote"].split(" they need")[0].replace("We must ", "")} …”'),   # v7: cut shorter (height), ellipsis kept
           (Q['H2']['date'], 'plus', NAVY, f'Himes, {occ}: “{Q["H2"]["quote"]}”'),   # v12 (audit-r7 r7s-009): the tag dropped
           ('2026-07-09', 'tri', ACCD, 'Crawford introduces H.R. 9624 (card 3)'),
           ]
    dl = ''.join(f'<div class="dl"><span>{icon(k, c, 3.8)}</span><span class="d">{md(d)}</span><span>{esc(t)}</span></div>' for d, k, c, t in rec)
    MARKS.extend([['dated row', '', d, '', k, t, ''] for d, k, c, t in rec])
    def days(qids):
        return ', '.join(str(D(Q[q]['date']).day) for q in qids)
    nk = (f'<div class="dl"><span>{icon("plus", ACCD, 3.8)}</span><span class="d">Nov. 2026</span><span>'
          f'Crawford: {D(Q["D3"]["date"]).day}, {D(Q["D4"]["date"]).day} letters to Huang; {D(Q["J1"]["date"]).day} letter to {PPL["Howard Lutnick"]["title_as_printed"]} Howard Lutnick with Himes; '
          f'{days(["C3", "C4", "C6"])} remarks; {D(Q["C5"]["date"]).day} release that Huang will appear; {D(Q["D2"]["date"]).day} statement. '
          f'Himes: {days(["H3", "H4"])} interviews; {D(Q["H5"]["date"]).day} statement.</span></div>')
    MARKS.append(['dated row', '', NOV0, '', 'plus', 'November key', ''])
    rest = [g for g in G if not (W0 <= g['date'] <= W1)]
    rm = sorted({g['date'][:7] for g in rest})
    rtxt = (f'{MON[int(rm[0][5:]) - 1]}–{MON[int(rm[-1][5:]) - 1]} {rm[-1][:4]}' if len(rm) > 1 and rm[0][:4] == rm[-1][:4] else f'{MON[int(rm[0][5:]) - 1]} {rm[0][:4]}')
    head = (f'{pct0(F["win_share"])} of the {usd(F["pair_usd"])} came {md(F["win_first"], False)}–{md(F["win_last"])}; '
            f'{usd(F["pair_usd"] - F["win_usd"])} in {rtxt}')   # v2 (audit A21): the gifts' timing only; v7 (audit-r3): kept; no election framing
    def pday(a, first=False):   # v8: counted from the PAC's own reports, line by line (tables/anthropac_days.tsv)
        n, m, o = int(a['gifts_that_day']), int(a['members_that_day']), int(a['gifts_to_other_committees'])
        twice = int(a['gifts_to_members']) - m
        tw = " (one twice)" if twice == 1 else f" ({twice} twice)" if twice else ""
        if o == 0:
            return f'{n}{" gifts" if first else ""} on {md(a["pac_date"], False)}, all to members: {NAME[a["member"]]} (received {md(a["recipient_date"], False)}) and {m - 1} others{tw}'
        # v12 (audit-r7 r7s-010): "and 46 gifts on Sept. 25: one to Himes (...), the rest to 42 other members and 3 other committees"
        nm_ = sum(1 for x in APDAYS if x['pac_date'] == a['pac_date'] and x['member_bioguide'] == RK[a['member']]['bioguide'])
        assert n == nm_ + (int(a['gifts_to_members']) - nm_) + o
        return (f'{"" if first else "and "}{n} gifts on {md(a["pac_date"], False)}: {NUMW.get(nm_, nm_)} to {NAME[a["member"]]} (received {md(a["recipient_date"], False)}), '
                f'the rest to {m - 1} other members{tw} and {o} other committees')
    pac = ('Anthropic’s PAC lists ' + pday(APD[0], True) + '; ' + '; '.join(pday(a) for a in APD[1:]) + f'. Nvidia’s PAC: none through {md(F["nvpac_through"], False)}.')
    body = (f'<div class="box chart"><div class="sec in">Gifts from {EMPP}</div>{"".join(svg)}'
            f'<div class="sec in" style="margin-top:4px">November 2026, day by day: acts and dates</div>{"".join(sv)}{lg}{offax()}'
            f'<div style="padding:0 13px"><div class="mini">The dated record</div>{dl}{nk}'
            f'<div class="note">Of the shaded {usd(F["win_usd"])}, {usd(sum(float(g["usd"]) for g in win if g["member"] == "crawford"))} went to Crawford and '
            f'{usd(sum(float(g["usd"]) for g in win if g["member"] == "himes"))} to Himes. {pac} '
            f'The chairmen’s first joint letter (dated {md(Q["D3"]["date"], False)}) cites “{esc(Q["L2"]["quote"])} …” and asks about Huang’s “{esc(Q["L3"]["quote"])},” '   # v12 (audit-r7 r7s-003)
            f'a Megaspeed executive (a Singapore company, per The Hill); Himes did not sign it.</div></div></div>')
    foot = ('<b>A person’s gift is that person’s own money. A record shows dates, not a motive.</b><br>'
            f'Sources: FEC reports (on file Nov. 26, 2026); lobbying reports and lobbyists’ own reports; committee releases; MeriTalk; posts on X. {FOOT}.')
    return page(PG['axis'], 'The record on one axis', head, body, foot), head


# ---------------- card 5: in their own words on Huang, Nvidia, Lutnick
def card5():
    def qrow(qid, cls, who, lead='', trail=''):
        q = Q[qid]
        return f'<div class="q {cls}"><span class="who">{md(q["date"])} · {esc(who)}</span>“{lead}{esc(q["quote"])}{trail}”<span class="w">{esc(q["venue"])}</span></div>'
    body = (qrow('H3', 'a', 'Himes, on Huang') + qrow('C4', 'c', 'Crawford, on Nvidia') +   # v7 (audit-r3 ruling): Huang and Nvidia first, Lutnick second
            f'<div class="mini">On {PPL["Howard Lutnick"]["title_as_printed"]} Howard Lutnick</div>' +
            qrow('J1', 'a', 'Both, to Lutnick') + qrow('C3', 'c', 'Crawford, on blaming Lutnick') + qrow('H4', 'a', 'Himes, on Lutnick', '… ', ' …') +

            f'<div class="note">Of their posts collected {md(F["posts_first"], False)}–{md(F["posts_last"])}, '
            f'{F["crawford_posts_hit"]} of Crawford’s {F["crawford_posts"]} name Huang, Nvidia, chips or Lutnick ({F["crawford_posts_hit_own"]} his own, the rest reposts); '
            f'{F["himes_posts_hit"]} of Himes’s {F["himes_posts"]} ({F["himes_posts_hit_own"]} his own). Before the inquiry both had backed limits on chip exports to China (card {PG["axis"]}).</div>')
    h3, c4 = Q['H3']['quote'], Q['C4']['quote']
    s1, s2 = 'wants to sell chips to China, and he has advocated for his right to do so', 'possibly against the interests of the United States'   # v9 (audit-r4): his words, not a paraphrase
    s3, s4 = 'potential security breach with Nvidia has been a glaring example', 'a careful look'
    assert all(x in h3 for x in (s1, s2, 'advocated')) and all(x in c4 for x in (s3, s4, 'China’s access to American compute'))
    assert f'{s1}, {s2}' in h3
    head = (f'Himes said Huang “{s1}, {s2}”; Crawford wrote that the “{s3}” of why China’s access to American compute needs “{s4}”')   # v7 (audit-r3 ruling)
    foot = ('<b>A record shows dates, not a motive.</b><br>Sources: NPR (KUNC transcript); CBS Face the Nation transcript; The Hill (via AOL); committee releases; posts on X. '
            f'{FOOT}.')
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
    out += (f'<div class="gv" style="border-top:1.5px solid #E1DCD0"><span class="g">{F["pair_people"]} people, {F["pair_gifts"]} gifts'
            f'</span><span class="a">{usd(F["pair_usd"])}</span></div>')   # v12 (r7 height rule): the Nvidia sentence moved to card 1, where it stands in full (room for the METR words)
    ncu = sum(float(r['usd']) for r in NC)
    nct = NC[0] if NC else None
    extra = ''
    if nct:
        extra = (f'<div class="gv z"><span class="g">Not counted: one more giver → Crawford'   # v2 (audits A29, A30): no name, no address basis
                 f'<i>{len(NC)} gifts, {md(nct["date"])}, employer filed as “{esc(nct["employer_on_this_line"])}”, {METR_WHAT}.</i></span><span class="a">{usd(ncu)}</span></div>')
    head = (f'One of the {F["pair_people"]} givers, Peter Lofgren, gave {usd(F["lof_usd"])} of the {usd(F["pair_usd"])} ({pct0(F["lof_share"])}) in {F["lof_gifts"]} gifts on '
            f'{"one day" if F["lof_days"] == 1 else str(F["lof_days"]) + " days"} to Crawford’s joint fundraising committee; '
            f'{"none of it is yet reported as passed on" if F["jfc_passed_on"] == 0 else usd(F["jfc_passed_on"]) + " is reported as passed on"}')   # v6 (audit-r2): moved to card 2; no act beside the gift
    body = (f'<div class="box"><div class="sec">Every counted gift, by giver</div>{out}{extra}</div>'
            f'{lobby_box()}')
    return page(PG['who'], 'Who gave', head, body), head


# v9: lobbyists' gifts, both companies, by one rule (tables/lobbyists_both.tsv; each line confirmed on the filings, tables/lobby_confirm.tsv)
LCF = rd('lobby_confirm.tsv')
METR_WHAT = 'a separate AI-evaluation nonprofit'   # v12 (audit-r7 r7s-008): pages/metr-about.html: “METR (pronounced “meter”) is a nonprofit that studies the most advanced AI agents”; “Model Evaluation and Threat Research” (checked in checks.py C122)
TOC = {'CRAWFORD FOR CONGRESS': 'campaign', 'HIMES FOR CONGRESS': 'campaign', 'RURAL AMERICA COUNTS PAC': 'leadership PAC'}


def lobby_box():
    fn = {'NAVIGATORS GLOBAL LLC (FORMERLY DC NAVIGATORS, LLC)': 'Navigators Global', 'BALLARD PARTNERS': 'Ballard Partners', 'TIBER CREEK GROUP': 'Tiber Creek Group',
          'BROWNSTEIN HYATT FARBER SCHRECK, LLP': 'Brownstein Hyatt Farber Schreck', 'THORN RUN PARTNERS': 'Thorn Run Partners'}
    def cell(k, sd):
        ls = sorted([r for r in LCF if r['member'] == k and r['side'] == sd], key=lambda r: r['gift_date'])
        t = LBT[(k, sd)]
        assert abs(sum(float(r['usd']) for r in ls) - float(t['usd'])) < 0.005
        parts = []
        for f in sorted({r['firm'] for r in ls}, key=lambda f: -sum(float(r['usd']) for r in ls if r['firm'] == f)):
            fl = [r for r in ls if r['firm'] == f]
            nm = [r for r in fl if r['split'] == 'named']
            who = (f'{nm[0]["giver"].title()} (named)' if nm else
                   ('a lobbyist and the firm’s PAC' if any(r['split'] == 'firm PAC' for r in fl) else 'a lobbyist' if len({r['giver'] for r in fl}) == 1 else f'{len({r["giver"] for r in fl})} lobbyists'))
            yrs = sorted({r['gift_date'][:4] for r in fl})
            one = len({r['firm'] for r in ls}) == 1
            pre = [r for r in fl if r['gift_date'] < '2024-01-01']   # v11 (audit-r6 read_s): the 2023 part and the part since 2024, each in dollars
            yrs_ = (f'; {usd(sum(float(r["usd"]) for r in pre))} in {"–".join(sorted({r["gift_date"][:4] for r in pre}))}, '
                    f'{usd(sum(float(r["usd"]) for r in fl if r["gift_date"] >= "2024-01-01"))} since 2024') if pre and len(pre) < len(fl) else (f', {"–".join(yrs[::len(yrs) - 1])}' if len(yrs) > 1 else '')
            parts.append(f'{fn[f]}: {who}' + ('' if one else f', {usd(sum(float(r["usd"]) for r in fl))}') + yrs_)
        basis = ''   # v11: the split is in the firm's own words above
        return f'<td><b>{usd(float(t["usd"]))}</b><span class="nm">{esc("; ".join(parts) + basis)}</span></td>'
    rows = ''.join(f'<tr><td><b>{NAME[k]}</b></td>{cell(k, "anthropic")}{cell(k, "nvidia")}</tr>' for k in ('crawford', 'himes'))
    lob = {r['giver'] for r in LCF if r['split'] != 'firm PAC'}; lob_named = {r['giver'] for r in LCF if r['split'] == 'named'}
    nw = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven'}
    return ('<div class="box"><div class="sec">Lobbyists and firm PACs, one rule for both companies</div>'
            f'<table class="lb"><thead><tr><th></th><th>Anthropic’s firms</th><th>Nvidia’s firms</th></tr></thead><tbody>{rows}</tbody></table>'
            f'<div class="note">Not in the totals; rule: card {PG["src"]}. “Named”: on the firm’s filings for that company that quarter; {nw[len(lob) - len(lob_named)]} of the {nw[len(lob)]} lobbyists '
            f'were not, and firms lobby for many clients. {LOBLIM} Lobbyists’ reports Jan. 2023–June 2026 (July–Dec. 2026 not due until Jan. 30, 2027); {COVTXT}.</div></div>')


# ---------------- card 7: sources and method
def card7():
    # v9: the repository's lobbyists' figures for Crawford equal this set's from 2024 (Anthropic's firms: Keiser + Ballard; Nvidia's: Tiber Creek from 2024)
    assert abs(rcn('BALLARD') + rcn('NAVIGATORS') - F['lob_crawford_anthropic_from2024_usd']) < 0.01 and abs(rcn('TIBER') - F['lob_crawford_nvidia_from2024_usd']) < 0.01
    src = [
        ('Money', f'Gifts from {EMPP}: each gift’s own filing names Anthropic as employer, in the reports of each member’s campaign, joint fundraising committee and leadership PAC '
                  f'(FEC, on file Nov. 26, 2026). All {F["pair_people"]} givers filed as employees: employer Anthropic (one filing spells it “ANTRHOPIC”) and an occupation there. '
                  f'Ranks are among the {F["house_n"]} serving House members on the same count. Refunds are left out; none here. '
                  f'Nvidia, counted the same way: no gift from people who list it as their employer in the five committees’ {F["nv_filings"]} filings (48-hour notices included) '
                  f'or in the gifts passed on through ActBlue and WinRed, through {md(F["nv_through"])}; the same search finds the Anthropic gifts. '
                  f'Nvidia’s PAC (NVIDIA Corporation Employees Federal PAC), registered {md(F["nvpac_reg"])}, lists no gift to anyone in its one report (through {md(F["nvpac_through"], False)}). '
                  f'Gifts from lobbyists and firm PACs (card {PG["who"]}), one rule for both companies: the giver is a lobbyist at a firm registered to lobby for the company on the gift’s date, '
                  f'or that firm’s PAC, and the gift goes to one of the member’s own committees; read from the lobbyists’ own reports (Jan. 2023–June 2026) or, '
                  f'where no item matches, the {COVTXT.replace("committees’", "committees’ own")}; a firm PAC’s gift is dated by the PAC’s own report; never added to the totals. '
                  f'Himes for Congress’s July–Sept. 2025 report also carries two memo lines for Steven Bills, dated {md(D8(MEMO[1]["date"]))}, moving '
                  f'{usd(float(MEMO[2]["usd"]))} of his {usd(float(MEMO[0]["usd"]))} gift from one 2026 election, the party convention, to another, the general election'
                  f'; they net to zero and change no total. The report “{RPT_TITLE}” (github.com/kevinnbass/huang-three-chairmen-ties, draft of {RPT_DATE}) '
                  f'gives the same {usd(rcn("employees"))} in gifts to Crawford from {EMPP}, the same lobbyists’ gifts to him (it counts from 2024, so Tiber Creek Group’s are '
                  f'{usd(rcn("TIBER"))}) and {usd(rcn("Responsible Innovation"))} from the PAC of Americans for Responsible Innovation, a group that is not Anthropic, its employees or its lobbyists, so not counted here.'),
        ('The interview', 'Date and form as the committees state them: House Intelligence and Foreign Affairs releases of Nov. 17 (“transcribed interviews”; Huang Dec. 1, '
                          'Nvidia’s general counsel Dec. 2) and Nov. 23 (“as previously planned”). It is closed; no notice on the House calendar is cited.'),
        ('Bills', f'Bill status files (govinfo) give roles and dates. Himes’s {len(HBR)} bills were searched for in the filings by number, related bill and title (Anthropic) and by number and related bill (Nvidia); the same search finds Crawford’s bills. The counts are of Senate lobbying reports filed for Anthropic and Nvidia that name the bill or its Senate companion, '
                  f'on file through {md(F["reports_through"])}; the {F["census_n"]} saved filings for Anthropic ({F["census_ld2"]} lobbying reports, { {1: "one", 2: "two", 3: "three"}.get(F["census_amd"], F["census_amd"]) } of them an amendment, and {F["census_ld1"]} registrations) were searched for H.R. 9624, S. 4615 and H.R. 2683 '
                  f'(control: {F["census_6875_control"]} name H.R. 6875). Nvidia’s reports are counted once each, in their latest version (an amended report replaces its original).'),
        ('Words', 'Each quotation checked word for word against the saved page or the post as collected; a cut is marked “…”. Posts: a collection of '
                  f'members’ posts on X, {md(F["posts_first"], False)}–{md(F["posts_last"])}, each read in full.'),
        ('Committee', f'Members from the public congress-legislators committee file (the unitedstates project on GitHub), saved Nov. 29, 2026: {F["com_n"]} voting members and one delegate.'),   # v8: the two definitions stay on card 1, where the terms are first used
        ('Limits', f'A gift is the giver’s own money, not the company’s. {SUB200} A contribution is not a vote. A lobbying report names a bill, not a position or the office contacted. '
                   'A record shows dates, not a motive.'),
    ]
    body = '<div class="box">' + ''.join(f'<div class="src"><b>{esc(a)}.</b> {esc(b)}</div>' for a, b in src) + '</div>'
    foot = f'Sources: as listed above; every cited page is kept with the set, each with its sha256 checksum. {FOOT}.'
    return page(PG['src'], 'Sources and method', 'What was counted, and how', body, foot), 'What was counted, and how'


RCN = rd('reconcile_chairmen_repo.tsv')
RPT_TITLE = next(t['phrase'] for t in TERMS if t['term'] == 'chairmen report').split(':')[0]   # README title, as printed (main clause)
RPT_DATE = 'Nov. 30, 2026' if next(t['phrase'] for t in TERMS if t['term'] == 'chairmen report date') == 'fourth version (Nov 30, 2026)' else None
assert RPT_DATE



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
        x = csv.writer(f, delimiter='\t', lineterminator='\n'); x.writerow(['what', 'lane_or_member', 'date', 'usd', 'shape', 'source', 'x_shift_days', 'svg', 'x', 'y', 'r']); x.writerows([m + [''] * (11 - len(m)) for m in MARKS])
    with open(OUT / 'facts.tsv', 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n'); x.writerow(['fact', 'value'])
        x.writerows([[k, v if not isinstance(v, float) else f'{v:.6f}'] for k, v in F.items()])
    # pair summary for the combined set
    ps = []
    for k, nm, party, st in (('crawford', 'Rick Crawford', 'R', 'AR'), ('himes', 'Jim Himes', 'D', 'CT')):
        gs = [g for g in G if g['member'] == k]
        bills_named = [b['bill'] for b in BL if b['member'] == k and int(b['anthropic_reports_either']) > 0]   # v11: named in a report (H.R. 6322 is not)
        chip_all = [b['bill'] for b in BL if b['member'] == k]
        ps.append([k, RK[k]['bioguide'], nm, party, st, 'House Permanent Select Committee on Intelligence', {'crawford': 'Chairman', 'himes': 'Ranking Member'}[k],
                   f'{F[k + "_usd"]:.2f}', RK[k]['rank_counted'], RK[k]['printed_rank_text'], F[k + '_people'], F[k + '_gifts'], F[k + '_first'], F[k + '_last'], f'{F[k + "_largest"]:.2f}',
                   f'{F[k + "_campaign"]:.2f}', f'{F[k + "_joint"]:.2f}', f'{F[k + "_leadership"]:.2f}', f'{oth(k, "AnthroPAC"):.2f}', f'{F["lob_" + k + "_anthropic_usd"]:.2f}',
                   F[k + '_posts'], F[k + '_posts_hit'], F[k + '_posts_hit_own'], F['posts_first'], F['posts_last'],
                   0, len(bills_named), '; '.join(bills_named), F['c_reports'] if k == 'crawford' else 0, F[k + '_com_rank'], F['com_n'], '2026-12-01 (transcribed interview, closed; committees’ Nov. 17 release)',
                   # v9 (brief D): like-for-like Nvidia figures and both companies' lobbyists, so the combined set compares the same things
                   NVS[k]['nvidia_usd'], NVS[k]['nvidia_people'], NVS[k]['reports_through'], NVPAC['gift_usd'], F['nvpac_through'],
                   f'{F["lob_" + k + "_anthropic_usd"]:.2f}', f'{F["lob_" + k + "_anthropic_named_usd"]:.2f}', f'{F["lob_" + k + "_nvidia_usd"]:.2f}', f'{F["lob_" + k + "_nvidia_named_usd"]:.2f}',
                   f'{F["lob_" + k + "_anthropic_from2024_usd"]:.2f}', f'{F["lob_" + k + "_nvidia_from2024_usd"]:.2f}',
                   f'gifts from 2023-01-01; LD-203s to 2026-06-30; committees’ reports and 48-hour notices on file 2026-11-30, coverage to {F["lob_" + k + "_cov_from"]}..{F["lob_" + k + "_cov_to"]} by committee',
                   # v10 (brief B/D): the v2 measurement's bases, so other sets compare like with like
                   f'{F["lob_" + k + "_anthropic_own_usd"]:.2f}', f'{F["lob_" + k + "_nvidia_own_usd"]:.2f}', f'{F["lob_" + k + "_anthropic_own2024_usd"]:.2f}', f'{F["lob_" + k + "_nvidia_own2024_usd"]:.2f}',
                   f'{F["lob_" + k + "_anthropic_firmpac_usd"]:.2f}', f'{F["lob_" + k + "_nvidia_firmpac_usd"]:.2f}', 'lobbyists-both-20261130 v2 (tables/by_member.tsv, gifts.tsv)',
                   # v11 (brief B1): every chip-export bill he sponsors or cosponsors, named or not, and how many any Nvidia report names
                   len(chip_all), '; '.join(chip_all), sum(1 for b in BL if b['member'] == k and int(b['nvidia_reports_either']) > 0), 'special/chip-bills-gap-20261130/leaders.tsv'])
    with open(T / 'pair_summary.tsv', 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n')
        x.writerow(['key', 'bioguide', 'name', 'party', 'state', 'committee', 'post', 'counted_usd', 'rank', 'rank_text', 'givers', 'gifts', 'first_date', 'last_date', 'largest_gift',
                    'to_campaign', 'to_joint', 'to_leadership_pac', 'anthropac_usd', 'lobbyist_usd', 'posts_collected', 'posts_huang_nvidia_chips_lutnick', 'of_which_own',
                    'posts_from', 'posts_to', 'bills_named_sponsored', 'bills_named_cosponsored', 'bills_named_list', 'anthropic_reports_naming_them', 'rank_on_committee',
                    'committee_voting_members', 'hearing', 'nvidia_employees_usd', 'nvidia_employees_people', 'nvidia_reports_through', 'nvpac_gifts_usd', 'nvpac_through',
                    'lobbyists_anthropic_firms_usd', 'lobbyists_anthropic_named_usd', 'lobbyists_nvidia_firms_usd', 'lobbyists_nvidia_named_usd',
                    'lobbyists_anthropic_firms_usd_from_2024', 'lobbyists_nvidia_firms_usd_from_2024', 'lobbyists_window',
                    'lobbyists_anthropic_firms_usd_lobbyist_reports_only', 'lobbyists_nvidia_firms_usd_lobbyist_reports_only',
                    'lobbyists_anthropic_firms_usd_from_2024_lobbyist_reports_only', 'lobbyists_nvidia_firms_usd_from_2024_lobbyist_reports_only',
                    'lobbyists_anthropic_firm_pac_usd', 'lobbyists_nvidia_firm_pac_usd', 'lobbyists_measurement',
                    'chip_export_bills_n', 'chip_export_bills_list', 'chip_export_bills_named_by_nvidia_n', 'chip_export_bills_source'])
        x.writerows(ps)
    for i, head, _ in text:
        print(i, head)


if __name__ == '__main__':
    main()
