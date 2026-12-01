"""v11 (reader round 6; measurements B1-B3), 2026-11-30.
Save the three measurements' files this round takes figures or wording from into pages/ with sha256 rows in pages/SOURCES.tsv:
  B1 chip-export bills (M/special/chip-bills-gap-20261130), B2 Nvidia spelling and refunds (../nvidia-side-20261130/spelling-v2: the pair is
  unchanged), B3 employer on two filings (M/rulings.tsv row R201; M/special/employer-conflicts-reverse-20261130: no row for the pair's committees).
Run: python3 -I tools/v11_pages.py (idempotent: a row whose copy and source already match is left alone)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
P = HERE / 'pages'
FILES = [
    ('cb-READ_SUMMARY.txt', M / 'special/chip-bills-gap-20261130/READ_SUMMARY.txt', 'Chip-export bills measurement: rule, the 22 bills, what the project lists miss, the eight leaders', 'v11 B1: card 6 list'),
    ('cb-leaders.tsv', M / 'special/chip-bills-gap-20261130/leaders.tsv', 'Chip-export bills measurement: each leader\'s chip-export bills, role, date, report counts (Moolenaar 8, Khanna 1)', 'v11 B1: card 6 list, tables/other_subject_bills.tsv chip_export'),
    ('cb-contradictions.tsv', M / 'special/chip-bills-gap-20261130/contradictions.tsv', 'Chip-export bills measurement: sentences each set prints that it contradicts, with corrected wording', 'v11 B1: card 6 "12 more", H.R. 6322'),
    ('nvsp2-READ_SUMMARY.txt', HERE.parent / 'nvidia-side-20261130/spelling-v2/READ_SUMMARY.txt', 'Nvidia side, spellings and refunds v2: summary', 'v11 B2: no change for the pair'),
    ('nvsp2-by_member_v2.tsv', HERE.parent / 'nvidia-side-20261130/spelling-v2/by_member_v2.tsv', 'Nvidia side v2 per member (Khanna $22,760 / 22 / 74 and 2020-24 $8,250 unchanged; Moolenaar $0)', 'v11 B2: no change for the pair'),
    ('nvsp2-cards_affected.tsv', HERE.parent / 'nvidia-side-20261130/spelling-v2/cards_affected.tsv', 'Nvidia side v2: cards affected per set (china: unchanged)', 'v11 B2'),
    ('ecr-conflicts.tsv', M / 'special/employer-conflicts-reverse-20261130/conflicts.tsv', 'Employer on two filings, both directions, Anthropic side: every conflict (none on the pair\'s committees)', 'v11 B3: Anthropic side zero'),
    ('rulings-R201.tsv', None, 'M/rulings.tsv header and row R201 (gift counts when either filing names the company, both directions, both companies; the card says what each shows)', 'v11 B3: cards 3 and 10'),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    src = list(csv.DictReader(open(P / 'SOURCES.tsv', newline='', encoding='utf-8'), delimiter='\t'))
    cols = list(src[0])
    have = {r['file']: r for r in src}
    for name, path, what, used in FILES:
        if path is None:   # one row of the shared rulings table, copied with its header
            lines = (M / 'rulings.tsv').read_text(encoding='utf-8').split('\n')
            row = [ln for ln in lines if ln.startswith('R201\t')]
            assert len(row) == 1
            (P / name).write_text(lines[0] + '\n' + row[0] + '\n', encoding='utf-8')
            spath = str(M / 'rulings.tsv') + ' (row R201)'
        else:
            shutil.copyfile(path, P / name)
            assert sha(P / name) == sha(path)
            spath = str(path)
        rec = {c: '' for c in cols}
        rec.update({'file': name, 'sha256': sha(P / name), 'source_path': spath, 'what': what, 'used_for': used})
        if name in have:
            have[name].update(rec)
        else:
            src.append(rec)
    with open(P / 'SOURCES.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t'); w.writeheader(); w.writerows(src)
    print('saved', len(FILES), 'files; SOURCES rows', len(src))


if __name__ == '__main__':
    main()
