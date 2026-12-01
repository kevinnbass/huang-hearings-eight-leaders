"""v10 (reader round 5; lobbyist measurement v2), 2026-11-30.
(1) Save the v2 lobbyist measurement's files into pages/ as lob2-* with sha256 rows in pages/SOURCES.tsv; drop the row citing the round-1 summary
    (pages/lob-READ_SUMMARY.txt, superseded; the file stays on disk) and mark the other round-1 copies superseded.
(2) Rewrite tables/lobbyists_both.tsv and tables/lobbyists_both_gifts.tsv from the v2 tables (by script; every basis column carried: total with the
    committees' reports, the lobbyists' own reports alone, from 2024, named), and tables/lobbyists_coverage.tsv (the pair's committees, coverage end).
Run: python3 -I tools/v10_pages.py (idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
P, T = HERE / 'pages', HERE / 'tables'
L = HERE.parent / 'lobbyists-both-20261130'
KEYS = ['moolenaar', 'khanna']
FILES = [
    ('READ_SUMMARY.txt', 'Lobbyists of both companies to the eight leaders, v2 (summary written by its tools/summary2.py): rule, results on every basis, coverage', 'v10: lobbyist lines, cards 1, 3, 10'),
    ('CHANGES_v2.tsv', 'Lobbyist measurement: every change from v1 to v2, with cause and source', 'v10: what changed'),
    ('tables/by_member.tsv', 'Lobbyist measurement v2: per member and company, named / other / firm PAC; total; lobbyists\' own reports alone; with the committees\' reports; from 2023 and from 2024', 'v10: every lobbyist figure'),
    ('tables/gifts.tsv', 'Lobbyist measurement v2: every item read, counted yes/no, reason, PAC report date, pointers', 'v10: lobbyist lines, not-counted counts'),
    ('tables/coverage.tsv', 'Lobbyist measurement v2: per committee, every report and 48-hour notice on file as of Nov. 30, 2026, coverage end', 'v10: coverage dates on cards 3 and 10'),
    ('work/checks2_run3.out', 'Lobbyist measurement v2: its checks, third run', 'v10: basis'),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def wr(p, rows, cols):
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', extrasaction='raise'); w.writeheader(); w.writerows(rows)


def save():
    src = rd(P / 'SOURCES.tsv')
    cols = list(src[0])
    src = [r for r in src if r['file'] != 'lob-READ_SUMMARY.txt']
    for r in src:
        if r['file'] in ('lob-tables-by_member.tsv', 'lob-tables-gifts.tsv', 'lob-work-checks_final3.out') and not r['what'].startswith('SUPERSEDED'):
            r['what'] = 'SUPERSEDED by the lob2-* copy (v1 of the measurement): ' + r['what']
    have = {r['file']: r for r in src}
    for a, what, used in FILES:
        name = 'lob2-' + a.replace('/', '-')
        dst, s = P / name, L / a
        if not dst.exists() or (name not in have and sha(dst) != sha(s)):
            shutil.copy2(s, dst)
        assert sha(dst) == sha(s), f'{name}: the measurement changed since it was copied'
        row = {c: '' for c in cols} | {'file': name, 'sha256': sha(dst), 'source_path': str(s), 'what': what, 'used_for': used}
        if name in have:
            have[name].update(row)
        else:
            src.append(row)
    wr(P / 'SOURCES.tsv', src, cols)
    stale = [x['file'] for x in src if (P / x['file']).exists() and sha(P / x['file']) != x['sha256']]
    print('pages:', len(src), 'rows; stale:', stale)


BASIS = ['named_usd', 'named_gifts', 'other_usd', 'other_gifts', 'firmpac_usd', 'firmpac_gifts', 'total_usd', 'total_gifts',
         'lobbyist_reports_basis_usd', 'lobbyist_reports_basis_named_usd', 'with_committee_reports_usd', 'committee_reports_only_usd',
         'from2024_total_usd', 'from2024_named_usd', 'from2024_lobbyist_reports_basis_usd',
         'apart_inkind_or_reimbursed_usd', 'apart_uncashed_or_refunded_usd', 'apart_firm_own_item_usd', 'apart_company_pac_usd', 'in_doubt_usd']


def tables():
    bm = {r['member']: r for r in rd(P / 'lob2-tables-by_member.tsv')}
    g = [r for r in rd(P / 'lob2-tables-gifts.tsv') if r['member'] in KEYS]
    cov = [r for r in rd(P / 'lob2-tables-coverage.tsv') if r['member'] in KEYS]
    out = []
    for k in KEYS:
        b = bm[k]
        row = {'member_key': k}
        for side in ('anthropic', 'nvidia'):
            for f in BASIS:
                row[f'{side}_{f}'] = b[f'{side}_{f}']
            assert abs(sum(float(b[f'{side}_{x}_usd']) for x in ('named', 'other', 'firmpac')) - float(b[f'{side}_total_usd'])) < 0.005
            cs = [r for r in g if r['member'] == k and r['counted'] == 'yes' and r['client_side'] == side]
            assert abs(sum(float(r['amount']) for r in cs) - float(b[f'{side}_total_usd'])) < 0.005, (k, side)
            assert abs(sum(float(r['amount']) for r in cs if r['on_lobbyist_report'] == 'yes') - float(b[f'{side}_lobbyist_reports_basis_usd'])) < 0.005, (k, side)
            row[f'{side}_not_counted_before_registration'] = sum(1 for r in g if r['member'] == k and r['counted'] == 'no'
                                                                 and r['shown_apart_as'] == 'before or after registration' and f'({side} ' in r['reason'])
        c = {r['committee_id']: r for r in cov if r['member'] == k}
        row['coverage_end_by_committee'] = '; '.join(f'{cid} {c[cid]["role"]} {c[cid]["coverage_end"]}' for cid in sorted(c))
        row['ld203_through'] = '2026-06-30'
        row['source'] = 'pages/lob2-tables-by_member.tsv; pages/lob2-tables-gifts.tsv; pages/lob2-tables-coverage.tsv'
        out.append(row)
    wr(T / 'lobbyists_both.tsv', out, list(out[0]))
    keep = ['member', 'committee', 'giver', 'firm', 'client_side', 'item_class', 'named_for_client_that_quarter', 'ld203_date', 'committee_date',
            'pac_report_date', 'gift_date', 'gift_date_basis', 'amount', 'counted', 'reason', 'shown_apart_as', 'on_lobbyist_report', 'on_committee_report',
            'from_2024', 'ld203_filing_uuid', 'fec_filing_and_line']
    rows = [{('member_key' if c == 'member' else c): r[c] for c in keep} | {'source': 'pages/lob2-tables-gifts.tsv'} for r in g]
    wr(T / 'lobbyists_both_gifts.tsv', rows, list(rows[0]))
    seen, crow = set(), []
    for r in cov:
        if r['committee_id'] in seen:
            continue
        seen.add(r['committee_id'])
        crow.append({'member_key': r['member'], 'committee_id': r['committee_id'], 'committee': r['committee'], 'role': r['role'],
                     'report_coverage_end': r['report_coverage_end'], 'last_notice_line_date': r['last_notice_line_date'], 'coverage_end': r['coverage_end'],
                     'coverage_basis': r['coverage_basis'], 'source': 'pages/lob2-tables-coverage.tsv'})
    wr(T / 'lobbyists_coverage.tsv', crow, list(crow[0]))
    print('lobbyists_both v2:', [(o['member_key'], o['anthropic_total_usd'], o['nvidia_total_usd'], o['nvidia_named_usd'], o['nvidia_lobbyist_reports_basis_usd'],
                                  o['nvidia_from2024_total_usd'], o['nvidia_not_counted_before_registration'], o['anthropic_not_counted_before_registration']) for o in out])
    print('coverage:', [(r['member_key'], r['committee_id'], r['role'], r['coverage_end']) for r in crow])


if __name__ == '__main__':
    save()
    tables()
