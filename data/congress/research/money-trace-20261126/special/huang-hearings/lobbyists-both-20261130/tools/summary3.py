#!/usr/bin/env python3
"""v3: READ_SUMMARY.txt by script from tables/ (v3), tables-v2/, CHANGES_v3.tsv, cards_affected.tsv, tables/candidates_v3.tsv, tables/in_doubt.tsv,
work/reverse3.tsv, work/controls3.tsv. Every dollar figure is summed from rows here."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, datetime, collections
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv.field_size_limit(10**9)
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
G, G2 = T('tables/gifts.tsv'), T('tables-v2/gifts.tsv')
CH, CA, CN, ID, RV, CT = T('CHANGES_v3.tsv'), T('cards_affected.tsv'), T('tables/candidates_v3.tsv'), T('tables/in_doubt.tsv'), T('work/reverse3.tsv'), T('work/controls3.tsv')
MEM = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
NM = dict(mast='Mast', meeks='Meeks', crawford='Crawford', himes='Himes', moolenaar='Moolenaar', khanna='Khanna', scott='Scott', warren='Warren')
def S(GG, ms, side, ld=False, y24=False, bucket=None):
    return sum(float(g['amount']) for g in GG if g['member'] in ms and g['client_side'] == side and g['counted'] == 'yes' and (not ld or g['on_lobbyist_report'] == 'yes') and (not y24 or g['from_2024'] == 'yes') and (bucket is None or g['bucket'] == bucket))
def D(x): return f'${x:,.0f}' if abs(x - round(x)) < 0.005 else f'${x:,.2f}'
L = []; P = L.append
P(f"LOBBYISTS' GIFTS TO THE EIGHT HUANG-HEARING LEADERS, v3 (name-matching correction), written by tools/summary3.py on {datetime.date.today().isoformat()}; every figure summed from tables/")
P('')
P('What changed in v3. v2 matched a committee line to a lobbyist only when every space-separated part of the roster surname appeared among the')
P("line's surname parts, and the first letters agreed (tools/recipient2.py; the same test in gifts2.fec_match and combine2.same_person). A surname")
P("filed without its hyphen or space ('CARLYODER' for Carl-Yoder), split by a space, truncated, or a first name filed as a short form with another")
P("initial ('BILL' for William) could not match, so such a line was never read as a lobbyist's. v3 (tools/namematch3.py) compares surnames with")
P('punctuation, spaces, accents and suffixes removed, double surnames in either order or in part, truncations of 5+ letters, and first names by')
P("initial, short form, prefix, middle name or nickname; and it reads ActBlue's and WinRed's earmarked lines (2025-26 e-filings; 2023-24 lake bulk).")
P('A name match is only a candidate: it is counted only with a positive tie on the line (tools/decide3.py): employer or occupation naming the firm, or a')
P("lobbying occupation with a blank or requested employer, a first name agreeing in full and an LD-203 under the firm that year. Otherwise: in doubt (not")
P('counted), or rejected where the line itself says otherwise (another employer, retired, another occupation, a first name that differs).')
P('')
P('TOTALS BY MEMBER, v3 (v2 in brackets where different). (b) = with the committees\' reports; (a) = the lobbyists\' own LD-203s only.')
for side in ('nvidia', 'anthropic'):
    P(f"  {side.upper()}'S FIRMS")
    for m in MEM + ['ALL']:
        ms = MEM if m == 'ALL' else [m]
        cells = []
        for lab, kw in (('(b) from 2023', {}), ('(a) from 2023', dict(ld=True)), ('(b) from 2024', dict(y24=True)), ('(a) from 2024', dict(ld=True, y24=True)), ('named', dict(bucket='named')), ('other', dict(bucket='other')), ('firm PAC', dict(bucket='firmpac'))):
            v3, v2 = S(G, ms, side, **kw), S(G2, ms, side, **kw)
            cells.append(f"{lab} {D(v3)}" + (f" [{D(v2)}]" if abs(v3 - v2) > 0.005 else ''))
        n3 = sum(1 for g in G if g['member'] in ms and g['client_side'] == side and g['counted'] == 'yes'); n2 = sum(1 for g in G2 if g['member'] in ms and g['client_side'] == side and g['counted'] == 'yes')
        P(f"    {('The eight' if m == 'ALL' else NM[m]):10} " + '; '.join(cells) + f"; gifts {n3}" + (f" [{n2}]" if n3 != n2 else ''))
P('')
P('CHANGED GIFTS (CHANGES_v3.tsv)')
for c in CH:
    if c['table'] == 'gifts.tsv': P(f"  {c['key']}: {c['field']}: {c['old']} -> {c['new']} ({c['why'][:120]}); {c['source'][:110]}")
P('')
P('CANDIDATES READ (tables/candidates_v3.tsv: one per committee or conduit line and roster lobbyist whose names match, 2023 to the latest report on file)')
for side in ('anthropic', 'nvidia'):
    P(f"  {side}: " + '; '.join(f"{r['decision']} {r['lines']}" for r in CN if r['company'] == side))
P('  "counted" lines are those with a tie inside the registration; counted gifts are in gifts.tsv. Context lines are conduit lines of a gift the committee also lists.')
P('')
inn = [r for r in ID if r['decision'] == 'in doubt']
P(f"IN DOUBT, NOT COUNTED, inside a registration on the line's date (tables/in_doubt.tsv): {len(inn)} lines, {D(sum(float(r['amount']) for r in inn))}")
for r in inn:
    P(f"  {r['member']} {r['company']}: {r['name_as_filed']} {r['date']} {D(float(r['amount']))} ({r['source_kind']}; {r['fec']}); roster: {r['lobbyist']} ({r['firm'][:30]}); {r['match_basis']}; "
      f"employer {r['employer_as_filed'] or '-'}, occupation {r['occupation_as_filed'] or '-'}, {r['city_state']}")
P(f"  (and {len(ID) - len(inn)} lines in doubt on dates outside the firm's registration: not countable on either reading)")
P('')
P(f"REVERSE CHECK: counted gifts whose committee line agrees with the lobbyist's name only by initial or with another first name: {len(RV)}")
for r in RV: P(f"  {r['member']} {r['giver']} {r['amount']} {r['match_basis'][-120:]}")
P('')
def RG(ms, side):
    v = [S(G, ms, side, ld, y) for ld in (False, True) for y in (False, True)]
    lo, hi = min(v), max(v)
    return 'nothing' if hi == 0 else (D(lo) if lo == hi else f'{D(lo)} to {D(hi)}')
P('SENTENCES TRUE UNDER EVERY BASIS, v3 ((a) or (b); from 2023 or from 2024)')
for k, ms in (('hfac', ['mast', 'meeks']), ('hpsci', ['crawford', 'himes']), ('china', ['moolenaar', 'khanna']), ('banking', ['scott', 'warren'])):
    P(f" - {k}: " + '; '.join(f"{NM[m]}: from lobbyists and PACs of firms registered for Nvidia {RG([m], 'nvidia')} ({RG([m], 'nvidia') if False else (D(S(G, [m], 'nvidia', bucket='named')) if S(G, [m], 'nvidia', bucket='named') else 'nothing')} from lobbyists named for Nvidia); for Anthropic {RG([m], 'anthropic')}" for m in ms))
P(f" - all: Nvidia's firms {RG(MEM, 'nvidia')} ({D(S(G, MEM, 'nvidia', bucket='named'))} named); Anthropic's firms {RG(MEM, 'anthropic')} ({D(S(G, MEM, 'anthropic', bucket='named'))} named).")
P('')
P('CARDS AFFECTED (cards_affected.tsv)')
for r in CA:
    P(f"  {r['set']} card {r['card']} {r['where']}: " + (f"{r['old']} -> {r['new']} ({r['figure']})" if r['old'] else r['figure'] + ': ' + r['note']))
P('')
P(f"CONTROLS (work/controls3.tsv, tools/controls3.py): {len(CT)} run, {sum(1 for c in CT if c['result'] == 'FAIL')} failed.")
open(os.path.join(O, 'READ_SUMMARY.txt'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
