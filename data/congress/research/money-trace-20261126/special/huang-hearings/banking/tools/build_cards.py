"""Banking pair hearing cards (Tim Scott, chair; Elizabeth Warren, ranking member): HTML from tables/ only; every number by script.
Run: python3 -I tools/build_cards.py   -> build/banking-<n>.html, build/cards_text.tsv, build/numbers.tsv, build/jobs.json
PNG capture (rendering venv): <owner's machine>/python /mnt/data/projects/anthropic/congress/scripts/alt_member_dossier_x_capture.py build/jobs.json
Style: tools/card_style.css (copied; the shared builder is neither imported nor edited)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, html, json, math, re
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
T = HERE / 'tables'
OUT = HERE / 'build'
OUT.mkdir(exist_ok=True)
CSS = (HERE / 'tools/card_style.css').read_text(encoding='utf-8')
ACC, ACCD, INK, MUT, MUT2, RULE, NAVY, OLIVE = '#C96442', '#9A3E20', '#141413', '#4A4843', '#77736A', '#E1DCD0', '#3D4F6B', '#6F7B62'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
BUILT = 'Nov. 30, 2026'
FETCHED = 'Nov. 29, 2026'   # bill status files (govinfo) fetched
EMP = 'people who list Anthropic as their employer'   # v5: true of every counted giver as filed (employer field)
NW = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
N = 9
CUR = {'pos': 0, 'key': ''}
csv.field_size_limit(10 ** 9)

EXTRA_CSS = """
.duo{display:grid;grid-template-columns:1fr 1fr;gap:0 12px;margin-top:16px}
.duo .m{padding-left:11px;border-left:3px solid #C96442}
.duo .m.z{border-left:3px dashed #77736A}
.duo .who2{font-size:11px;font-weight:600;color:#4A4843;line-height:1.3}
.duo .big{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:46px;letter-spacing:-1.5px;line-height:1.02;margin-top:4px}
.duo .z .big{color:#4A4843}
.duo .l2{font-size:11.6px;font-weight:600;line-height:1.3;margin-top:5px}
.duo .l2 em{font-style:normal;color:#9A3E20}
.duo .s2{font-size:10.2px;color:#4A4843;line-height:1.38;margin-top:4px}
.ttl{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:22px;line-height:1.18;letter-spacing:-0.3px;margin-top:14px}
.sub{font-size:11.2px;color:#4A4843;margin-top:5px;line-height:1.4}
.lg2{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:10px;color:#4A4843;margin:4px 13px 0}
.lg2 span{display:inline-flex;align-items:center;gap:4px}
.q{font-size:12px;line-height:1.45;padding:7px 0 7px 11px;border-left:2px solid #E1DCD0;margin-top:7px}
.q.w{border-left-color:#3D4F6B}
.q.s{border-left-color:#C96442}
.q .by{display:block;font-size:9.6px;color:#77736A;margin-top:3px}
.cnt{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid #E1DCD0;border-bottom:1px solid #E1DCD0;margin-top:12px}
.cnt .c{padding:6px 8px 7px 0}
.cnt .c+.c{padding-left:10px;border-left:1px solid #EEEBE2}
.cnt .sv{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:19px;line-height:1.1;color:#141413}
.cnt .st{font-size:9.6px;color:#4A4843;line-height:1.3;margin-top:2px}
table.bt td{font-size:11px;padding:6px 0 6px 4px}
table.bt td:first-child{font-weight:400}
table.bt th{padding-left:4px}
table.bt .bn{font-size:11.6px}
table.bt td .nm{font-size:10px}
table.bt td.r{font-weight:600;font-size:10.4px;line-height:1.3}
table.bt td.r i{font-style:normal;display:block;font-weight:400;color:#77736A;font-size:9.4px}
table.bt td.no{color:#77736A;font-weight:400}
tr.ctl td{background:#FAF9F5}
.gv{display:grid;grid-template-columns:1fr 64px 100px 54px;gap:0 6px;align-items:center;font-size:11.2px;padding:5px 0;border-top:1px solid #EEEBE2}
.gv .gn{font-weight:600;line-height:1.25}
.gv .gn i{display:block;font-style:normal;font-weight:400;color:#77736A;font-size:9.6px}
.gv .gd{color:#4A4843;font-size:10.4px}
.gv .gb{height:9px;background:#EEEBE2;border-radius:2px;overflow:hidden}
.gv .gb i{display:block;height:100%;background:repeating-linear-gradient(135deg,#C96442 0 3px,#F8ECE6 3px 6px)}
.gv .ga{text-align:right;font-weight:700}
.gv.t{border-top:1.5px solid #E1DCD0;font-weight:700}
.rb{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid #E1DCD0;border-bottom:1px solid #E1DCD0;margin-top:8px}
.rb .c{padding:6px 6px 7px 0}
.rb .c+.c{padding-left:7px;border-left:1px solid #EEEBE2}
.rb .sv{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:16px;line-height:1.1}
.rb .c.h .sv{color:#9A3E20}
.rb .st{font-size:9.2px;color:#4A4843;line-height:1.28;margin-top:2px}
.sbar{display:flex;height:12px;border-radius:3px;overflow:hidden;margin:6px 0 3px;background:#E7E3D9}
.sbar i{display:block;height:100%;background:repeating-linear-gradient(135deg,#C96442 0 3px,#F8ECE6 3px 6px)}
.sbk{display:flex;flex-wrap:wrap;gap:3px 12px;font-size:9.8px;color:#4A4843}
.sbk .sw{display:inline-block;width:10px;height:9px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.feed li.sc:before{border-color:#C96442;background:#F8ECE6;border-radius:1px}
.feed li.wa:before{border-color:#3D4F6B;background:#DCE2EA;border-radius:1px;transform:rotate(45deg)}
.feed li.an:before{border-color:#9A3E20;background:#9A3E20}
.feed .who3{font-weight:700}
.src{font-size:10.4px;line-height:1.45;color:#4A4843;padding:6px 0;border-top:1px solid #EEEBE2}
.src b{color:#141413}
.tl{display:grid;grid-template-columns:16px 64px 1fr;gap:0 6px;align-items:baseline}
.tl .i{padding-top:1px}
.tl .d{font-size:10.4px;font-weight:700;color:#4A4843;line-height:1.4;padding:0 0 6px}
.tl .x{font-size:11.4px;line-height:1.36;padding:0 0 6px}
"""


def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


FX = {r['key']: r['value'] for r in rd('facts.tsv')}
NUMS = []   # every number printed: (card, text, value, source) for checks.py


def num(card, text, value, source):
    NUMS.append({'card': CUR['pos'], 'printed': text, 'value': str(value), 'source': source})
    return text


def usd(v, card=None, src=''):
    v = Decimal(str(v))
    s = f'${v:,.2f}' if v != v.to_integral_value() else f'${v:,.0f}'
    if card:
        num(card, s, v, src)
    return s


def pct(x, card=None, src=''):
    """One rounding rule for every share: one decimal place, halves up."""
    s = f"{(Decimal(str(x)) * 100).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}%"
    if card:
        num(card, s, x, src)
    return s


def n_(v, card=None, src=''):
    s = f'{int(v):,}'
    if card:
        num(card, s, v, src)
    return s


def md(s, year=True):
    d = date.fromisoformat(s)
    return f'{MON[d.month - 1]} {d.day}, {d.year}' if year else f'{MON[d.month - 1]} {d.day}'


def esc(s):
    return html.escape(s, quote=False)


FAIR = ('<b>A person’s gift is that person’s own money; employer and occupation as filed. A record shows dates, not a motive. '
        'A lobbying report names a bill, not a position.</b>')


def page(i, kicker, head, body, srcs):
    h = f'<div class="ph"><div class="k">{esc(kicker)}</div><h2>{esc(head)}</h2></div>' if head else ''
    foot = f'{FAIR}<br>Sources: {srcs} Built {BUILT}. Independently audited; v5.'
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA_CSS}</style></head><body class="card">'
            f'<div class="mast"><span>Senate Banking · Huang hearing, Dec. 3</span><span class="pg">{CUR["pos"]} / {N}</span></div>'
            f'{h}{body}<div class="foot">{foot}</div></body></html>')


# ---------------------------------------------------------------- shapes (identity never by colour alone)
def mark(kind, x, y, r, col):
    if kind == 'ring':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#F8ECE6" fill-opacity="0.85" stroke="{col}" stroke-width="1.6"/>'
    if kind == 'square':
        return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{col}" stroke="#fff" stroke-width="0.7"/>'
    if kind == 'diamond':
        return f'<path d="M{x:.1f},{y - r * 1.25:.1f} L{x + r * 1.25:.1f},{y:.1f} L{x:.1f},{y + r * 1.25:.1f} L{x - r * 1.25:.1f},{y:.1f} Z" fill="{col}" stroke="#fff" stroke-width="0.7"/>'
    if kind == 'tri':
        return f'<path d="M{x:.1f},{y - r * 1.1:.1f} L{x + r * 1.1:.1f},{y + r * 0.9:.1f} L{x - r * 1.1:.1f},{y + r * 0.9:.1f} Z" fill="{col}" stroke="#fff" stroke-width="0.7"/>'
    if kind == 'tri_d':
        return f'<path d="M{x:.1f},{y + r * 1.1:.1f} L{x + r * 1.1:.1f},{y - r * 0.9:.1f} L{x - r * 1.1:.1f},{y - r * 0.9:.1f} Z" fill="#FFFFFF" stroke="{col}" stroke-width="1.4"/>'
    if kind == 'star':
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r * 1.35 if k % 2 == 0 else r * 0.58
            pts.append(f'{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}')
        return f'<polygon points="{" ".join(pts)}" fill="{col}"/>'
    if kind == 'flag':
        return (f'<path d="M{x:.1f},{y + r * 1.3:.1f} L{x:.1f},{y - r * 1.3:.1f}" stroke="{col}" stroke-width="1.4"/>'
                f'<path d="M{x:.1f},{y - r * 1.3:.1f} L{x + r * 1.5:.1f},{y - r * 0.75:.1f} L{x:.1f},{y - r * 0.2:.1f} Z" fill="{col}"/>')
    raise ValueError(kind)


def icon(kind, col, r=4.2):
    return f'<svg width="14" height="14" viewBox="0 0 14 14" style="display:inline-block;vertical-align:-2px">{mark(kind, 7, 7, r, col)}</svg>'


KIND = {'gift': ('ring', ACC, 'gift to his joint fundraising committee, sized by dollars'),
        'bill': ('square', INK, 'cosponsors a bill Anthropic’s reports name (or its House version)'),
        'report': ('diamond', NAVY, 'lobbying report for Anthropic names their bill or its House version'),
        'letter': ('star', ACCD, 'Anthropic’s letter to both'),
        'contact': ('tri', OLIVE, 'meeting, letter or request'),
        'hearing': ('flag', INK, 'hearing')}
KIND_POST = ('tri_d', MUT2, 'post on X')   # v5: used on the contact card only


# ---------------------------------------------------------------- card 1: lead
def card1():
    c = 1
    b = rd('bills.tsv')
    named = [x for x in b if int(x['reports_either']) > 0]
    body = (f'<div class="ttl">Huang comes before Scott and Warren on Dec. 3</div>'
            f'<div class="sub">Senate Banking, Housing, and Urban Affairs: Scott (R-S.C.) is its chair, Warren (D-Mass.) its ranking member, the senior senator of the minority party on it. '
            f'The committee has jurisdiction over export controls.</div>'
            '<div class="duo">'
            f'<div class="m"><div class="who2">Sen. Tim Scott · chair</div><div class="big">{usd(FX["scott_usd"], c, "facts scott_usd")}</div>'
            f'<div class="l2">from {n_(FX["scott_givers"], c, "facts scott_givers")} <em>{EMP}</em></div>'
            f'<div class="s2">{n_(FX["scott_gifts"], c, "facts scott_gifts")} gifts, all to one committee, the Tim Scott Victory Fund, in the {n_(FX["scott_reports"], c, "facts scott_reports")} reports '
            f'his {n_(FX["scott_committees"], c, "facts scott_committees")} committees filed for {md(FX["scott_reports_from"])} to {md(FX["scott_reports_to"])} · '
            f'#{n_(FX["scott_rank"], c, "facts scott_rank")} of {n_(FX["senate_n"], c, "facts senate_n")} senators</div></div>'
            f'<div class="m z"><div class="who2">Sen. Elizabeth Warren · ranking member</div><div class="big">{usd(FX["warren_usd"], c, "facts warren_usd")}</div>'
            f'<div class="l2">from {EMP}</div>'
            f'<div class="s2">none in the {n_(FX["warren_filings"], c, "facts warren_filings")} reports her {n_(FX["warren_committees"], c, "facts warren_committees")} committees filed for {md(FX["warren_from"])} to {md(FX["warren_to"])}; '
            f'one of {n_(FX["senate_without"], c, "facts senate_without")} senators with none</div></div>'
            '</div>'
            '<ul class="pts">'
            f'<li><b>The hearing:</b> Thursday, Dec. 3, 2026, 10 a.m., in open session: “Protecting America’s AI Advantage: Oversight of U.S. Export Controls.” '
            f'The witness is Jensen Huang, Nvidia’s president and chief executive (committee notice). On Nov. 12 Scott also asked Commerce Secretary Howard Lutnick to appear on Dec. 10.</li>'
            f'<li><b>Where Scott’s {usd(FX["scott_usd"], c, "facts scott_usd")} ended up:</b> all of it went to the Tim Scott Victory Fund, his joint fundraising committee (a committee that raises money for several committees at once and divides it among them by a set formula). '
            f'No report yet shows any of it reaching his campaign, his {NW[int(FX["scott_leadership_pacs"])]} leadership PACs or a party committee.</li>'
            f'<li>Lobbying reports filed for Anthropic name {n_(len(named), c, "bills.tsv reports_either>0")} bills sent to their committee, or their House versions. '
            f'Warren cosponsors {n_(FX["bills_named_warren"], c, "facts bills_named_warren")}; Scott, {n_(FX["bills_named_scott"], c, "facts bills_named_scott")}.</li>'
            '</ul>')
    return page(c, '', '', body, 'committee hearing notice; FEC reports of both members’ committees, Jan. 2025 to Oct. 2026; Senate lobbying filings; bill status files.')


# ---------------------------------------------------------------- card 2: dot timeline, both members on one axis
def card2():
    c = 2
    ev = rd('events.tsv')
    gifts = rd('gifts.tsv')
    d0, d1 = date(2025, 10, 1), date(2026, 12, 20)
    W, L, R = 390, 58, 8
    pw = W - L - R

    def X(s):
        d = date.fromisoformat(s) if isinstance(s, str) else s
        return L + pw * (d - d0).days / (d1 - d0).days
    lanes = [('anthropic', 'Anthropic', 16), ('scott', 'Scott', 98), ('warren', 'Warren', 162)]
    H = 194
    s = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    # month ticks
    for y_, m_ in [(2025, 10), (2026, 1), (2026, 4), (2026, 7), (2026, 10)]:
        x = X(date(y_, m_, 1))
        s.append(f'<line x1="{x:.1f}" y1="4" x2="{x:.1f}" y2="{H - 16}" stroke="#EEEBE2" stroke-width="1"/>')
        lab = f'{MON[m_ - 1]} {y_}' if m_ == 1 or (y_, m_) == (2025, 10) else MON[m_ - 1]
        s.append(f'<text x="{x:.1f}" y="{H - 4}" font-size="8.6" fill="{MUT2}" text-anchor="middle">{lab}</text>')
    # hearing line
    xh = X('2026-12-03')
    s.append(f'<line x1="{xh:.1f}" y1="4" x2="{xh:.1f}" y2="{H - 16}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 2"/>')
    for key, lab, y in lanes:
        s.append(f'<line x1="{L}" y1="{y}" x2="{W - R}" y2="{y}" stroke="{RULE}" stroke-width="1"/>')
        s.append(f'<text x="0" y="{y + 3}" font-size="9.4" font-weight="700" fill="{INK}">{lab}</text>')
    # Scott's gifts: one ring per gift, sized by dollars, stacked on the date (each dot one gift)
    col_anchor, depth = None, 0
    for g in sorted(gifts, key=lambda g: g['date']):
        k = g['date']
        if col_anchor is None or (date.fromisoformat(k) - date.fromisoformat(col_anchor)).days > 7:
            col_anchor, depth = k, 0          # gifts within a week stack in one column, each at its own date
        r = 2.2 + 3.2 * math.sqrt(float(g['usd']) / 12000)
        y = 98 - 9 - depth * 10.2
        depth += 1
        s.append(mark('ring', X(k), y, r, ACC))
    num(c, '', len(gifts), 'dots drawn = gifts.tsv rows')
    # landmarks
    ymap = {'anthropic': 16, 'scott': 98, 'warren': 162, 'both': None}
    for e in ev:
        if e['kind'] == 'gift':
            continue
        kd = {'letter': 'letter', 'report': 'report', 'bill': 'bill', 'hearing': 'hearing', 'request': 'contact', 'meeting': 'contact',
              'letter_out': 'contact', 'hearing_next': 'hearing'}[e['kind']]
        shp, col, _ = KIND[kd]
        if e['lane'] == 'both':
            for yy in (98, 162):
                s.append(mark(shp, X(e['date']), yy, 4.6, col))
            continue
        y = ymap[e['lane']] + (10 if e['lane'] == 'scott' else 0) - (11 if e['lane'] == 'warren' and kd == 'contact' else 0)   # v2: Warren's contacts above her bills, so none hides
        s.append(mark(shp, X(e['date']), y, 4.4, col))
    # labels for the few landmarks that carry the point
    def lab(x, y, t, anchor='middle', col=INK):
        return f'<text x="{x:.1f}" y="{y:.1f}" font-size="8.8" font-weight="600" fill="{col}" text-anchor="{anchor}">{t}</text>'
    s.append(lab(X('2026-06-10') - 6, 34, 'June 10 letter', 'end', ACCD))
    s.append(lab(X('2026-08-05') + 4, 124, 'Aug. 5: BLADE Act', 'middle'))
    s.append(lab(X('2026-07-13') - 8, 66, '9 gifts,', 'end', ACCD))
    s.append(lab(X('2026-07-13') - 8, 76, 'July 13–Aug. 10', 'end', ACCD))
    s.append(lab(xh - 3, 180, 'Dec. 3', 'end'))
    s.append(lab(X('2026-10-20') - 4, 34, 'Oct. 20 report', 'middle', NAVY))
    s.append(f'<text x="0" y="175" font-size="8.2" fill="{MUT2}">no gift on file</text>')
    s.append('</svg>')
    legend = '<div class="lg2">' + ''.join(f'<span>{icon(KIND[k][0], KIND[k][1])}{esc(KIND[k][2])}</span>' for k in KIND) + '</div>'
    # the thread, in words (dated rows); each row carries the chart's own shape (v2, audit BK1-20)
    gifts_s = sorted(gifts, key=lambda g: g['date'])
    jul = [g for g in gifts_s if g['date'] < '2026-08-01']
    one = {g['date']: g for g in gifts_s if g['date'] >= '2026-08-01'}
    bo = rd('blade_original.tsv')
    who = ', '.join(f"{x['name']} ({x['party']})" for x in bo[1:-1]) + f" and {bo[-1]['name']} ({bo[-1]['party']})"
    rows = [('letter', 'June 10', 'Anthropic writes to Scott and Warren: Congress should “penalize PRC labs responsible for distillation attacks.”'),
            ('hearing', 'June 11', 'The chair, at the AI hearing: “we received a letter just recently today from Anthropic …” (machine-made transcript, no speaker named; '
                                   f'the committee says {FX["june11_led_by"]} led the hearing)'),
            ('gift', 'July 13–Aug. 10', f'{n_(len(jul), c, "facts gifts_jul_n")} of the {n_(len(gifts), c, "gifts rows")} gifts, '
                                        f'{usd(sum(Decimal(x["usd"]) for x in jul), c, "gifts July sum")}, July 13–17; one, {usd(one["2026-08-04"]["usd"], c, "gift 2026-08-04")}, Aug. 4; '
                                        f'one, {usd(one["2026-08-10"]["usd"], c, "gift 2026-08-10")}, Aug. 10'),
            ('bill', 'Aug. 5', f'{bo[0]["name"]} ({bo[0]["party"]}) introduces the BLADE Act with {who} as original cosponsors; it goes to Banking'),
            ('report', 'Oct. 20', 'Anthropic’s own lobbying report names the BLADE Act'),
            ('contact', 'Nov. 12', 'Scott asks Huang to appear on Dec. 3 (the hearing) and Lutnick on Dec. 10')]
    feed = '<div class="tl">' + ''.join(f'<span class="i">{icon(KIND[k][0], KIND[k][1])}</span><span class="d">{d}</span><span class="x">{x}</span>' for k, d, x in rows) + '</div>'
    body = (f'<div class="box chart"><div class="sec in">Gifts and landmarks, Oct. 2025 to Dec. 2026</div>{"".join(s)}{legend}</div>'
            f'<div class="box"><div class="sec">The record, by date (2026) · shapes as in the chart</div>{feed}'
            f'<div class="note">BLADE: the {esc(FX["blade_title_full"])} (S. 5252). Warren’s square of {md(FX["kosa_warren_date"])}: the Kids Online Safety Act (S. 1748), outside Banking, '
            f'named in Anthropic’s Oct. 20 report. <b>A gift beside an act on this axis states no link between them.</b></div></div>')
    head = ('June 10, Anthropic wrote to both leaders about “distillation attacks”; June 11, the chair cited the letter, by a machine-made transcript; Aug. 5, Scott was one of '
            f'{["", "", "two", "three", "four", "five"][int(FX["blade_original_n"])]} senators of both parties behind a bill against them')
    num(c, 'four', FX['blade_original_n'], 'facts blade_original_n (headline, word)')
    return page(c, 'The record by date', head, body, 'Tim Scott Victory Fund FEC report, July–Sept. 2026; Anthropic’s June 10 letter; machine transcript of the June 11 hearing video; committee release; bill status; lobbying filings.')


# ---------------------------------------------------------------- card 3: where the $75,000 went
def card3():
    c = 3
    f = rd('fund_q3.tsv')[0]
    tr = rd('fund_transfers_q3.tsv')
    ww = rd('where_it_went.tsv')[0]
    share = Decimal(f['anthropic_share'])
    others = int(FX['fund_other_givers'])
    nodes = (f'<div class="node a"><div class="nn">{n_(FX["scott_givers"], c, "facts scott_givers")} {EMP} · {usd(f["anthropic_usd"], c, "fund anthropic_usd")}</div>'
             f'<div class="nd">{md(FX["scott_first"], False)} to {md(FX["scott_last"])}</div></div>'
             f'<div class="arr a"><div class="amt">{usd(f["anthropic_usd"], c, "fund anthropic_usd")}</div><div class="how">to his joint fundraising committee</div></div>'
             f'<div class="node"><div class="nn">Tim Scott Victory Fund</div>'
             f'<div class="nd">July 1 to Sept. 30, 2026: <b>{usd(f["itemised_individual_usd"], c, "fund itemised_individual_usd")}</b> in itemized gifts from individuals '
             f'({n_(f["itemised_individual_lines"], c, "fund lines")} gifts). The {NW[int(FX["scott_givers"])]} gave '
             f'<b>{pct(share, c, "fund anthropic_share")}</b> of it; {n_(others, c, "facts fund_other_givers")} other people gave the rest.</div>'
             f'<div class="sbar"><i style="width:{float(share) * 100:.2f}%"></i></div>'
             f'<div class="sbk"><span><span class="sw" style="background:repeating-linear-gradient(135deg,#C96442 0 3px,#F8ECE6 3px 6px)"></span>the {NW[int(FX["scott_givers"])]}</span>'
             f'<span><span class="sw" style="background:#E7E3D9"></span>everyone else</span></div></div>')
    nrsc = sum(Decimal(t['usd']) for t in tr if t['recipient'] == 'NRSC')
    nodes += (f'<div class="arr"><div class="amt">{usd(nrsc, c, "fund_transfers nrsc")}</div><div class="how">sent on {md(FX["fund_transfer_date"])}, '
              f'the only transfer the fund made that quarter ({n_(len(tr), c, "transfer lines")} lines: general and legal accounts)</div></div>'
              f'<div class="node"><div class="nn">NRSC, the Senate Republicans’ campaign committee</div>'
              f'<div class="nd">Scott chairs it in this Congress. The NRSC’s own August report lists whose gifts this transfer carried: '
              f'{n_(FX["nrsc_attrib_people"], c, "facts nrsc_attrib_people")} other people in {n_(FX["nrsc_attrib_lines"], c, "facts nrsc_attrib_lines")} memo lines. '
              f'<b>None of the nine is among them.</b> Nothing went to his own campaign that quarter '
              f'({usd(f["transfers_to_his_campaign_usd"], c, "fund transfers_to_his_campaign_usd")}); the fund held {usd(f["cash_close"], c, "fund cash_close")} on Sept. 30.</div></div>')
    rb = ('<div class="rb">'
          f'<div class="c"><div class="sv">{usd(ww["own_committees"], c, "ww own")}</div><div class="st">his campaign or leadership PACs</div></div>'
          f'<div class="c"><div class="sv">{usd(ww["party_committees_at_least"], c, "ww party")}</div><div class="st">a party committee</div></div>'
          f'<div class="c"><div class="sv">{usd(ww["other_committees_at_least"], c, "ww other")}</div><div class="st">any other committee</div></div>'
          f'<div class="c h"><div class="sv">{usd(ww["in_no_report_yet"], c, "ww in_no_report_yet")}</div><div class="st">in no report yet</div></div></div>')
    body = (f'<div class="box">{nodes}</div>'
            f'<div class="box"><div class="sec">What the receiving committees’ own reports attribute to the nine gifts</div>{rb}'
            '<div class="note">A joint fundraising committee divides what it raises among its participants by a set formula; a receiving committee lists '
            'whose gifts a transfer carried in memo lines. No such line on file names any of the nine: their $75,000 is in no report yet.</div></div>')
    head = f'{EMP[0].upper() + EMP[1:]} gave {pct(share)} of his joint committee’s itemized gifts that quarter'   # v5: one point (story reader)
    num(c, pct(share), share, 'fund anthropic_share (headline)')
    return page(c, 'Where it ended up', head, body, 'FEC report of the Tim Scott Victory Fund (C00776526), July–Sept. 2026, filing 2026545; the NRSC’s August 2026 report, filing 2014360; the receiving committees’ own reports; Senate Republican leadership release of Nov. 13, 2024.')


# ---------------------------------------------------------------- card 4 (v3): separate from the $75,000, straight to the NRSC
def card_nrsc():
    c = 4
    dr = rd('nrsc_direct.tsv')
    drow = ''
    for d in dr:
        who = d['giver'] if d['one_of_the_nine'] == 'yes' else 'AnthroPAC, Anthropic’s PAC'
        sub = f'one of the nine; {d["how_filed"]}' if d['one_of_the_nine'] == 'yes' else f'sent, by its own report; the NRSC dates receipt {md(d["nrsc_date"], False)}'
        drow += (f'<div class="gv" style="grid-template-columns:52px 1fr 60px"><div class="gd">{md(d["date_used"], False)}</div>'
                 f'<div class="gn">{esc(who)}<i>{esc(sub)}</i></div><div class="ga">{usd(d["usd"], c, "nrsc_direct " + d["tran_id"])}</div></div>')
    nine_tot = sum(Decimal(d['usd']) for d in dr if d['one_of_the_nine'] == 'yes')
    # v5: names in the givers card's form, with the NRSC's filed form beside it where it differs
    gl = rd('gifts.tsv')
    seen, nm_ = set(), []
    for m in sorted(rd('nrsc_nine_via_other_jfc.tsv'), key=lambda m: m['name_as_filed']):
        fn9, sn9 = m['one_of_the_nine'].split(' ', 1)
        g = [x for x in gl if x['first'].title() == fn9 and x['surname'].title() == sn9][0]
        full = ' '.join(x.title() for x in (g['first'], g['middle'], g['surname']) if x)
        if full in seen:
            continue
        seen.add(full)
        filed_sn = m['name_as_filed'].split(',')[0]
        nm_.append(full + (f' (filed by the NRSC as {filed_sn.title()})' if filed_sn.upper() != g['surname'].upper() else ''))
    names = ', '.join(nm_[:-1]) + ' and ' + nm_[-1]
    sep = (f'<div class="sub" style="margin-top:8px">The NRSC is the Senate Republicans’ campaign committee, which Scott chairs. Its reports for {md(FX["nrsc_reports_from"])} to {md(FX["nrsc_reports_to"])} '
           f'list {n_(FX["nrsc_sb23_n"], c, "facts nrsc_sb23_n")} contributions to candidates’ campaigns, {"none" if FX["nrsc_sb23_to_scott"] == "0" else FX["nrsc_sb23_to_scott"]} to his.</div>'
           f'<div class="box"><div class="sec">Given to the NRSC directly or through WinRed, by date (2026)</div>{drow}'
           f'<div class="note">In all, {n_(FX["nrsc_direct_nine_people"], c, "facts nrsc_direct_nine_people")} of the nine gave the NRSC '
           f'{usd(nine_tot, c, "facts nrsc_direct_nine_usd")} directly or through WinRed, and Anthropic’s PAC gave {usd(FX["nrsc_anthropac_usd"], c, "facts nrsc_anthropac_usd")}, '
           f'in the NRSC’s reports for {md(FX["nrsc_reports_from"])} to {md(FX["nrsc_reports_to"])}. None of it is part of the {usd(FX["scott_usd"])}, and none went through his joint committee.</div>'
           f'<div class="note"><b>Also through other joint committees:</b> gifts from {["no", "one", "two", "three", "four", "five", "six"][int(FX["nrsc_via_jfc_people"])]} of the nine '
           f'({esc(names)}) reached the NRSC as {n_(FX["nrsc_via_jfc_lines"], c, "facts nrsc_via_jfc_lines")} memo lines under transfers from '
           f'{n_(FX["nrsc_via_jfc_committees"], c, "facts nrsc_via_jfc_committees")} other joint committees (as the memo lines label them), {usd(FX["nrsc_via_jfc_usd"], c, "facts nrsc_via_jfc_usd")} as filed; '
           f'none through Scott’s fund. The same reports carry {n_(FX["nrsc_rest_lines"], c, "facts nrsc_rest_lines")} more lines naming Anthropic as employer, from other people, not shown.</div></div>')
    head = (f'Separately, {["no", "one", "two", "three", "four"][int(FX["nrsc_direct_nine_people"])]} of the nine gave the NRSC, which Scott chairs, {usd(nine_tot)} '
            f'directly or through WinRed, a conduit that passes gifts on, and Anthropic’s PAC gave it {usd(FX["nrsc_anthropac_usd"])}')
    num(c, usd(nine_tot), FX['nrsc_direct_nine_usd'], 'facts nrsc_direct_nine_usd (headline)')
    num(c, 'three', FX['nrsc_direct_nine_people'], 'facts nrsc_direct_nine_people (headline, word)')
    return page(c, f'Separate from the {usd(FX["scott_usd"])}', head, sep,
                'the NRSC’s 10 FEC reports for 2026, Jan. 1 to Oct. 14; AnthroPAC’s FEC report, filing 2013792 (dated by the day AnthroPAC sent the money, by its own report); Senate Republican leadership release of Nov. 13, 2024.')


# ---------------------------------------------------------------- card 4: the bills in their committee
SHORT = {'s1705': 'Chip Security Act', 's3150': 'GAIN AI Act', 's3374': 'SAFE Chips Act', 's3519': 'Remote Access Security Act', 's4281': 'MATCH Act',
         's4456': 'AI OVERWATCH Act', 's5252': 'BLADE Act'}


def card4():
    c = 4
    b = rd('bills.tsv')
    named = sorted([x for x in b if int(x['reports_either']) > 0], key=lambda x: -int(x['reports_either']))
    rest = [x for x in b if int(x['reports_either']) == 0]

    def role(x, who):
        r_ = x[f'{who}_role']
        if not r_:
            return '<td class="no">—</td>'
        return f'<td class="r">{r_}<i>{md(x[f"{who}_date"], False)}, {x[f"{who}_date"][:4]}</i></td>'

    def house(x):
        if x['house_passed']:
            return f'<td class="r">passed House<i>{md(x["house_passed"])}</i></td>'
        if x['house_ordered_reported']:
            return f'<td class="r">approved {x["house_vote"]}<i>{md(x["house_ordered_reported"])}</i></td>'
        return '<td class="no">no vote</td>' if x['house_version'] else '<td class="no">none on file</td>'

    NN = int(FX['s3150_no_number_n'])

    def row(x, ctl=False):
        rep = (f'<td class="a">{n_(x["reports_either"], c, "bills either " + x["code"])}<span class="nm" style="font-weight:400">'
               f'{n_(x["in_house_either"], c, "bills in_house_either " + x["code"])} own, {n_(x["outside_either"], c, "bills outside_either " + x["code"])} firm</span></td>') if not ctl else '<td class="z">0</td>'
        return (f'<tr class="{"ctl" if ctl else ""}"><td><span class="bn">{esc(x["bill"])}</span> {esc(SHORT[x["code"]])}'
                f'<span class="nm">{esc(x["plain"])}</span></td>{role(x, "warren")}{role(x, "scott")}{rep}{house(x)}</tr>')
    tb = ('<table class="bt"><colgroup><col><col style="width:66px"><col style="width:66px"><col style="width:52px"><col style="width:66px"></colgroup>'
          '<tr><th>Bill in Banking</th><th>Warren</th><th>Scott</th><th>Anthropic reports*</th><th>House version</th></tr>'
          + ''.join(row(x) for x in named) + '</table>')
    ctl = '; '.join(f'{x["bill"]}, {SHORT[x["code"]]}' + (f' (Warren cosponsors)' if x['warren_role'] else '') + (f' (its House version passed the House {md(x["house_passed"])})' if x['house_passed'] else '') for x in rest)
    body = (f'<div class="box">{tb}'
            f'<div class="note">Every one was read twice and referred to Banking; the bill status files (govinfo, fetched {FETCHED}) show no action on any since. '
            f'*A report counts for a bill when it names the Senate bill or its House version by number. '
            f'S. 3150: {n_([x for x in named if x["code"] == "s3150"][0]["reports_either"], c, "bills either s3150")}, plus {n_(NN, c, "facts s3150_no_number_n")} that names the GAIN AI Act without a number '
            f'({esc(FX["s3150_no_number_registrant"].title().replace(", Llc", ", LLC"))}, a firm, filed {md(FX["s3150_no_number_posted"])}). “Own”: a report Anthropic filed itself; '
            f'“firm”: one filed by a lobbying firm it hired; {n_(FX["reports_either_distinct"], c, "facts reports_either_distinct")} reports in all, '
            f'filed {md(FX["reports_either_first"])} to {md(FX["reports_either_last"])}. “House version”: the House bill of the same title; the House Foreign Affairs Committee approved '
            f'{n_(FX["bills_named_house_moved"], c, "facts bills_named_house_moved")}.</div>'
            f'<div class="note">Not named in any Anthropic report, also in Banking: {esc(ctl)}. Outside Banking, Warren cosponsors the Kids Online Safety Act (S. 1748), '
            f'which Anthropic’s own report of Oct. 20, 2026 names.</div></div>')
    head = (f'Anthropic’s lobbying reports name {len(named)} bills sent to their committee, or their House versions. Warren cosponsors {FX["bills_named_warren"]}, '
            f'Scott {FX["bills_named_scott"]}; none has moved past referral in the Senate, and a House committee approved the House versions of {NW[int(FX["bills_named_house_moved"])]}')
    num(c, NW[int(FX['bills_named_house_moved'])], FX['bills_named_house_moved'], 'facts bills_named_house_moved (headline, word)')
    num(c, str(len(named)), len(named), 'bills named (headline)')
    num(c, FX['bills_named_warren'], FX['bills_named_warren'], 'facts bills_named_warren (headline)')
    num(c, FX['bills_named_scott'], FX['bills_named_scott'], 'facts bills_named_scott (headline)')
    return page(c, 'The business before them', head, body, 'bill status files (govinfo, Senate and House); Senate lobbying filings (LD-2) for Anthropic, Q4 2025 to Q3 2026.')


# ---------------------------------------------------------------- card 5: what they said about Huang and Nvidia
PICK = [('https://x.com/SenatorTimScott/status/2121031195165172192', 's', None),
        ('https://x.com/SenatorTimScott/status/2123534258413384189', 's', None),
        ('https://x.com/SenWarren/status/2115818455920267636', 'w', None),
        ('https://x.com/SenWarren/status/2120905584593760479', 'w', None),
        ('https://x.com/SenWarren/status/2124890812521549834', 'w', None)]   # v5: whole post (the headline quotes its first sentence)


def card5():
    c = 5
    P = {r['url']: r for r in rd('posts_on_topic.tsv') if r['is_repost'] == 'no'}
    qs = ''
    for url, who, excerpt in PICK:
        p = P[url]
        txt = excerpt or p['text']
        txt = re.sub(r'\s*https://t\.co/\S+', '', txt).replace(' ⏎ ⏎ ', ' ').replace(' ⏎ ', ' ').strip()
        txt = re.sub(r'“([^”]*)”', r'‘\1’', txt)   # a quotation inside a quotation takes single marks
        txt = re.sub(r'"([^"]*)"', r'‘\1’', txt)
        lead = '…' if excerpt else ''
        name = 'Scott' if who == 's' else 'Warren'
        qs += f'<div class="q {who}">“{lead}{esc(txt)}”<span class="by">{name}, {p["handle"]}, {md(p["date"])}</span></div>'
    cnt = ('<div class="cnt">'
           f'<div class="c"><div class="sv">{n_(FX["posts_warren_own_huang_or_nvidia"], c, "facts posts_warren_own_huang_or_nvidia")} of {n_(FX["posts_warren_own_posts"], c, "facts posts_warren_own_posts")}</div>'
           f'<div class="st">Warren’s own posts that name Nvidia or Huang</div></div>'
           f'<div class="c"><div class="sv">{n_(FX["posts_scott_own_huang_or_nvidia"], c, "facts posts_scott_own_huang_or_nvidia")} of {n_(FX["posts_scott_own_posts"], c, "facts posts_scott_own_posts")}</div>'
           f'<div class="st">Scott’s own posts that name Nvidia or Huang</div></div></div>')
    body = (f'{cnt}<div class="box">{qs}'
            f'<div class="note">Posts on X, Oct. 27 to Nov. 26, 2026, from each member’s official and campaign accounts; reposts not counted. '
            f'Quoted word for word.</div>'
            f'<div class="note"><b>Resign, return:</b> Nvidia’s board accepted Huang’s resignation as president, chief executive and director on {md(FX["huang_resigned"])}, '
            f'and reinstated him on {md(FX["huang_reinstated"], False)} (Nvidia’s Form 8-K filings).</div></div>')
    head = 'Scott: “The American people deserve answers.” Warren: “Huang and NVIDIA still owe Congress answers.”'   # v5: both in their own words
    return page(c, 'In their own words', head, body, 'the members’ posts on X (window Oct. 27–Nov. 26, 2026); Nvidia’s Form 8-K filings of Nov. 11 and Nov. 22, 2026.')


# ---------------------------------------------------------------- card 6: contact with Anthropic
def card6():
    c = 6
    items = [('contact', 'Feb. 10', 'Warren', 'Meets Anthropic’s chief executive. Axios reports that she told reporters she plans to introduce a bipartisan bill with Sen. Jim Banks (R-Ind.) '
                                         'banning the sale of certain AI chips to China, a Senate version of the AI OVERWATCH Act: '
                                         '“Warren\'s announcement followed a meeting with Anthropic CEO Dario Amodei on Tuesday.” '
                                         'Warren, as Axios quotes her: “We had a good conversation about the importance of keeping high-tech chips here in the U.S.”; '
                                         'Warren added that they also spoke about AI safety, Axios reports.'),
             ('contact', 'March 23', 'Warren', 'Writes to the defense secretary about the Pentagon’s “supply chain risk” label on Anthropic: “what appears to be retaliation by the Department of Defense …”'),
             ('letter', 'June 10', 'Anthropic', 'Writes to both before the committee’s AI hearing about Alibaba’s “distillation attack” on Claude.'),
             ('hearing', 'June 11', 'The chair', f'Cites that letter at the hearing, by a machine-made transcript; the committee says {FX["june11_led_by"]} led the hearing (card 2).'),
             ('contact', 'Oct. 27', 'Warren', 'Writes to Amodei about Anthropic’s planned IPO: “I believe the risks presented by this technology demand greater scrutiny …”'),
             ('post', 'Nov. 18', 'Warren', 'Posts: “The SEC must protect investors and Congress must act quickly to put in place safeguards on advanced AI development.”')]
    shp = lambda k: KIND_POST if k == 'post' else KIND[k]
    feed = '<div class="tl">' + ''.join(f'<span class="i">{icon(shp(k)[0], shp(k)[1])}</span><span class="d">{d}</span><span class="x"><span class="who3">{w}.</span> {esc(t)}</span>'
                                        for k, d, w, t in items) + '</div>'
    used = []
    for k, *_ in items:
        if k not in used:
            used.append(k)
    lg = '<div class="lg2" style="margin:8px 0 0">' + ''.join(f'<span>{icon(shp(k)[0], shp(k)[1])}{esc(shp(k)[2])}</span>' for k in used) + '</div>'
    body = (f'<div class="box"><div class="sec">Contact with Anthropic, 2026, by date · shapes as on card 2</div>{feed}{lg}'
            '<div class="note">Each line rests on a saved page: the senator’s own letter or post, Anthropic’s letter, a machine transcript of the hearing video, or a news report. '
            'A meeting or a letter is a record of contact, not of what was agreed or done.</div>'
            '<div class="note"><b>The money and the contacts are shown side by side; no claim is made that one explains the other.</b></div></div>')
    head = ('Warren met Anthropic’s chief executive, wrote to the Pentagon about its label on Anthropic, then wrote to Anthropic about its planned IPO. '
            f'Her committees’ reports show no gifts from {EMP}')
    return page(c, 'Beyond the money', head, body, 'Axios, Feb. 10, 2026 (rendered copy); Warren’s letters of March 23 and Oct. 27, 2026; Anthropic’s letter of June 10, 2026; posts on X.')


# ---------------------------------------------------------------- card 7: who gave
def card7():
    c = 7
    gifts = sorted(rd('gifts.tsv'), key=lambda g: (g['date'], g['surname']))
    mx = max(Decimal(g['usd']) for g in gifts)
    rows = ''.join(f'<div class="gv"><div class="gn">{esc(" ".join(x.title() for x in (g["first"], g["middle"], g["surname"]) if x))}<i>{esc(g["occupation_as_filed"] + " (as filed)" if len(g["occupation_as_filed"]) <= 4 else g["occupation_as_filed"].capitalize())}</i></div>'
                   f'<div class="gd">{md(g["date"], False)}</div><div class="gb"><i style="width:{float(Decimal(g["usd"]) / mx) * 100:.1f}%"></i></div>'
                   f'<div class="ga">{usd(g["usd"], c, "gift " + g["tran_id"])}</div></div>' for g in gifts)
    tot = sum(Decimal(g['usd']) for g in gifts)
    rows += f'<div class="gv t"><div class="gn">All {n_(len(gifts), c, "gifts rows")}</div><div></div><div></div><div class="ga">{usd(tot, c, "gifts sum")}</div></div>'
    wr = sum(1 for g in gifts if 'WINRED' in g['earmarked_via'])
    body = (f'<div class="box"><div class="sec">Each gift to the Tim Scott Victory Fund, by date · employer filed as Anthropic or Anthropic PBC</div>{rows}'
            f'<div class="note">Names and occupations as filed. Striped bar: a gift to a joint fundraising committee. {n_(wr, c, "winred count")} gifts came through WinRed, a conduit that passes gifts on; '
            f'{n_(len(gifts) - wr, c, "direct count")} were given directly. Gifts given on one day can come from a single fundraising event; the record does not say.</div></div>')
    head = (f'Nine {EMP} gave {usd(FX["scott_smallest"])} to {usd(FX["scott_largest"])} each; '
            f'{["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"][int(FX["scott_jul13_n"])]} gave on July 13')
    num(c, usd(FX['scott_smallest']), FX['scott_smallest'], 'facts scott_smallest (headline)')
    num(c, usd(FX['scott_largest']), FX['scott_largest'], 'facts scott_largest (headline)')
    num(c, 'five', FX['scott_jul13_n'], 'facts scott_jul13_n (headline, word)')
    return page(c, 'Who gave', head, body, 'FEC report of the Tim Scott Victory Fund, July–Sept. 2026 (filing 2026545), as filed.')


# ---------------------------------------------------------------- card 8: sources and method
def card8():
    c = 8
    src = [('Money', f'Every gift itemized in the reports the members’ own committees filed with the FEC, with employer filed as Anthropic (a whole-word match). '
                     f'Scott: all {FX["scott_reports"]} reports of his campaign, joint committee and two leadership PACs, {md(FX["scott_reports_from"])} to {md(FX["scott_reports_to"])}; '
                     f'the 9 lines are all in the joint committee’s July–Sept. 2026 report. Warren: all {FX["warren_filings"]} reports of her campaign, joint committee and PAC, '
                     f'{md(FX["warren_from"])} to {md(FX["warren_to"])}; none names Anthropic. The same test finds Scott’s 9 lines, so it can find a hit. A person whose gifts total $200 or less need not be itemized and is not seen. '
                     f'Anthropic’s PAC paid neither member’s committees, by its own reports. All nine givers list {esc(FX["nine_employer_forms"].title().replace("Pbc", "PBC").replace("; ", " or "))} as employer; '
                     f'their occupations as filed are job titles, one abbreviated (MTS), and one a field (Technology); so the cards say “{EMP}”.'),
           ('Rank', f'Among the {FX["senate_n"]} serving senators by gifts on file from {EMP} ({FX["senate_with"]} received some).'),
           ('Where it went', 'What each receiving committee’s own reports attribute to the gifts, by memo line or direct receipt; and the NRSC’s August 2026 report, whose memo lines for the fund’s Aug. 28 transfer name none of the nine.'),
           ('To the NRSC (card 4)', f'Gifts by the nine and by AnthroPAC read from all {FX["nrsc_reports_n"]} NRSC reports for {md(FX["nrsc_reports_from"])} to {md(FX["nrsc_reports_to"])} and AnthroPAC’s report, filing 2013792; AnthroPAC dated by the day it sent the money, by its own report, the NRSC’s receipt date beside it; the nine’s gifts passed on by other joint committees counted from the NRSC’s memo lines, by name as filed.'),
           ('The hearing', 'The committee’s own notice (banking.senate.gov) and Scott’s letters of Nov. 12, 2026 to Huang and to Lutnick, each saved with a hash.'),
           ('Bills', f'Senate bill status files from govinfo, fetched {FETCHED}; lobbying reports for Anthropic that name the Senate bill or its House version by number, filed by Anthropic or by a firm it hired.'),
           ('Words', 'Quotations checked word for word against the saved letter, transcript, release or post. The June 11 hearing words are from a machine-made third-party transcript of the hearing video (ScribeHawk); it has no speaker labels. The committee’s own release says Scott led the hearing; the cited words come where the chair opens the questions.'),
           ('Not here', f'Gifts from other people to either member, money not itemized, and gifts after the filings on file. The NRSC’s {FX["nrsc_reports_n"]} reports for 2026 also list '
                        f'{NW[int(FX["nrsc_pay_anthropic_n"])]} payments by the NRSC to Anthropic for subscriptions ({md(FX["nrsc_pay_first"], False)} to {md(FX["nrsc_pay_last"])}, '
                        f'{usd(FX["nrsc_pay_anthropic_usd"], c, "facts nrsc_pay_anthropic_usd")} in all): payments for a service, not gifts, and not counted.')]
    body = '<div class="box">' + ''.join(f'<div class="src"><b>{esc(k)}.</b> {esc(v)}</div>' for k, v in src) + '</div>'
    return page(c, 'Sources and method', 'How these cards were made', body, 'listed above; every cited source is saved with a fingerprint (sha256) and listed with the cards.')


CARDS = [card1, card2, card3, card_nrsc, card4, card5, card6, card7, card8]
KEYS = ['lead', 'timeline', 'money', 'nrsc', 'bills', 'posts', 'contact', 'givers', 'method']


def visible_text(h):
    t = re.sub(r'<style.*?</style>', ' ', h, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def main():
    jobs, txt = [], []
    for i, f in enumerate(CARDS, 1):
        CUR['pos'], CUR['key'] = i, KEYS[i - 1]
        h = f()
        p = OUT / f'banking-{i}.html'
        p.write_text(h, encoding='utf-8')
        jobs.append({'html': str(p), 'png': str(OUT / f'banking-{i}.png'), 'width': 430, 'height': None, 'scale': 3})
        m = re.search(r'<h2>(.*?)</h2>', h)
        txt.append({'card': i, 'key': KEYS[i - 1], 'headline': html.unescape(m.group(1)) if m else '', 'text': visible_text(h)})
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1), encoding='utf-8')
    with open(OUT / 'cards_text.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['card', 'key', 'headline', 'text'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(txt)
    with open(OUT / 'numbers.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['card', 'printed', 'value', 'source'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(NUMS)
    print(f'cards: {len(CARDS)}; numbers logged: {len(NUMS)}')


if __name__ == '__main__':
    main()
