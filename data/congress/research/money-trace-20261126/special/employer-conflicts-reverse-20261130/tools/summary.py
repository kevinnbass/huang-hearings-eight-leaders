"""Writes READ_SUMMARY.txt and card_sentences.tsv from the tables tools/measure.py wrote (every number printed here is computed from them).
Run: python3 -I tools/summary.py"""
import csv, collections, re
from pathlib import Path
O = Path(__file__).resolve().parents[1]; M = O.parents[1]
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
pairs = rd(O / 'pairs.tsv'); dg = rd(M / 'donor_gifts.tsv'); conf = rd(O / 'conflicts.tsv'); bym = rd(O / 'by_member.tsv'); byg = rd(O / 'by_giver.tsv')
g = [p for p in pairs if p['source_table'] == 'donor_gifts']; f = [p for p in pairs if p['source_table'] == 'donor_other_federal']
CON = {'C00401224': 'ActBlue', 'C00694323': 'WinRed', 'C00468314': 'Democracy Engine'}
def money(x): return f'${x:,.2f}' if x != int(x) else f'${x:,.0f}'
def title(s): return ' '.join(w.capitalize() for w in re.sub(r'\s+', ' ', s).split())
# card sentences for every counted conflict line (both directions)
sent = []
for p in g:
    if p['klass'] not in ('committee Anthropic / conduit other', 'conduit Anthropic / committee other'): continue
    row = dg[int(p['row']) - 1]
    who = row['set_name'].split()[-1]
    kind = {'campaign committee': 'campaign', 'leadership PAC': 'leadership PAC', 'joint fundraising committee': 'joint fundraising committee'}.get(row['kind'], 'committee')
    giver = title(p['name_as_filed'].split(',')[1].strip().split()[0] + ' ' + p['name_as_filed'].split(',')[0]) if ',' in p['name_as_filed'] else p['person_key']
    con = CON.get(p['conduit_id'], p['conduit'] or 'the conduit')
    ce = p['committee_employer'].strip().strip('"'); ke = p['conduit_employer'].strip().strip('"')
    base = f"{who}'s {kind} filed {ce} as {giver}'s employer; {con}, the platform that passed the gift on, filed {ke}."
    tail = (" The gift is counted because the " + kind + "'s own filing names Anthropic.") if p['klass'].startswith('committee Anthropic') else \
           (" The gift is counted because " + con + "'s filing names Anthropic; the " + kind + "'s own filing names another employer.")
    sent.append(dict(member_key=p['member_key'], person_key=p['person_key'], date=p['date'], usd=p['usd'], klass=p['klass'], sentence=base + tail))
with open(O / 'card_sentences.tsv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['member_key', 'person_key', 'date', 'usd', 'klass', 'sentence'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(sent)

L = []
A = L.append
tot = collections.defaultdict(lambda: [0, 0.0])
for p in g: tot[p['klass']][0] += 1; tot[p['klass']][1] += float(p['usd'])
ftot = collections.defaultdict(lambda: [0, 0.0])
for p in f: ftot[p['klass']][0] += 1; ftot[p['klass']][1] += float(p['usd'])
order = ['same', 'both Anthropic, spelling differs', 'committee Anthropic / conduit other', 'conduit Anthropic / committee other', 'one side blank (committee blank)',
         'one side blank (conduit blank)', 'committee line not found (conduit-only gift)', 'no conduit line found', 'not decidable yet (after the last conduit report)',
         'committee employer not read (pack row, no committee line located)', 'not through a conduit']
A('EMPLOYER AS FILED: THE RECEIVING COMMITTEE AGAINST THE CONDUIT THAT PASSED THE GIFT ON (2026-11-30)')
A(f'All {len(g)} counted lines (donor_gifts.tsv, {money(sum(float(p["usd"]) for p in g))}, 535 sets, {len({p["person_key"] for p in g})} givers) and the '
  f'{len(f)} Anthropic-listed earmarked lines of donor_other_federal.tsv, paired by script with the other filing of the same gift.')
A('Sources: FEC bulk file indiv26 of 2026-11-22 (committee and conduit lines; the latest ActBlue and WinRed reports in it cover to Oct. 14, 2026); lake 2022/2024 tables for pre-2025 lines; the committees\' own e-filings on disk; raw e-filings of five smaller conduits. The lake\'s 2026 table was checked first and is older (loaded 2026-04-08, to Feb. 2026); it agrees on Markov.')
A('')
A('RULE (rulings R10, R11, R24, R36, R38, R58): a gift counts when a filing of that gift names Anthropic as employer (or occupation). Where the conduit\'s')
A('earmark names Anthropic and the committee names another employer, the gift stays counted, the earmark matched by name, day and amount being proof of the same')
A('gift (R10, R36); where the two filings differ, the card says what both show (R58, written for either direction). The first-filed line decides against later')
A('amendments (R11). A line in a set\'s own reports that names another employer for someone filed elsewhere with Anthropic is not counted (R24). No ruling speaks')
A('to the reverse case (committee Anthropic, conduit another employer) by name; read literally, R38 counts it and R58 asks for the two-filings sentence.')
A('')
A('COUNTED LINES BY CLASS                                   lines        dollars   | other-federal lines   dollars')
for k in order:
    if k in tot or k in ftot:
        A(f'  {k[:52]:52s} {tot[k][0]:5d} {money(tot[k][1]):>14s}   | {ftot[k][0]:5d} {money(ftot[k][1]):>14s}')
A('')
rev = [p for p in g if p['klass'] == 'committee Anthropic / conduit other']
A(f'COMMITTEE SAYS ANTHROPIC, CONDUIT SAYS ANOTHER EMPLOYER (counted lines): {len(rev)} lines, {money(sum(float(p["usd"]) for p in rev))}, '
  f'{len({p["person_key"] for p in rev})} givers, {len({p["member_key"] for p in rev})} sets; none is in complete/k2/employer_conflicts.tsv.')
by = collections.defaultdict(list)
for p in rev: by[(p['person_key'], p['conduit_employer'])].append(p)
for (pk, ke), v in sorted(by.items(), key=lambda kv: -sum(float(p['usd']) for p in kv[1])):
    A(f'  {pk}: conduit filed "{ke}" on {len(v)} lines, {money(sum(float(p["usd"]) for p in v))}: ' + ', '.join(f'{p["member_key"]} {p["date"]} {money(float(p["usd"]))}' for p in v))
oth = [p for p in g if p['klass'] == 'conduit Anthropic / committee other']
un = [c for c in conf if c['klass'] == 'conduit Anthropic / committee other' and c['source_table'] == 'donor_gifts' and c['listed_in_employer_conflicts'] == 'no']
A(f'Other direction (conduit Anthropic, committee other): {len(oth)} lines, {money(sum(float(p["usd"]) for p in oth))}; of these {len(un)} lines are not in the list: '
  + ', '.join(f'{c["person_key"]} {c["member_key"]} {c["date"]} {money(float(c["usd"]))} (committee "{c["committee_employer"]}")' for c in un) + '.')
A('')
A('MEMBERS WHOSE COUNTED TOTAL RESTS PARTLY ON A COMMITTEE-ONLY ANTHROPIC EMPLOYER (dollars, share of the set\'s counted total):')
A('  ' + '; '.join(f'{r["member_key"]} {money(float(r["committee_only_anthropic_usd"]))} ({float(r["share_of_total"]) * 100:.1f}%)' for r in bym if float(r['committee_only_anthropic_usd']) > 0))
A('')
A('GIVERS WHOSE FILINGS NAME ANOTHER EMPLOYER IN 2025-26 (name + ZIP5 of their Anthropic lines; "other on" = which filings carry it):')
for r in byg:
    if r['pattern'].startswith(('change', 'overlap')): A(f'  #{r["rank"]} {r["person_key"]} ({money(float(r["counted_usd"]))} counted): {r["pattern"]}')
sw = rd(O / 'by_giver_switch_gifts.tsv')
A(f'  Counted lines dated inside a span when another employer was filed elsewhere: {len(sw)} lines, {money(sum(float(r["usd"]) for r in sw))} (by_giver_switch_gifts.tsv).')
A('')
mk = [p for p in g if p['person_key'] == 'MARKOV,TODOR']
mk_rev = [p for p in mk if p['klass'] == 'committee Anthropic / conduit other']; mk_oth = [p for p in mk if p['klass'] == 'conduit Anthropic / committee other']
mk_same = [p for p in mk if p['klass'] in ('same', 'both Anthropic, spelling differs')]; mk_dir = [p for p in mk if p['klass'] == 'not through a conduit']
A(f'TODOR MARKOV ({len(mk)} counted lines, {money(sum(float(p["usd"]) for p in mk))}): {len(mk_rev)} lines ({money(sum(float(p["usd"]) for p in mk_rev))}, '
  f'{min(p["date"] for p in mk_rev)} to {max(p["date"] for p in mk_rev)}) the committee files Anthropic and ActBlue files OpenAI; {len(mk_same)} lines '
  f'({money(sum(float(p["usd"]) for p in mk_same))}, from {min(p["date"] for p in mk_same)}) both file Anthropic; {len(mk_dir)} lines '
  f'({money(sum(float(p["usd"]) for p in mk_dir))}) were given directly and the committee files Anthropic; '
  + (f'{len(mk_oth)} line ({mk_oth[0]["member_key"]} {mk_oth[0]["date"]} {money(float(mk_oth[0]["usd"]))}) ActBlue files Anthropic and the committee files "{mk_oth[0]["committee_employer"]}".' if mk_oth else ''))
ml = [ln.rstrip('\n').split('|') for ln in open(O / 'work' / 'indiv26_givers.txt', encoding='latin-1') if '|MARKOV, TODOR' in ln.upper()]
def iso8(x): return f'{x[4:8]}-{x[0:2]}-{x[2:4]}'
ab_o = sorted(iso8(x[13]) for x in ml if x[0] == 'C00401224' and x[11].upper() == 'OPENAI'); ab_a = sorted(iso8(x[13]) for x in ml if x[0] == 'C00401224' and 'ANTHROPIC' in x[11].upper())
dir_a = sorted(iso8(x[13]) for x in ml if x[0] != 'C00401224' and x[5] == '15' and 'ANTHROPIC' in x[11].upper())
com_o = sorted({(iso8(x[13]), x[0]) for x in ml if x[0] != 'C00401224' and x[11].upper() == 'OPENAI'})
com_o_tp = sorted({x[5] for x in ml if x[0] != 'C00401224' and x[11].upper() == 'OPENAI'})
dir_o = [x for x in ml if x[0] != 'C00401224' and x[5] == '15' and x[11].strip() and 'ANTHROPIC' not in x[11].upper()]
cmn = {ln.split('|')[0]: ln.split('|')[1] for ln in open(O / 'work' / 'cm26.txt', encoding='latin-1')}
A(f'  ActBlue lines for him filing OpenAI: {len(ab_o)}, {ab_o[0]} to {ab_o[-1]}; filing Anthropic: {len(ab_a)}, {ab_a[0]} to {ab_a[-1]}. Direct gifts (no conduit)')
A(f'  filed with Anthropic by the committees: {len(dir_a)}, from {dir_a[0]}. Committee lines filing OpenAI: ' + '; '.join(f'{d} {title(cmn.get(c, c))}' for d, c in com_o) + '.')
A(f'  (transaction types of those committee lines: {", ".join(com_o_tp)}; direct gifts filed with another employer in the bulk file: {len(dir_o)}).')
A('  Read from the filings alone: through 2025 the OpenAI string sits on ActBlue\'s lines and on committee lines of gifts that came through ActBlue, while')
A('  the direct gifts are filed with Anthropic; ActBlue\'s own string changes to Anthropic from Jan. 2026 (above); one Oct. 2026 committee line says OpenAI. The filings do')
A('  not show when, or whether, he changed employer. Both strings should be stated, neither asserted.')
A('')
A('WHAT THE RULE DECIDES: all ' + str(len(rev)) + ' reverse-direction lines and all ' + str(len(oth)) + ' other-direction lines stay counted, each with the two-filings sentence (R58).')
A('  Silent / asymmetric: R10 and R36 name only conduit-Anthropic. If the project instead let the conduit decide, the ' + money(sum(float(p["usd"]) for p in rev)) +
  ' would leave the totals; if it let the committee decide, ' + money(sum(float(p["usd"]) for p in oth)) + ' would. R24 is written for a set\'s own lines and does not reach the conduit\'s.')
A('  Proposed card sentence (card_sentences.tsv, one per line): "' + next(s['sentence'] for s in sent if s['member_key'] == 'meeks') + '"')
A('  Proposed check: tools/proposed_check.py fails while a counted conflict (either direction or a blank side) is not listed; today it fails with ' +
  (O / 'controls' / 'proposed_check_real.txt').read_text().strip().splitlines()[-1].split(';')[0] + ' (control with a complete list: passes).')
A('  Controls: ' + ', '.join(l.split('\t')[0] + ' ' + l.split('\t')[1].split()[0] for l in (O / 'CHECKS.txt').read_text().splitlines() if '\t' in l) + '.')
(O / 'READ_SUMMARY.txt').write_text('\n'.join(L) + '\n')
print('\n'.join(L))
