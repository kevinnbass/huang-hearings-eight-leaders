#!/usr/bin/env python3
"""READ_SUMMARY.txt, written entirely by script from tables/ (gifts.tsv, by_member.tsv, coverage.tsv, aliases.tsv, date_straddles.tsv,
payments_to_givers.tsv, nonfeca_items.tsv) and CHANGES_v2.tsv. Every dollar figure goes through N(), which also records it with the
recipe that produced it in work/summary_numbers.tsv; tools/checks2.py recomputes each from the rows and fails on any difference or on
a dollar figure in the text that N() did not write."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, collections, datetime
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
G, BM, COV = T('tables/gifts.tsv'), {b['member']: b for b in T('tables/by_member.tsv')}, T('tables/coverage.tsv')
AL, ST, PAY, NF, CH = T('tables/aliases.tsv'), T('tables/date_straddles.tsv'), T('tables/payments_to_givers.tsv'), T('tables/nonfeca_items.tsv'), T('CHANGES_v2.tsv')
MEM = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
NM = dict(mast='Mast', meeks='Meeks', crawford='Crawford', himes='Himes', moolenaar='Moolenaar', khanna='Khanna', scott='Scott', warren='Warren')
REC = []
def S(members, side, bucket=None, ld=False, from2024=False):
    return round(sum(float(g['amount']) for g in G if g['member'] in members and g['client_side'] == side and g['counted'] == 'yes' and (bucket is None or g['bucket'] == bucket)
                     and (not ld or g['on_lobbyist_report'] == 'yes') and (not from2024 or g['from_2024'] == 'yes')), 2)
def N(v, recipe, cents=False):
    txt = f'${v:,.2f}' if cents or abs(v - round(v)) > 0.001 else f'${v:,.0f}'
    REC.append(dict(text=txt, value='%.2f' % v, recipe=recipe)); return txt
import re
def Q(text, g):
    """a row's own text (a reason quoting the filings) printed as is; its dollar figures are recorded as quotations of that row's cell"""
    for x in re.findall(r'\$-?[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?', text):
        REC.append(dict(text=x.replace('$-', '$'), value=x.replace('$', '').replace(',', ''), recipe=f"Q|{g['member']}|{g['giver']}|{g['gift_date']}"))
    return text
def rng(members, side, bucket=None):
    vals = {(ld, y): S(members, side, bucket, ld, y) for ld in (True, False) for y in (False, True)}
    lo, hi = min(vals.values()), max(vals.values())
    r = '+'.join(members) + f'|{side}|{bucket or "all"}'
    if hi == 0: return 'nothing', (lo, hi)
    if lo == hi: return N(lo, f'S|{r}|ld=1|y24=0'), (lo, hi)
    klo = min(vals, key=vals.get); khi = max(vals, key=vals.get)
    return f"{N(lo, f'S|{r}|ld={int(klo[0])}|y24={int(klo[1])}')} to {N(hi, f'S|{r}|ld={int(khi[0])}|y24={int(khi[1])}')}", (lo, hi)
out = []
P = out.append
today = datetime.date.today().isoformat()
P(f"LOBBYISTS' GIFTS TO THE EIGHT HUANG-HEARING LEADERS, ANTHROPIC AND NVIDIA COUNTED THE SAME WAY (v2, written by tools/summary2.py on {today}; every figure summed from tables/)")
P('')
P("Rule. A gift counts on a company's side when the giver is a lobbyist at, or the registered PAC of, a firm with a lobbying registration in force for")
P("that company on the gift's date, the gift is money (not an in-kind event cost, not an item the firm itself reports) to one of the member's own")
P("committees (campaign, joint fundraising, leadership PAC), and the committee has not refunded or reimbursed it nor the PAC voided it. Date (ruling")
P("R199): an individual's gift by the receiving committee's line under the giver's own name; a PAC's gift by the PAC's own report; without either,")
P("the LD-203 date. That date decides the registration test and the named quarter. Split: named = a lobbyist the firm's LD-1/LD-2 for that client names")
P("for the quarter of the gift; other = another lobbyist at the firm; firm PAC = the outside firm's registered PAC. The company's own PAC is shown apart.")
P("Window: every report and 48-hour notice on file at the FEC on the run date, from Jan. 1, 2023 (coverage.tsv); LD-203s filed to the mid-year 2026 reports.")
P('')
P('Two readings are given for each member: (a) items on the lobbyists\' or firms\' own LD-203s; (b) those plus gifts only the committees\' reports show.')
P('And two start dates: from 2023 (this measurement) and from 2024 (the three-chairmen repository).')
P('')
for side, lab in (('anthropic', "ANTHROPIC'S FIRMS"), ('nvidia', "NVIDIA'S FIRMS")):
    P(lab)
    P(f"  {'':10} {'named':>9} {'other':>9} {'firm PAC':>9} {'total (b)':>10} {'gifts':>5} | {'LD-203 (a)':>10} | {'(b) from 2024':>13} {'(a) from 2024':>13} | apart: in-kind/reimbursed, voided, company PAC")
    for m in MEM + ['ALL']:
        ms = MEM if m == 'ALL' else [m]
        n = sum(1 for g in G if g['member'] in ms and g['client_side'] == side and g['counted'] == 'yes')
        ap = lambda k: sum(float(g['amount']) for g in G if g['member'] in ms and g['client_side'] == side and g['shown_apart_as'] in k)
        P(f"  {('The eight' if m == 'ALL' else NM[m]):10} {N(S(ms, side, 'named'), f'S|{chr(43).join(ms)}|{side}|named|ld=0|y24=0'):>9} {N(S(ms, side, 'other'), f'S|{chr(43).join(ms)}|{side}|other|ld=0|y24=0'):>9} "
          f"{N(S(ms, side, 'firmpac'), f'S|{chr(43).join(ms)}|{side}|firmpac|ld=0|y24=0'):>9} {N(S(ms, side), f'S|{chr(43).join(ms)}|{side}|all|ld=0|y24=0'):>10} {n:>5} | "
          f"{N(S(ms, side, ld=True), f'S|{chr(43).join(ms)}|{side}|all|ld=1|y24=0'):>10} | {N(S(ms, side, from2024=True), f'S|{chr(43).join(ms)}|{side}|all|ld=0|y24=1'):>13} "
          f"{N(S(ms, side, ld=True, from2024=True), f'S|{chr(43).join(ms)}|{side}|all|ld=1|y24=1'):>13} | "
          f"{N(ap(('in-kind or reimbursed',)), f'A|{chr(43).join(ms)}|{side}|in-kind or reimbursed')}, {N(ap(('uncashed', 'refunded')), f'A|{chr(43).join(ms)}|{side}|uncashed+refunded')}, {N(ap(('company PAC',)), f'A|{chr(43).join(ms)}|{side}|company PAC')}")
    P('')
P('Shown apart, not added (gifts.tsv, counted = no, with the record):')
for g in G:
    if g['counted'] == 'no' and g['client_side'] != '-' or g['shown_apart_as'].startswith('before registration (date'):
        P(f"  - {NM[g['member']]}, {g['client_side']}: {g['giver']} ({g['firm']}), {N(float(g['amount']), 'R|' + g['member'] + '|' + g['giver'] + '|' + g['gift_date'], True)} dated {g['gift_date']} [{g['gift_date_basis']}]: {Q(g['reason'], g)}")
P('')
# general counts
firmish = [g for g in G if g['item_class'] != 'lobbyist contribution' and not g['item_class'].startswith("lobbyist's")]
ldonly = [g for g in G if g['on_lobbyist_report'] == 'yes' and g['on_committee_report'] == 'no']
ind = [g for g in G if g['item_class'].startswith('lobbyist')]
P('GENERAL COUNTS (items 1-3 and 6 of the correction brief; each with its control in tools/checks2.py)')
cls = collections.Counter(g['item_class'] for g in firmish)
P(f"  1. Items by a firm, a firm's PAC or a company PAC: {len(firmish)} rows; classes: " + '; '.join(f'{k} {v}' for k, v in sorted(cls.items())) + '.')
P(f"     Of them on the PAC's own report: {sum(1 for g in firmish if g['pac_report_date'])}; in-kind (event costs): {sum(1 for g in firmish if 'in-kind' in g['item_class'] or 'in-kind' in g['reason'])}; "
  f"reimbursed: {sum(1 for g in firmish if g['paid_back'] == 'reimbursed')}; voided as uncashed: {sum(1 for g in firmish if g['paid_back'] == 'uncashed')}.")
P(f"     LD-203 items with no committee line: {len(ldonly)} (" + '; '.join(f"{NM[g['member']]} {g['giver']} {N(float(g['amount']), 'R|' + g['member'] + '|' + g['giver'] + '|' + g['gift_date'], True)}: {('counted' if g['counted'] == 'yes' else 'not counted')}" for g in ldonly) + ').')
P(f"     Individual lobbyists' gifts searched for refunds in the committees' payments: {len(ind)} rows (2025-26 e-filed Schedule B lines of all 22 committees; 2023-24 counted gifts by FEC API queries); refunds found: {sum(1 for g in ind if g['paid_back'] == 'refunded')}.")
P(f"     Non-FECA LD-203 items (honorary, meeting, inaugural): {len(NF)} on the roster firms' reports, {sum(1 for x in NF if x['member'] != 'none of the eight')} to any of the eight.")
P(f"     Payments by the eight's committees to roster firms or their PACs (payments_to_givers.tsv): " + '; '.join(f"{NM[p['member']]} {p['date']} {p['payee']} {N(float(p['amount']), 'P|' + p['file'] + '|' + p['line_no'], True)} \"{p['purpose']}\"" for p in PAY) + '.')
P(f"  2. LD-203 items with no committee line under the lobbyist's own name on the LD-203 date, checked for a same-date same-amount line under another name at the same filed address or surname: "
  f"{sum(1 for g in ind if g['on_lobbyist_report'] == 'yes' and not (g['committee_date'] == g['ld203_date']))} items; found {len(AL)} (aliases.tsv, context only): " + '; '.join(f"{NM[a['member']]}: {a['lobbyist']} {a['ld203_date']} -> {a['other_name_line'].split(') ')[-1]} ({a['match']})" for a in AL) + '.')
P(f"     Items placed by the only own-name line in the LD-203's half-year (none within 75 days): {sum(1 for g in G if 'half-year' in g['committee_match'])}.")
P(f"  3. Coverage: {len(COV)} committees, every report and notice on file (coverage.tsv). Notices read: {sum(int(c['notices_read']) for c in COV)} of {sum(int(c['notices_on_file']) for c in COV)}; files missing: {sum(1 for c in COV if c['files_missing'] != '-')}.")
for c in COV: P(f"     {NM[c['member']]:9} {c['committee_id']} {c['committee'][:34]:34} {c['role']:24} last report to {c['report_coverage_end']}; notices to {c['last_notice_line_date']}; coverage end {c['coverage_end']}")
ent = [g for g in G if g['entered_with_v2_coverage'] == 'yes']
P(f"     Entered with the wider coverage: " + ('; '.join(f"{NM[g['member']]} {g['client_side']} {g['giver']} {N(float(g['amount']), 'R|' + g['member'] + '|' + g['giver'] + '|' + g['gift_date'], True)} ({re.match(r'file \d+ line \d+', g['fec_filing_and_line']).group(0)}, {'48-hour notice' if 'notice' in g['fec_filing_and_line'] else 'report'}, committee date {g['committee_date']}; PAC's own report {g['pac_report_date'] or '-'})" for g in ent) or 'none') + '.')
P(f"  6. PAC rows dated by the PAC's own report: {sum(1 for g in G if 'PAC' in g['gift_date_basis'])}; dates changed from v1: {sum(1 for c in CH if c['field'] == 'gift date' and 'PAC' in c['new'])}; rows where the available dates fall on different sides of a registration start or end: {len(ST)} (date_straddles.tsv: " + '; '.join(f"{NM[s['member']]} {s['giver']}: rule decides {s['rule_decides']}" for s in ST) + ').')
P('')
P('CHANGES FROM v1 (CHANGES_v2.tsv): ' + '; '.join(f'{k[0]} {k[1]}: {v}' for k, v in sorted(collections.Counter((c['table'], c['field']) for c in CH).items())) + '.')
P('')
# card sentences
P('SENTENCES TRUE UNDER EVERY BASIS ((a) or (b); from 2023 or from 2024). "A lobbyist\'s gift is the lobbyist\'s own; the reports do not show whether a client asked for it" once per set.')
def line(ms):
    parts = []
    for m in ms:
        nv, (lo, hi) = rng([m], 'nvidia'); nn, _ = rng([m], 'nvidia', 'named'); av, _ = rng([m], 'anthropic'); an, _ = rng([m], 'anthropic', 'named')
        parts.append(f"{NM[m]}: from lobbyists and PACs of firms registered for Nvidia {nv} ({nn} from lobbyists named for Nvidia); for Anthropic {av} ({an} named)")
    return parts
SETS = [('hfac', ['mast', 'meeks']), ('hpsci', ['crawford', 'himes']), ('china', ['moolenaar', 'khanna']), ('banking', ['scott', 'warren']), ('all', MEM)]
for k, ms in SETS:
    if k == 'all':
        nv, _ = rng(MEM, 'nvidia'); nn, _ = rng(MEM, 'nvidia', 'named'); av, _ = rng(MEM, 'anthropic'); an, _ = rng(MEM, 'anthropic', 'named')
        zero = [NM[m] for m in MEM if all(S([m], sd, None, ld, y) == 0 for sd in ('nvidia', 'anthropic') for ld in (True, False) for y in (True, False))]
        P(f' - all: "Counted the same way for both companies, lobbyists and PACs of firms registered to lobby for Nvidia gave the eight {nv} ({nn} from lobbyists the firms named for Nvidia);'
          f' at firms registered for Anthropic, {av} ({an} named). {" and ".join(zero)}: none from either."')
    else:
        P(f' - {k}: "' + '; '.join(line(ms)) + '."')
lo_end = min(c['coverage_end'] for c in COV); hi_end = max(c['coverage_end'] for c in COV)
P(f"   Date line for every set: gifts dated Jan. 2023 to the last report or notice on file (from {lo_end} to {hi_end} by committee; coverage.tsv), LD-203s to June 30, 2026.")
P('')
P('Not yet public: LD-203s for July-Dec. 2026 (due Jan. 30, 2027); Q4 2026 LD-2s (due Jan. 20, 2027); the House committees\' post-general reports (due Dec. 3, 2026);')
P("the Senators' committees' year-end reports (due Jan. 31, 2027). Gifts under $200 a committee need not itemise (only an LD-203 shows them).")
P('CHECKS: work/checks2_run{1,2,3}.out (tools/checks2.py).')
open(os.path.join(O, 'READ_SUMMARY.txt'), 'w').write('\n'.join(out) + '\n')
with open(os.path.join(O, 'work/summary_numbers.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['text', 'value', 'recipe'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(REC)
print('lines', len(out), 'numbers', len(REC))
