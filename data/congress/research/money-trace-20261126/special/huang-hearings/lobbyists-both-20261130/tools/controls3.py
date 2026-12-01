#!/usr/bin/env python3
"""v3 controls. Writes work/controls3.tsv and exits non-zero on any failure.
 C1 matcher: four planted forms of real roster names (hyphenless, spaced, truncated, nickname) and the instance as filed are found by the
    v3 matcher and missed by the v2 one; a different person (same surname, other first name) is found by neither.
 C2 old mode reproduces v2: work/v3old/<table> byte-identical to tables-v2/<table> for all 12 outputs of gifts2, recipient2, combine2.
 C3 pipeline plant: the planted lines (decide3.planted) in work/plant3-new/recipient_side.tsv as counted, named to the right lobbyist;
    in work/plant3-old/recipient_side.tsv not attached to any lobbyist.
 C4 decision: a name match with no employer tie is never counted (no counted line in tables/recipient_side.tsv without a tie)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, csv, json, filecmp
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(O, 'tools')); sys.dont_write_bytecode = True
import namematch3 as NM, decide3
csv.field_size_limit(10**9)
P = json.load(open(os.path.join(O, 'work/people3.json')))
def per(lid): return next(p for p in P.values() if p['lobbyist_id'] == lid)
res = []
def R(c, what, ok, detail=''): res.append(dict(control=c, what=what, result='PASS' if ok else 'FAIL', detail=detail))
cases = [('hyphenless', 'CONBOYDEPASQUALE, ANNMARIE', 139845), ('spaced', 'STEIN METZ, ADAM', 103206), ('truncated', 'ROBILLIAR, ROBERT', 145327),
         ('nickname', 'MOSCHELLA, BILL', 41547), ('instance as filed', 'CARLYODER, SAMANTHA', 94512)]
for form, line, lid in cases:
    p = per(lid); pp = NM.person(p['first'], p['middle'], p['last'], p['nickname'])
    new = NM.wide(line, pp); old = NM.old_staff_match(line, NM.nrm(p['last']), NM.nrm(p['first']), NM.nrm(p['nickname']))
    R('C1', f'{form}: "{line}" vs {p["first"]} {p["middle"]} {p["last"]}', bool(new) and not old, f'v3: {new or "missed"}; v2: {"found" if old else "missed"}')
for line, lid in (('CARLYODER, JOHN', 94512), ('MOSCHELLA, ROBERT', 41547)):
    p = per(lid); pp = NM.person(p['first'], p['middle'], p['last'], p['nickname'])
    R('C1', f'negative: "{line}" vs {p["first"]} {p["last"]}', not NM.wide(line, pp), NM.wide(line, pp) or 'not matched')
for f in ['_gifts_raw.json', 'gifts_ld203.tsv', 'by_member_ld203.tsv', 'not_found.tsv', 'recipient_side.tsv', 'gifts.tsv', 'by_member.tsv', 'aliases.tsv', 'date_straddles.tsv', 'payments_to_givers.tsv', 'nonfeca_items.tsv']:
    R('C2', f'old mode reproduces v2: {f}', filecmp.cmp(os.path.join(O, 'work/v3old', f), os.path.join(O, 'tables-v2', f), shallow=False))
R('C2', 'old mode reproduces v2: recipient_rows.json', filecmp.cmp(os.path.join(O, 'work/v3old/recipient_rows.json'), os.path.join(O, 'work/recipient_rows.json'), shallow=False))
for mode in ('new', 'old'):
    rs = [r for r in csv.DictReader(open(os.path.join(O, f'work/plant3-{mode}/recipient_side.tsv')), delimiter='\t') if r['fec'].startswith('file PLANT3')]
    for pl in decide3.planted():
        hit = [r for r in rs if r['fec'] == f"file PLANT3 line {pl['line_no']}" and r['lobbyist']]
        if mode == 'new': R('C3', f"plant {pl['plant']} ({pl['name']}) found and counted by v3", bool(hit) and hit[0]['decision'] == 'counted', '; '.join(f"{r['lobbyist']}: {r['decision']} ({r['match_basis']})" for r in hit) or 'not found')
        else: R('C3', f"plant {pl['plant']} ({pl['name']}) missed by v2", not hit, '; '.join(r['status'][:80] for r in rs if r['fec'] == f"file PLANT3 line {pl['line_no']}") or 'no row')
rs = list(csv.DictReader(open(os.path.join(O, 'tables/recipient_side.tsv')), delimiter='\t'))
bad = [r for r in rs if r['decision'] == 'counted' and not r['tie']]
R('C4', 'no line counted without a positive tie', not bad, f'{len(bad)} counted without a tie; counted lines {sum(1 for r in rs if r["decision"] == "counted")}')
nodoubt = [r for r in rs if r['decision'].startswith('in doubt') and r['status'].startswith('candidate')]
R('C4', 'no in-doubt line passed to the totals', not nodoubt, f'{len(nodoubt)}')
with open(os.path.join(O, 'work/controls3.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['control', 'what', 'result', 'detail'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(res)
for r in res: print(r['result'], r['control'], r['what'], '|', r['detail'])
print('controls', len(res), 'FAIL', sum(r['result'] == 'FAIL' for r in res))
sys.exit(1 if any(r['result'] == 'FAIL' for r in res) else 0)
