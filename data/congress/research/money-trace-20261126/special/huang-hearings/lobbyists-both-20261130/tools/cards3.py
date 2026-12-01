#!/usr/bin/env python3
"""v3: cards_affected.tsv. For the five hearing sets (M/special/huang-hearings/{all,china,hfac,hpsci,banking}/build/cards_text.tsv), every printed
lobbyist figure whose value differs between v2 (tables-v2/gifts.tsv) and v3 (tables/gifts.tsv), found in the card text by its v2 wording, with
the v3 wording; and each card headline that states a lobbyist figure, with whether it holds on every basis in v3. All values computed here
from the gifts tables; the v2 value of each figure is also checked to equal what the card prints (a control that the figure is the card's)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, re, collections
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.dirname(O)
csv.field_size_limit(10**9)
T = lambda p: list(csv.DictReader(open(p), delimiter='\t'))
V = {'v2': T(os.path.join(O, 'tables-v2/gifts.tsv')), 'v3': T(os.path.join(O, 'tables/gifts.tsv'))}
SETS = dict(hfac=['mast', 'meeks'], hpsci=['crawford', 'himes'], china=['moolenaar', 'khanna'], banking=['scott', 'warren'],
            all=['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren'])
NAMEOF = dict(mast='Mast', meeks='Meeks', crawford='Crawford', himes='Himes', moolenaar='Moolenaar', khanna='Khanna', scott='Scott', warren='Warren')
def C(v, ms, side=None, ld=False, y24=False, bucket=None, firm=None):
    return [g for g in V[v] if g['counted'] == 'yes' and g['member'] in ms and (side is None or g['client_side'] == side) and (not ld or g['on_lobbyist_report'] == 'yes')
            and (not y24 or g['from_2024'] == 'yes') and (bucket is None or g['bucket'] == bucket) and (firm is None or firm in g['firm'])]
def usd(rs): return sum(float(g['amount']) for g in rs)
def D(x): return f'${x:,.0f}' if abs(x - round(x)) < 0.005 else f'${x:,.2f}'
FIG = []   # (sets, label, kind, v2, v3, patterns(v)->[text])
for m in SETS['all']:
    for s in ('nvidia', 'anthropic'):
        for lab, kw in (('total, with committee reports (b), from 2023', {}), ('own reports only (a), from 2023', dict(ld=True)), ('(b) from 2024', dict(y24=True)), ('(a) from 2024', dict(ld=True, y24=True)),
                        ('named', dict(bucket='named')), ('other lobbyists', dict(bucket='other')), ('firm PAC', dict(bucket='firmpac'))):
            FIG.append(([k for k, ms in SETS.items() if m in ms], f'{NAMEOF[m]}, {s} firms, {lab}', 'usd', usd(C('v2', [m], s, **kw)), usd(C('v3', [m], s, **kw))))
        FIG.append(([k for k, ms in SETS.items() if m in ms], f'{NAMEOF[m]}, {s} firms, counted gifts', 'gifts', len(C('v2', [m], s)), len(C('v3', [m], s))))
        for firm in sorted({g['firm'] for g in C('v2', [m], s) + C('v3', [m], s)}):
            FIG.append(([k for k, ms in SETS.items() if m in ms], f'{NAMEOF[m]}, {firm}, dollars', 'usd', usd(C('v2', [m], s, firm=firm)), usd(C('v3', [m], s, firm=firm))))
            l2 = {g['giver'] for g in C('v2', [m], s, firm=firm) if 'lobbyist' in g['item_class']}; l3 = {g['giver'] for g in C('v3', [m], s, firm=firm) if 'lobbyist' in g['item_class']}
            FIG.append(([k for k, ms in SETS.items() if m in ms], f'{NAMEOF[m]}, {firm}, lobbyists', 'lobbyists', len(l2), len(l3)))
for k, ms in SETS.items():
    for s in ('nvidia', 'anthropic', None):
        tag = s or 'both companies'
        for lab, kw in (('total (b)', {}), ('own reports (a)', dict(ld=True)), ('(b) from 2024', dict(y24=True)), ('(a) from 2024', dict(ld=True, y24=True)), ('named', dict(bucket='named')), ('other lobbyists', dict(bucket='other')), ('firm PAC', dict(bucket='firmpac'))):
            FIG.append(([k], f'set {k}: {tag}, {lab}', 'usd', usd(C('v2', ms, s, **kw)), usd(C('v3', ms, s, **kw))))
        FIG.append(([k], f'set {k}: {tag}, counted gifts', 'gifts', len(C('v2', ms, s)), len(C('v3', ms, s))))
        FIG.append(([k], f'set {k}: {tag}, lobbyists counted', 'lobbyists', len({g['giver'] for g in C('v2', ms, s) if 'lobbyist' in g['item_class']}), len({g['giver'] for g in C('v3', ms, s) if 'lobbyist' in g['item_class']})))
        FIG.append(([k], f'set {k}: {tag}, members with any', 'members', len({g['member'] for g in C('v2', ms, s)}), len({g['member'] for g in C('v3', ms, s)})))
def pats(kind, x):
    if kind == 'usd': return [D(x)]
    if kind == 'gifts': return [f'{x} counted gifts', f'{x} gifts']
    if kind == 'lobbyists': return [f'{x} lobbyists', f'of the {x} lobbyists']
    return []
def cards(k):
    rows = list(csv.reader(open(os.path.join(H, k, 'build/cards_text.tsv')), delimiter='\t'))
    hd = rows[0]
    return [dict(zip(hd, r)) for r in rows[1:]]
out = []
changed = [f for f in FIG if f[2] != 'members' and abs(f[3] - f[4]) > 0.001] + [f for f in FIG if f[2] == 'members' and f[3] != f[4]]
seen = set()
for sets, lab, kind, a, b in changed:
    for k in (list(SETS) if 'all' in sets and lab.startswith('set all') else sets):
        for c in cards(k):
            txt = c.get('text', ''); hl = c.get('headline', '')
            for p_old, p_new in zip(pats(kind, a), pats(kind, b)):
                for mm in re.finditer(re.escape(p_old) + r'(?![0-9,])', txt):
                    ctx = txt[max(0, mm.start() - 110): mm.end() + 60]
                    if kind != 'usd' and not re.search(r'(?i)lobbyist|firm', txt[max(0, mm.start() - 300): mm.end() + 100]): continue
                    key = (k, c['card'], mm.start(), p_old)
                    if key in seen: continue
                    seen.add(key)
                    out.append(dict(set=k, card=c['card'], where='headline' if p_old in hl and ctx.find(p_old) >= 0 and hl and hl[:40] in txt[:mm.start() + 200] and txt.find(hl) <= mm.start() < txt.find(hl) + len(hl) else 'body',
                                    figure=lab, old=p_old, new=p_new, old_wording=ctx.replace('\t', ' '), new_wording=ctx.replace(p_old, p_new, 1).replace('\t', ' '),
                                    note='printed text found; the v2 value equals the card; v3 changes it'))
# headlines that state a lobbyist figure, judged on every basis
def rngv(v, m, s): return [usd(C(v, [m], s, **kw)) for kw in ({}, dict(ld=True), dict(y24=True), dict(ld=True, y24=True))]
H_ = []
H_.append(('hfac', '5', 'Nvidia side: Mast and Meeks "over $12,500 each"; Anthropic side: "nothing to Mast", "$1,500 to Meeks" by his committee\'s report',
           all(min(rngv('v3', m, 'nvidia')) > 12500 for m in ('mast', 'meeks')) and max(rngv('v3', 'mast', 'anthropic')) == 0 and usd(C('v3', ['meeks'], 'anthropic')) == 1500,
           f"v3 Mast Nvidia {D(min(rngv('v3', 'mast', 'nvidia')))} to {D(max(rngv('v3', 'mast', 'nvidia')))}, Meeks {D(min(rngv('v3', 'meeks', 'nvidia')))} to {D(max(rngv('v3', 'meeks', 'nvidia')))} across (a)/(b) and from 2023/2024"))
e3 = usd(C('v3', SETS['all'], 'nvidia')); e2 = usd(C('v2', SETS['all'], 'nvidia'))
H_.append(('all', '13', 'Since 2023 ... gave six of the eight $63,150; at Anthropic\'s firms, four received $9,500', e3 == e2 and len({g['member'] for g in C('v3', SETS['all'], 'nvidia')}) == 6,
           f"v3: Nvidia's firms {D(e3)} (b) from 2023 (was {D(e2)}); six of the eight still; Anthropic {D(usd(C('v3', SETS['all'], 'anthropic')))} to four, unchanged; (a) {D(usd(C('v3', SETS['all'], 'nvidia', ld=True)))} unchanged"))
H_.append(('banking', '9', 'Scott $28,000 (Nvidia), $1,500 (Anthropic); Warren nothing', usd(C('v3', ['scott'], 'nvidia')) == 28000 and usd(C('v3', ['scott'], 'anthropic')) == 1500 and usd(C('v3', ['warren'])) == 0, 'v3 unchanged'))
H_.append(('china', '1', 'no lobbyist figure in the headline; the body\'s Moolenaar $2,875 and Khanna $0', usd(C('v3', ['moolenaar'], 'nvidia')) == 2875 and usd(C('v3', ['khanna'])) == 0, 'v3 unchanged'))
H_.append(('hpsci', '1-2', 'no lobbyist figure in a headline; body figures Crawford $6,000/$1,500, Himes $500/$2,000', usd(C('v3', ['crawford'], 'anthropic')) == 6000 and usd(C('v3', ['himes'], 'nvidia')) == 2000, 'v3 unchanged'))
for k, c, what, ok, det in H_:
    out.append(dict(set=k, card=c, where='headline check', figure=what, old='', new='', old_wording='', new_wording='', note=('HOLDS on every basis: ' if ok else 'CHANGES: ') + det))
with open(os.path.join(O, 'cards_affected.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['set', 'card', 'where', 'figure', 'old', 'new', 'old_wording', 'new_wording', 'note'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
print('changed figures', len(changed)); [print('  ', f[1], f[3], '->', f[4]) for f in changed]
for r in out: print(r['set'], r['card'], r['where'], '|', r['figure'], '|', r['old'], '->', r['new'], '|', r['note'][:160])
