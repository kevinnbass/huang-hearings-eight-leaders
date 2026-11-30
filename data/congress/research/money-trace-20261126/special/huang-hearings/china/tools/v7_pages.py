"""v7 (audit-r3 fix round, 2026-11-30): save the primary records the v7 changes rest on into pages/ with sha256 rows in pages/SOURCES.tsv
(rows added once, never removed; a changed file fails). (1) The two 2023 LD-203 reports (lobbyists' own reports) behind card 9's 2023 items,
fetched from lda.gov (the Senate's lobbying-disclosure site) on 2026-11-30 by the round's session (curl, saved first to its scratchpad, passed here
as --fetched DIR); (2) the Public First Action ad records copied from the three-chairmen repo's data/ads_key/raw (Google's ad report, the station
disclosure form at WXMI naming Moolenaar, the voice-over reading). Run: python3 -I tools/v7_pages.py --fetched DIR (idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, json, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
P = HERE / 'pages'
AK = Path((_RCH + '/data/ads_key/raw'))
FD = Path(sys.argv[sys.argv.index('--fetched') + 1]) if '--fetched' in sys.argv else None
LD = ['843c82d7-1e87-4bd2-a787-f106e65db8ce', 'ac4c688e-f17e-45fc-ae7b-1bf32bd3ec4b']
FILES = [(f'xc7-ld203-{u}.json', (FD / f'{u}.json') if FD else None, f'https://lda.gov/api/v1/contributions/{u}/',
          'lda.gov LD-203 contribution report (lobbyist’s own report), fetched 2026-11-30 by the v7 round', 'v7: card 9, the 2023 lobbyist items re-read') for u in LD]
FILES += [
    ('xc7-google-political-ads-creative-stats.csv', AK / 'google/google-political-ads-creative-stats.csv', str(AK / 'google/google-political-ads-creative-stats.csv'),
     'Google political ads report, creative stats (three-chairmen repo data/ads_key/raw, from Google’s bundle, read 2026-11-30); row CR04292619503667249153', 'v7: the PFA ad, dates and district'),
    ('xc7-fcc-wxmi-b5e3119e.txt', AK / 'fcc/txt/b5e3119e-5951-463d-b7ff-bea69689d089.txt', str(AK / 'fcc/txt/b5e3119e-5951-463d-b7ff-bea69689d089.txt'),
     'FCC political file, WXMI disclosure form (text of the PDF): federal candidate referenced: John Moolenaar', 'v7: the PFA ad refers to Moolenaar'),
    ('xc7-ad_voiceover.tsv', AK / 'readings/ad_voiceover.tsv', str(AK / 'readings/ad_voiceover.tsv'),
     'Two machine transcriptions of the saved PFA videos (three-chairmen repo reading); ad CR04292619503667249153: “Congressman John … won’t let that happen”', 'v7: the PFA ad praises him'),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    src = list(csv.DictReader(open(P / 'SOURCES.tsv', newline='', encoding='utf-8'), delimiter='\t'))
    cols = list(src[0])
    have = {r['file']: r for r in src}
    for name, s, origin, what, used in FILES:
        dst = P / name
        if not dst.exists():
            assert s is not None and s.exists(), f'source missing for {name}'
            shutil.copy2(s, dst)
        if name in have:
            if have[name]['sha256'] != sha(dst):
                print('FAIL sha changed', name); return 1
        else:
            src.append({c: '' for c in cols} | {'file': name, 'sha256': sha(dst), 'source_path': origin, 'what': what, 'used_for': used})
    for u in LD:   # control: each saved report holds its Moolenaar item
        d = json.load(open(P / f'xc7-ld203-{u}.json'))
        assert any('oolenaar' in (i['payee_name'] + i['honoree_name']).lower() for i in d['contribution_items']), u
    with open(P / 'SOURCES.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t'); w.writeheader(); w.writerows(src)
    # stale check over every row (the number reader's refresh rule): report, never rewrite silently
    stale = [r['file'] for r in src if (P / r['file']).exists() and sha(P / r['file']) != r['sha256']]
    print('pages saved;', len(src), 'rows; stale sha256 rows:', stale)
    return 0


if __name__ == '__main__':
    sys.exit(main())
