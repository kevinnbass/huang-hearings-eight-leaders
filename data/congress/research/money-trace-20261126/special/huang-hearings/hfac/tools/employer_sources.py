"""v10 (round 5, item C): employer source rule, both companies. For every counted gift from a person who lists Anthropic (tables/gifts.tsv) the employer on the
committee's own line (M/filings/<id>/<file>.fec, the line cited) is compared with the employer on every ActBlue or WinRed earmark of the same gift (the
nvidia-side measurement's raw conduit scan: every line of every conduit report version in force that names one of the six committees, Jan. 2025 - Oct. 14, 2026),
matched by committee, surname, amount (or a split in two halves) and a date within 3 days. Nvidia side: every committee line and every earmark to the six
committees whose employer or occupation matches Nvidia or its misspellings, by source, so that a gift either source files as Nvidia is seen.
Project rule applied the same way to both companies: rulings R10 and R36 (a gift counts when the conduit's line or the committee's own line files the company as
employer; where the two differ the card says what both show), R11 (first-filed line decides), R24 (a committee's line naming another employer with no Anthropic
line from either source is not counted).
Run: python3 -I tools/employer_sources.py [--plant]   writes tables/employer_sources.tsv and employer_sources_summary.tsv (or, with --plant, prints the planted count only)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, sys
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; M = HERE.parents[2]
N = M / 'special' / 'huang-hearings' / 'nvidia-side-20261130'
SIX = {'mast': ('C00632257', 'C00583161', 'C00583153'), 'meeks': ('C00430991', 'C00833319', 'C00377143')}
NV = re.compile(r'N[IV]{1,3}D[IE]{0,2}A', re.I); AN = re.compile(r'\bANTHROPIC|\bANTROPIC|\bANTRHOPIC', re.I)   # v10: word start ("BRIDGE PHILANTHROPIC" is not Anthropic)
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def iso(s): return f'{s[:4]}-{s[4:6]}-{s[6:8]}' if re.fullmatch(r'\d{8}', s or '') else ''
def conduit_lines():
    out = []
    for p in sorted((N / 'raw').glob('*.tsv')):
        lines = p.read_text(encoding='utf-8').split('\n'); head = lines[0].split('\t')
        if head[1] != 'conduit': continue
        for ln in lines[1:]:
            x = [v.strip().strip('"') for v in ln.split('|')]
            if not x[0].startswith('SA') or len(x) < 26: continue
            memo = (x[43] if len(x) > 43 else '') + ' ' + x[22] + ' ' + x[25]
            m = re.search(r'(C\d{8})', memo)
            out.append(dict(conduit={'C00401224': 'ActBlue', 'C00694323': 'WinRed'}.get(head[2], head[2]), file=head[3], tran=x[2], entity=x[5], surname=x[7].upper(),
                            first=x[8].upper(), date=iso(x[19]), amount=float(x[20] or 0), employer=x[23], occupation=x[24], earmarked_for=m.group(1) if m else ''))
    return out
def committee_line(cid, fn, ln):
    l = (M / 'filings' / cid / f'{fn}.fec').read_text(encoding='latin-1').split('\n')[int(ln) - 1]
    x = [v.strip('"') for v in l.rstrip('\r').split('\x1c')]
    return dict(employer=x[23] if len(x) > 23 else '', occupation=x[24] if len(x) > 24 else '', raw=l)
def full_lines():
    # v10: the full scan (any employer) of the conduit report versions in force for the counted gifts (tools/conduit_scan_givers.py)
    out = []
    for r in rd(T / 'conduit_giver_lines.tsv'):
        out.append(dict(conduit=r['conduit'], file=r['file'], tran=r['tran'], entity=r['entity'], surname=r['surname'], first=r['first'], date=iso(r['date']),
                        amount=float(r['amount'] or 0), employer=r['employer'], occupation=r['occupation'], earmarked_for=r['earmarked_for']))
    return out
def main(plant=False):
    con = conduit_lines(); full = full_lines()
    seen = {(c['file'], c['tran']) for c in con}
    con = con + [c for c in full if (c['file'], c['tran']) not in seen]
    if plant:   # control: an earmark of Mast's first counted gift filed with another employer
        g0 = rd(T / 'gifts.tsv')[0]
        con.append(dict(conduit='ActBlue', file='PLANT', tran='P', entity='IND', surname=g0['person_as_filed'].split(',')[0], first='', date=g0['date'], amount=float(g0['usd']),
                        employer='PLANTED OTHER CO', occupation='ENGINEER', earmarked_for=g0['filing_committee_id']))
    rows = []
    for g in rd(T / 'gifts.tsv'):
        cl = committee_line(g['filing_committee_id'], g['filing_file'], g['filing_line_no'])
        assert g['person_as_filed'].split(',')[0].upper() in cl['raw'].upper(), g
        sur = g['person_as_filed'].split(',')[0].upper(); d0 = date.fromisoformat(g['date']); a = float(g['usd'])
        ear = [c for c in con if c['earmarked_for'] == g['filing_committee_id'] and c['surname'] == sur and c['entity'] == 'IND' and c['date']
               and abs((date.fromisoformat(c['date']) - d0).days) <= 3 and (abs(c['amount'] - a) < .01 or abs(c['amount'] - 2 * a) < .01)]
        com_an = bool(AN.search(cl['employer'] + ' ' + cl['occupation']))
        ear_emp = sorted({c['employer'] for c in ear})
        differ = [c for c in ear if bool(AN.search(c['employer'] + ' ' + c['occupation'])) != com_an or (c['employer'].upper() != cl['employer'].upper() and not (AN.search(c['employer']) and AN.search(cl['employer'])))]
        rows.append(dict(side='anthropic', member=g['member'], seq=g['seq'], giver=g['person_as_filed'], date=g['date'], usd=g['usd'], committee=g['filing_committee_id'],
                         committee_line=f"{g['filing_file']}:{g['filing_line_no']}", committee_employer=cl['employer'], committee_occupation=cl['occupation'],
                         conduit_lines=len(ear), conduit_employers='; '.join(ear_emp) or '-', conduit_pointers='; '.join(f"{c['conduit']} {c['file']} {c['tran']}" for c in ear) or '-',
                         sources_differ='yes' if differ else 'no', rule='R10/R36: counted when either source files the company; committee line files Anthropic' if com_an else 'R10/R36: counted on the conduit line'))
    # Nvidia side: lines either source files as Nvidia, to the six committees (committee lines from N's own-filing scan; earmarks from the conduit scan)
    nvc = [c for c in con if c['earmarked_for'] in SIX['mast'] + SIX['meeks'] and NV.search(c['employer'] + ' ' + c['occupation'])]
    nvo = [r for r in rd(N / 'tables' / 'gifts_nvidia.tsv') if r['member'] in SIX and r.get('kind', '').startswith('counted')]
    for c in nvc: rows.append(dict(side='nvidia', member=[k for k, v in SIX.items() if c['earmarked_for'] in v][0], seq='-', giver=f"{c['surname']},{c['first']}", date=c['date'], usd=f"{c['amount']:.2f}",
                                   committee=c['earmarked_for'], committee_line='-', committee_employer='-', committee_occupation='-', conduit_lines=1, conduit_employers=c['employer'],
                                   conduit_pointers=f"{c['conduit']} {c['file']} {c['tran']}", sources_differ='?', rule='R10/R36'))
    an_ear = [c for c in con if c['earmarked_for'] in SIX['mast'] + SIX['meeks'] and AN.search(c['employer'] + ' ' + c['occupation'])]
    matched = {p for r in rows for p in r['conduit_pointers'].split('; ')}
    an_unmatched = [c for c in an_ear if f"{c['conduit']} {c['file']} {c['tran']}" not in matched]
    s = dict(anthropic_counted_gifts=sum(r['side'] == 'anthropic' for r in rows), anthropic_with_conduit_line=sum(r['side'] == 'anthropic' and r['conduit_lines'] > 0 for r in rows),
             anthropic_sources_differ=sum(r['side'] == 'anthropic' and r['sources_differ'] == 'yes' for r in rows),
             anthropic_conduit_lines_to_six=len(an_ear), anthropic_conduit_lines_unmatched=len(an_unmatched),
             nvidia_conduit_lines_to_six=len(nvc), nvidia_committee_lines_counted=len(nvo), nvidia_sources_differ=len(nvc) + len(nvo),
             conduit_lines_read_to_six=sum(c['earmarked_for'] in SIX['mast'] + SIX['meeks'] for c in con),
             rule='R10 and R36 (either the conduit\'s or the committee\'s own line filing the company counts; where they differ the card says what both show); R11 first-filed line; R24 another employer alone not counted; applied to both companies')
    if plant: print('planted sources_differ', s['anthropic_sources_differ']); return s
    with open(T / 'employer_sources.tsv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    with open(T / 'employer_sources_summary.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['measure', 'value']); w.writerows(s.items())
    for k, v in s.items(): print(k, v)
    return s
if __name__ == '__main__':
    main('--plant' in sys.argv)
