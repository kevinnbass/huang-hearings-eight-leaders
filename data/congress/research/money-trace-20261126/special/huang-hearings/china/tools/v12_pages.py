"""v12 (reader round 7; lobbyist measurement v3; earlier years v3), 2026-11-30.
(1) Save the v3 lobbyist measurement's files into pages/ as lob3-* and the earlier-years committee measurement (committees-v3) as nvc3-*, with sha256 rows
    in pages/SOURCES.tsv; the lob2-* rows are marked SUPERSEDED (their copies stay on disk, unchanged).
(2) Rewrite tables/lobbyists_both.tsv, lobbyists_both_gifts.tsv, lobbyists_coverage.tsv from the lob3 copies (tools/v10_pages.tables with the lob3 prefix),
    and write tables/lobbyists_in_doubt.tsv (the pair's rows of in_doubt.tsv).
Run: python3 -I tools/v12_pages.py (idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
P, T = HERE / 'pages', HERE / 'tables'
L = HERE.parent / 'lobbyists-both-20261130'
C3 = HERE.parent / 'nvidia-side-20261130/spelling-v2/committees-v3'
KEYS = ['moolenaar', 'khanna']
FILES = [
    ('lob3-', L, 'READ_SUMMARY.txt', 'Lobbyist measurement v3: summary (one Mast gift added; the eight $63,400; four lines in doubt)', 'v12: card 10 lobbyist figures'),
    ('lob3-', L, 'CHANGES_v3.tsv', 'Lobbyist measurement: every change from v2 to v3', 'v12: what changed'),
    ('lob3-', L, 'tables/by_member.tsv', 'Lobbyist measurement v3: per member and company, every basis', 'v12: every lobbyist figure'),
    ('lob3-', L, 'tables/gifts.tsv', 'Lobbyist measurement v3: every item read, counted yes/no, reason, match_basis', 'v12: lobbyist lines, not-counted counts'),
    ('lob3-', L, 'tables/coverage.tsv', 'Lobbyist measurement v3: per committee coverage end', 'v12: coverage dates on card 10'),
    ('lob3-', L, 'tables/in_doubt.tsv', 'Lobbyist measurement v3: lines matching a lobbyist name but giving no employer or another; not counted', 'v12: card 10 in-doubt sentence (Khanna 2 lines)'),
    ('lob3-', L, 'cards_affected.tsv', 'Lobbyist measurement v3: card wording affected per set (china card 10: $63,150 -> $63,400)', 'v12'),
    ('nvc3-', C3, 'READ_SUMMARY.txt', 'Earlier years, every committee (committees-v3): summary', 'v12: card 3 earlier-years clause holds'),
    ('nvc3-', C3, 'by_member_v3.tsv', 'Earlier years v3 per member (Khanna $8,250, 8 people by name key; Moolenaar $0; Anthropic $0)', 'v12: card 3 earlier-years clause; 7 by person vs 8 by name'),
    ('nvc3-', C3, 'cards_affected.tsv', 'Earlier years v3: cards affected (china card 3: keep)', 'v12'),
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
    for r in src:
        if r['file'].startswith('lob2-') and not r['what'].startswith('SUPERSEDED'):
            r['what'] = 'SUPERSEDED by the lob3-* copy (v2 of the measurement): ' + r['what']
    have = {r['file']: r for r in src}
    for pre, root, a, what, used in FILES:
        name = pre + a.replace('/', '-')
        dst, s = P / name, root / a
        shutil.copy2(s, dst)
        assert sha(dst) == sha(s)
        row = {c: '' for c in cols} | {'file': name, 'sha256': sha(dst), 'source_path': str(s), 'what': what, 'used_for': used}
        if name in have:
            have[name].update(row)
        else:
            src.append(row)
    wr(P / 'SOURCES.tsv', src, cols)
    print('pages rows', len(src))


def tables():
    sys.path.insert(0, str(HERE / 'tools'))
    import v10_pages as v
    src = Path(v.__file__).read_text().split('def tables():', 1)[1].split("\n\nif __name__", 1)[0].replace('lob2-', 'lob3-').replace("'lobbyists_both v2:'", "'lobbyists_both v3:'")
    ns = dict(v.__dict__)
    exec('def tables():' + src, ns)
    ns['tables']()
    d = [r for r in rd(P / 'lob3-tables-in_doubt.tsv') if r['member'] in KEYS]
    keep = ['member', 'committee_id', 'committee', 'date', 'amount', 'name_as_filed', 'employer_as_filed', 'occupation_as_filed', 'fec', 'firm', 'company',
            'lobbyist', 'match_basis', 'decision', 'status']
    wr(T / 'lobbyists_in_doubt.tsv', [{('member_key' if c == 'member' else c): r[c] for c in keep} | {'source': 'pages/lob3-tables-in_doubt.tsv'} for r in d],
       ['member_key'] + keep[1:] + ['source'])
    print('in doubt (pair):', [(r['member'], r['date'], r['amount'], r['employer_as_filed']) for r in d])


if __name__ == '__main__':
    save()
    tables()
