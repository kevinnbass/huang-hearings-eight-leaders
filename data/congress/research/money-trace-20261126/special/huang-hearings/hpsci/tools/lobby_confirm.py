"""v9: confirm each counted lobbyist gift to Crawford and Himes (both companies' firms) on the saved filings themselves.
Reads the lobbyists-both measurement's gifts.tsv (copied to pages/lobbyists-both-gifts.tsv), then for each counted row:
the receiving committee's own FEC filing (pages/fec-<file>.fec, the line number the row gives) and the lobbyist's or firm's LD-203
(pages/ld203-<registrant file>.json, the item for the honoree). Writes tables/lobby_confirm.tsv. Run: python3 -I tools/lobby_confirm.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
P, T = HERE / 'pages', HERE / 'tables'
csv.field_size_limit(10 ** 9)
rows = [r for r in csv.DictReader(open(P / 'lobbyists-both-gifts.tsv', newline='', encoding='utf-8'), delimiter='\t')
        if r['member'] in ('crawford', 'himes') and r['counted'] == 'yes']   # v10: the v2 measurement's columns (counted yes/no; item_class; gift_date)
LD = {}
for f in P.glob('ld203-reg*.json'):
    for x in json.loads(f.read_text())['results']:
        LD[x['filing_uuid']] = (f.name, x)
out = []
for r in rows:
    amt = float(r['amount'])
    # FEC: every "file N line M (...; $X)" part
    fec_ok, fec_sum, fec_where = 'n/a', 0.0, []
    parts = re.findall(r'file (\d+) line (\d+) \(([A-Z0-9]+)[^;]*; \$([\d,\.]+)\)', r['fec_filing_and_line'])
    if parts:
        ok = True
        for fn, ln, typ, a in parts:
            p = P / f'fec-{fn}.fec'
            lines = p.read_text(encoding='latin-1').split('\n')
            x = lines[int(ln) - 1].rstrip('\r').split('\x1c')
            name = ' '.join(x[7:9]) if x[5] == 'IND' else x[6]
            dt = x[19]; val = float(x[20])
            ok &= x[0].strip('"').startswith(typ[:4]) and abs(val - float(a.replace(',', ''))) < 0.005
            fec_sum += val; fec_where.append(f'{p.name} line {ln}: {x[0]} {name} {dt[:4]}-{dt[4:6]}-{dt[6:]} ${val:,.2f}')
        fec_ok = 'yes' if ok and abs(fec_sum - amt) < 0.005 and r['committee_date'].replace('-', '') in ''.join(w.split(': ')[1] for w in fec_where).replace('-', '') else 'no'
    # LD-203
    u = r['ld203_filing_uuid']
    ld_ok, ld_where = 'no', ''
    if u in LD:
        fn, x = LD[u]
        hon = {'crawford': 'crawford', 'himes': 'himes'}[r['member']]
        its = [i for i in x['contribution_items'] if hon in (i['honoree_name'] + ' ' + i['payee_name']).lower() and abs(float(i['amount']) - amt) < 0.005 and i['date'] == r['ld203_date']]
        who = (x['lobbyist'] or {}).get('last_name') or x['registrant']['name']
        ld_ok = 'yes' if its and x['registrant']['name'] == r['firm'] else 'no'
        ld_where = f'{fn} {u[:8]} {who}: ' + '; '.join(f"{i['payee_name']} {i['date']} ${float(i['amount']):,.2f}" for i in its)
    # v10: a PAC's gift is dated by the PAC's own report (ruling R199): confirm that date on the PAC's report line itself
    pac_ok, pac_where = 'n/a', ''
    if r['pac_report_date']:
        m = re.search(r'file (\d+) line (\d+)', r['pac_filing'])
        x = (P / f'fec-{m.group(1)}.fec').read_text(encoding='latin-1').split('\n')[int(m.group(2)) - 1].rstrip('\r').split('\x1c')
        dt = x[19]; val = float(x[20])
        pac_ok = 'yes' if x[0].startswith('SB') and f'{dt[:4]}-{dt[4:6]}-{dt[6:]}' == r['pac_report_date'] and abs(val - amt) < 0.005 and x[24] in r['committee'] else 'no'
        pac_where = f'fec-{m.group(1)}.fec line {m.group(2)}: {x[0]} to {x[24]} {dt[:4]}-{dt[4:6]}-{dt[6:]} ${val:,.2f}'
    assert r['gift_date'] == (r['pac_report_date'] or r['committee_date'] or r['ld203_date'])
    out.append([r['member'], r['client_side'], r['giver'], r['firm'], 'named' if r['named_for_client_that_quarter'] == 'yes' else 'firm PAC' if r['item_class'] == 'firm PAC contribution' else 'other',
                r['committee'], r['committee_date'], r['ld203_date'], f'{amt:.2f}', fec_ok, ' | '.join(fec_where) or r['fec_filing_and_line'], ld_ok, ld_where,
                r['gift_date'], r['gift_date_basis'], r['pac_report_date'], pac_ok, pac_where, r['on_lobbyist_report'], r['on_committee_report'], r['from_2024']])
with open(T / 'lobby_confirm.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['member', 'side', 'giver', 'firm', 'split', 'committee', 'committee_date', 'ld203_date', 'usd', 'fec_line_confirmed', 'fec_where', 'ld203_item_confirmed', 'ld203_where',
                'gift_date', 'gift_date_basis', 'pac_report_date', 'pac_report_confirmed', 'pac_where', 'on_lobbyist_report', 'on_committee_report', 'from_2024'])
    w.writerows(out)
for o in out:
    print('\t'.join(o))
