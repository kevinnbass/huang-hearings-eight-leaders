"""Controls for tools/measure.py. Run: python3 -I tools/checks.py   (writes CHECKS.txt; exit 1 on any FAIL)."""
import csv, re, sys, importlib.util
from pathlib import Path
O = Path(__file__).resolve().parents[1]; M = O.parents[1]; W = O / 'work'
spec = importlib.util.spec_from_file_location('measure', O / 'tools' / 'measure.py'); ms = importlib.util.module_from_spec(spec); spec.loader.exec_module(ms)
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
out = []; fails = 0
def check(name, ok, detail):
    global fails
    fails += (not ok); out.append(f"{'PASS' if ok else 'FAIL'}\t{name}\t{detail}")

pairs = rd(O / 'pairs.tsv'); g = [p for p in pairs if p['source_table'] == 'donor_gifts']; dg = rd(M / 'donor_gifts.tsv')
tot = round(sum(float(r['usd']) for r in dg), 2); tg = round(sum(float(p['usd']) for p in g), 2)
check('C1 every counted line classed once', len(g) == len(dg) == 1424 and tot == tg, f'pairs {len(g)} lines ${tg:,.2f}; donor_gifts {len(dg)} lines ${tot:,.2f}')

mk = [p for p in g if p['person_key'] == 'MARKOV,TODOR' and p['member_key'] == 'meeks']
ok = len(mk) == 2 and all(p['klass'] == 'committee Anthropic / conduit other' and 'ANTHROPIC PBC' in p['committee_employer'].upper() and p['conduit_employer'] == 'OPENAI'
                          and 'SA11AI_751257465' in p['conduit_line'] and ' 7000.00 ' in p['conduit_line'] and p['date'] == '2025-10-25' for p in mk)
check('C2 Markov-Meeks instance reproduced', ok, '; '.join(f"{p['usd']} C:{p['committee_employer']} K:{p['conduit_employer']} {p['conduit_line'][:60]}" for p in mk))

hf = [p for p in g if p['member_key'] in ('meeks', 'mast') and p['klass'] == 'committee Anthropic / conduit other']
check('C3 hfac round-5 result (Mast+Meeks: only Markov differs) agrees', {p['person_key'] for p in hf} == {'MARKOV,TODOR'}, f'{len(hf)} lines: ' + ', '.join(sorted({p["person_key"] for p in hf})))

pd = W / 'plant'
r = ms.main(str(pd))
planted = [p for p in r['pairs'] if p['planted'] == 'yes']
base = {(p['person_key'], p['member_key'], p['date'], p['usd']): p['klass'] for p in g}
ok = len(r['plant_lines']) == 2 and len(planted) == 2 and all(p['klass'] == 'committee Anthropic / conduit other' and 'PLANTED OTHER CO' in p['conduit_employer'] for p in planted) \
     and all(base[(p['person_key'], p['member_key'], p['date'], p['usd'])] != 'committee Anthropic / conduit other' for p in planted)
check('C4 planted conduit lines with another employer are reported (and were not before)', ok,
      '; '.join(f"{p['person_key']} {p['member_key']} {p['date']} {p['usd']}: before '{base[(p['person_key'], p['member_key'], p['date'], p['usd'])]}', after '{p['klass']}' ({p['conduit_employer']})" for p in planted))

k2 = rd(M / 'complete' / 'k2' / 'employer_conflicts.tsv')
miss = []
for k in k2:
    sur = ms.namekey(k['giver'])[0]
    hit = [p for p in g if p['member_key'] == k['member_key'] and ms.namekey(p['name_as_filed'] or p['person_key'].replace(',', ', '))[0] == sur and p['date'] == k['gift_date']
           and p['klass'] in ('conduit Anthropic / committee other', 'one side blank (committee blank)')]
    if not hit: miss.append(f"{k['member_key']} {k['giver']} {k['gift_date']}")
check('C5 the known other-direction list (complete/k2/employer_conflicts.tsv) is found by the same script', not miss, f'{len(k2)} listed rows; missing: {miss or "none"}')

bulk_trans = {ln.split('|')[16] for ln in open(W / 'indiv26_givers.txt', encoding='latin-1') if ln.count('|') >= 20}
raw = [ln.split('|') for ln in open(W / 'winred_2026143_sample.txt', encoding='latin-1')]
inb = [x[2] for x in raw if x[2] in bulk_trans]
check('C6 bulk file holds the conduit lines of the raw WinRed Q3 report (sample of 6 givers)', len(raw) > 0 and len(inb) == len(raw), f'{len(inb)} of {len(raw)} raw lines found in the bulk extract by transaction id')

nc = [p for p in g if p['klass'] == 'no conduit line found' and 'C00694323' in p['why_no_conduit_line']]
zb = [p for p in nc if p['person_key'] == 'ZIEGLER,DANIEL' and p['member_key'] == 'britt']
rawz = [x for x in raw if x[7].upper() == 'ZIEGLER' and 'C00823930' in x[22]]
check('C7 a "no conduit line" verdict holds in the raw conduit report (Ziegler to Britt, Sept. 21, 2026)', len(zb) == 1 and not rawz,
      f'pairs row {len(zb)}; raw WinRed Q3 lines of Ziegler earmarked for C00823930: {len(rawz)}')

cls = {p['klass'] for p in g}
check('C8 no line left unclassed', '' not in cls, ', '.join(sorted(cls)))
(O / 'CHECKS.txt').write_text('\n'.join(out) + f'\nFAIL {fails}\n')
print('\n'.join(out)); print('FAIL', fails)
sys.exit(1 if fails else 0)
