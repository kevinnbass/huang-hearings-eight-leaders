"""v4 (cross-check of 2026-11-30, xcheck-20261130/xcheck.tsv X04, X05, X06, X12): copy the few primary records the fixes rest on into pages/
(sha256 in pages/SOURCES.tsv; rows added once, never removed) and read them into three tables. No fetch: every file was already saved.
Writes pages/xc-*, tables/jfc.tsv, tables/nvidia_lobbyists_wider.tsv, tables/lobbyist_other_clients.tsv.
Run: python3 -I tools/xcheck_pages.py   (before tools/build_tables.py; idempotent)"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, json, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
P, T = HERE / 'pages', HERE / 'tables'
R = Path((_RCH + '/data/money/raw'))
HP = HERE.parent / 'hpsci/pages'
FILES = [
    ('xc-cm26_selected.txt', R / 'fec/bulk/cm26_selected.txt', 'FEC committee master rows (cm26), as saved by the three-chairmen repo; C00938795 MOOLENAAR VICTORY FUND, designation J', 'X04: Moolenaar has a joint fundraising committee'),
    ('xc-ari-pac-1982202.fec', R / 'fec/efile/C00893883/1982202.fec', 'ARI PAC (C00893883) FEC report 1982202 (three-chairmen repo raw/fec/efile)', 'X04: ARI PAC to Moolenaar Victory Fund, June 2, 2026'),
]
for f in sorted((R / 'fec/efile/C00938795').glob('*.fec')):
    FILES.append((f'xc-mvf-{f.name}', f, f'Moolenaar Victory Fund (C00938795) FEC report {f.stem} (three-chairmen repo raw/fec/efile)', 'X04: no Anthropic employee on its reports'))
FILES += [
    ('xc-ld203_items_three.jsonl', R / 'lda/ld203_items_three.jsonl', 'lda.gov LD-203 contribution reports naming the three chairmen, API rows saved by the three-chairmen repo', 'X05, X12: lobbyists’ gifts to Moolenaar'),
    ('xc-lda-nvidia-2025.json', R / 'lda/filings/nvidia-2025.json', 'lda.gov API filings, client_name=nvidia, 2025 (fetched 2026-11-12; repo raw/lda/filings)', 'X05: lobbyists named on Nvidia filings'),
    ('xc-lda-nvidia-2026.json', R / 'lda/filings/nvidia-2026.json', 'lda.gov API filings, client_name=nvidia, 2026 (fetched 2026-11-12; repo raw/lda/filings)', 'X05: lobbyists named on Nvidia filings'),
    ('xc-lda-navigators-ari.json', R / 'lda/network_filings/85071_59700__page_0001_20260929T081646Z.json', 'lda.gov API filings of Navigators Global (85071) for Americans for Responsible Innovation (59700), saved 2026-09-29 (repo raw/lda/network_filings)', 'X12: lobbyist named for ARI'),
    ('ld2-b0e6f976-3cb6-499d-885e-9ae42150c81e.html', HP / 'ld2-b0e6f976-3cb6-499d-885e-9ae42150c81e.html', 'LD-2, Fierce Government Relations for Anthropic, 2025 Q4, signed 1/20/2026, names S.3150 GAIN Act (copied from special/huang-hearings/hpsci/pages; https://lda.gov/filings/public/filing/b0e6f976-3cb6-499d-885e-9ae42150c81e/print/)', 'X06: the Senate-twin report on card 2'),
]
# v5 (combined-set number reader, 2026-11-30): the two Khanna records behind the memo-line and conduit-dating disclosures
FILES += [
    ('xc5-khanna-1901934.fec', HERE.parents[2] / 'filings/C00503185/1901934.fec', 'Ro for Congress (C00503185) FEC report 1901934, 2025 Q2 (Apr. 1-June 30, 2025), as saved by the money trace; lines 586-587 reattribution memo lines', 'v5: $7,000 reattributed to a person filed with employer Anthropic, memo lines, not counted'),
    ('xc5-fec-schedule-a-anthropic-p002.json', HERE.parents[4] / 'research/primary/C05-anthropic-employees-direct-giving/sched_a_2026_employer_ANTHROPIC_p002.json', 'FEC API schedule_a, contributor_employer ANTHROPIC, 2026 cycle, page 2 (saved by the pack, lane C05); holds ActBlue (C00401224) report 1909062 line SA11AI_718970028: $50, 2025-06-13, earmarked for Ro for Congress', 'v5: the one gift dated by the conduit’s report'),
]
# v6 (ruling R200 round, 2026-11-30): the report holding the counted Aug. 19, 2026 line flagged "Refund or reattribution will be made within 60 days"
FILES += [
    ('xc6-khanna-2025567.fec', HERE.parents[2] / 'filings/C00503185/2025567.fec', 'Ro for Congress (C00503185) FEC report 2025567, 2026 Q3 (July 1-Sept. 30, 2026), as saved by the money trace; line 3881 (Jandali, $3,500, 2026-08-19) flagged for refund or reattribution', 'v6: the flagged counted line on cards 8 and 9'),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    src = list(csv.DictReader(open(P / 'SOURCES.tsv', newline='', encoding='utf-8'), delimiter='\t'))
    cols = list(src[0])
    have = {r['file'] for r in src}
    for name, s, what, used in FILES:
        dst = P / name
        if not dst.exists() or sha(dst) != sha(s):
            shutil.copy2(s, dst)
        if name not in have:
            src.append({c: '' for c in cols} | {'file': name, 'sha256': sha(dst), 'source_path': str(s), 'what': what, 'used_for': used})
        else:
            for r in src:
                if r['file'] == name and r['sha256'] != sha(dst):
                    print('FAIL sha changed', name); return 1
    with open(P / 'SOURCES.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t'); w.writeheader(); w.writerows(src)
    ok = True
    # --- X04: joint fundraising committees of the pair (committee master: designation J; name or the pack's joint-gap table)
    cm = [ln.split('|') for ln in (P / 'xc-cm26_selected.txt').read_text().split('\n') if ln.strip()]
    jrows = []
    for x in cm:
        if x[8] == 'J' and any(n in x[1].upper() for n in ('MOOLENAAR', 'KHANNA')):
            cid = x[0]
            fec = sorted(P.glob(f'xc-mvf-*.fec')) if cid == 'C00938795' else []
            anth, lines = 0, 0
            for f in fec:
                for ln in f.read_text(errors='replace').split('\n'):
                    if ln.startswith('SA'):
                        lines += 1
                        anth += 'anthropic' in ln.lower()
            ari = [ln.split('\x1c') for ln in (P / 'xc-ari-pac-1982202.fec').read_text(errors='replace').split('\n') if cid in ln and ln.startswith('SB')]
            jrows.append({'member_key': 'moolenaar' if 'MOOLENAAR' in x[1].upper() else 'khanna', 'committee_id': cid, 'committee': x[1], 'designation': x[8],
                          'reports_on_file': len(fec), 'receipt_lines': lines, 'anthropic_lines': anth,
                          'ari_pac_date': f'{ari[0][19][:4]}-{ari[0][19][4:6]}-{ari[0][19][6:8]}' if ari else '', 'ari_pac_usd': ari[0][20] if ari else '',
                          'source': 'pages/xc-cm26_selected.txt; pages/xc-mvf-*.fec; pages/xc-ari-pac-1982202.fec'})
    # the pack's own joint-gap table names the same committee (and none for Khanna): control that the committee master read can see a hit
    jg = list(csv.DictReader(open(HERE.parents[2] / 'moneytxt_joint_gap.tsv', newline=''), delimiter='\t'))
    if {r['committee_id'] for r in jg if r['key'] == 'moolenaar'} != {r['committee_id'] for r in jrows if r['member_key'] == 'moolenaar'} or any(r['key'] == 'khanna' for r in jg) or any(r['member_key'] == 'khanna' for r in jrows):
        print('FAIL jfc vs moneytxt_joint_gap'); ok = False
    if not jrows or any(r['receipt_lines'] == 0 for r in jrows):
        print('FAIL jfc read'); ok = False
    with open(T / 'jfc.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(jrows[0]), delimiter='\t'); w.writeheader(); w.writerows(jrows)
    # --- X05 / X12: LD-203 items to Moolenaar from lobbyists at firms registered for Nvidia (or for ARI)
    def filings(p):
        d = json.load(open(p)); return d['results'] if isinstance(d, dict) else d
    QN = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}
    nvf = filings(P / 'xc-lda-nvidia-2025.json') + filings(P / 'xc-lda-nvidia-2026.json')
    ari = filings(P / 'xc-lda-navigators-ari.json')

    def named(fl, reg, year, q):
        fs = [f for f in fl if f['registrant']['name'] == reg and f['filing_year'] == year and QN.get(f['filing_period']) == q]
        return fs, {(l['lobbyist']['first_name'] + ' ' + l['lobbyist']['last_name']).upper() for f in fs for a in f.get('lobbying_activities', []) for l in a.get('lobbyists', [])}
    nv_regs = {f['registrant']['name'] for f in nvf if 'NVIDIA' in f['client']['name'].upper()}
    wide, other = [], []
    for ln in open(P / 'xc-ld203_items_three.jsonl', encoding='utf-8'):
        d = json.loads(ln)
        for it in d.get('contribution_items_matching', []):
            if 'MOOLENAAR' not in (it['payee_name'] or '').upper():
                continue
            reg = d['registrant']['name']
            lob = ((d.get('lobbyist') or {}).get('first_name', '') + ' ' + (d.get('lobbyist') or {}).get('last_name', '')).strip().upper()
            y, q = int(it['date'][:4]), (int(it['date'][5:7]) - 1) // 3 + 1
            base = {'date': it['date'], 'usd': it['amount'], 'registrant': reg, 'filer_type': d['filer_type'], 'lobbyist': lob,
                    'payee': it['payee_name'], 'ld203_uuid': d['filing_uuid']}
            if reg in nv_regs and it['date'] >= '2025-01-01':
                fs, nm = named(nvf, reg, y, q)
                wide.append(base | {'client': 'NVIDIA CORPORATION', 'firm_filed_for_client_that_quarter': 'yes' if fs else 'no',
                                    'lobbyist_named_on_client_filings_that_quarter': 'yes' if lob in nm else 'no',
                                    'client_filing_uuids': ' '.join(f['filing_uuid'] for f in fs), 'names_on_those_filings': '; '.join(sorted(nm))})
            if reg.startswith('NAVIGATORS GLOBAL'):
                fs, nm = named(ari, reg, y, q)
                other.append(base | {'client': 'AMERICANS FOR RESPONSIBLE INNOVATION', 'firm_filed_for_client_that_quarter': 'yes' if fs else 'no',
                                     'lobbyist_named_on_client_filings_that_quarter': 'yes' if lob in nm else 'no',
                                     'client_filing_uuids': ' '.join(f['filing_uuid'] for f in fs), 'names_on_those_filings': '; '.join(sorted(nm))})
    wide.sort(key=lambda r: r['date']); other.sort(key=lambda r: r['date'])
    nvt = {r['key']: r for r in csv.DictReader(open(T / 'nvidia.tsv', newline=''), delimiter='\t')}
    listed = sum(float(r['usd']) for r in wide if r['lobbyist_named_on_client_filings_that_quarter'] == 'yes' and r['filer_type'] == 'lobbyist')
    if abs(listed - float(nvt['moolenaar']['nv_lob_usd'])) > 0.005:   # control: the named-lobbyist part must equal the figure card 8 printed in v3
        print('FAIL nvidia named part', listed, nvt['moolenaar']['nv_lob_usd']); ok = False
    for name, rows in (('nvidia_lobbyists_wider.tsv', wide), ('lobbyist_other_clients.tsv', other)):
        with open(T / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
    # the Navigators items must be among the three rows card 9 reads from lobbyists/lob_not_counted.tsv
    lr = [r for r in csv.DictReader(open(T / 'anthropic_lobbyist_rows.tsv', newline=''), delimiter='\t') if r['table'].endswith('lob_not_counted.tsv')]
    # (the saved LD-203 rows start in 2024, so the two 2023 items are not among them; each Navigators item read here must be one of those rows)
    if not other or not {(r['date'], f"{float(r['usd']):.2f}") for r in other} <= {(r['date'], f"{float(r['amount_usd']):.2f}") for r in lr}:
        print('FAIL navigators items differ from lob_not_counted'); ok = False
    print('xcheck pages and tables written' if ok else 'WITH FAILS', len(jrows), len(wide), len(other))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
