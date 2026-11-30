"""v8 (Nvidia's side round, 2026-11-30): save the records the v8 statements rest on into pages/ with sha256 rows in pages/SOURCES.tsv
(rows added once, never removed; a changed file fails). (1) The Nvidia-side measurement's files (N = ../nvidia-side-20261130), copied whole;
(2) NVPAC's statement of organization and its one report (copied from N/nvpac); (3) Ro for Congress's 48-hour notice of Oct. 21, 2026 (FEC file
2034953, read out of the project's daily e-filing archive fec-efile-bulk/20261021.zip); (4) Khanna's House pages fetched 2026-11-30 by the round's
session (khanna.house.gov/about/our-district; clerk.house.gov/members/K000389), saved first to its scratchpad and passed as --fetched DIR.
Run: python3 -I tools/v8_pages.py --fetched DIR (idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, html, re, shutil, sys, zipfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
P = HERE / 'pages'
M = HERE.parents[2]
N = HERE.parent / 'nvidia-side-20261130'
FD = Path(sys.argv[sys.argv.index('--fetched') + 1]) if '--fetched' in sys.argv else None
FILES = [(f'nvside-{a.replace("/", "-")}', N / a, str(N / a), w, u) for a, w, u in [
    ('READ_SUMMARY.txt', 'Nvidia-side measurement (2026-11-30): summary, rule, results, controls', 'v8: Nvidia side, all cards'),
    ('CHECKS.txt', 'Nvidia-side measurement: its checks (Anthropic control reproduces rankings.tsv for all eight; 0 FAIL)', 'v8: basis of the comparison'),
    ('tables/by_member.tsv', 'Nvidia-side measurement: per member, Nvidia-employer and Anthropic-employer totals', 'v8: cards 1, 3, 10'),
    ('tables/gifts_nvidia.tsv', 'Nvidia-side measurement: every line read, with filing, line and transaction pointers', 'v8: card 3 givers, sources split'),
    ('tables/by_giver.tsv', 'Nvidia-side measurement: per giver (person key)', 'v8: card 3 givers table'),
    ('tables/gifts_nvidia_2020_2024.tsv', 'Nvidia-side measurement: 2020-2024 lines (FEC bulk files, the lake), kept apart', 'v8: card 3 earlier years'),
    ('tables/pac_gifts.tsv', 'Nvidia-side measurement: trade-group PAC gifts to the eight (SIA, ITI; TechNet none)', 'v8: card 3 trade-group line'),
    ('tables/pac_reports_read.tsv', 'Nvidia-side measurement: PAC reports read (NVPAC, SIA, ITI, TechNet)', 'v8: card 3 trade-group line'),
    ('tables/committees_read.tsv', 'Nvidia-side measurement: committees and reports read per member', 'v8: card 3 coverage'),
    ('nvpac/2009877.fec', 'NVIDIA Corporation Employees Federal PAC (C00960070), statement of organization (Form 1), dated 2026-08-27', 'v8: Nvidia’s PAC registered Aug. 27, 2026'),
    ('nvpac/2022059.fec', 'NVPAC report for 2026-08-17 to 2026-09-30 (Form 3X, Q3): receipts and operating spending only, no gift to a candidate or committee', 'v8: Nvidia’s PAC reported no gifts through Sept. 30'),
]]
FILES += [
    ('xc8-khanna-48h-2034953.fec', ('zip', M / 'fec-efile-bulk/20261021.zip', '2034953.fec'), str(M / 'fec-efile-bulk/20261021.zip') + '!2034953.fec',
     'Ro for Congress 48-hour notice (Form 6) filed 2026-10-21: Lane Allen Albanese, NVIDIA, Engineering Manager, $3,500, 2026-10-19; header gives district CA 17',
     'v8: the $3,500 Nvidia line no report covers yet; one of the three largest, confirmed on the filing'),
    ('xc8-khanna-our-district.html', (FD / 'our-district.html') if FD else None, 'https://khanna.house.gov/about/our-district',
     'Rep. Ro Khanna’s House website, “Our District”, fetched 2026-11-30: 17th District “encompasses cities in Santa Clara and Alameda counties”; lists “NVIDIA Headquarters”',
     'v8: card 3 district line'),
    ('xc8-clerk-K000389.html', (FD / 'clerk.house.gov_members_K000389.html') if FD else None, 'https://clerk.house.gov/members/K000389',
     'Clerk of the House, member profile, fetched 2026-11-30: “Ro Khanna California (CA) – 17th, Democrat”', 'v8: card 3 district number'),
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
            if isinstance(s, tuple):
                with zipfile.ZipFile(s[1]) as z:
                    dst.write_bytes(z.read(s[2]))
            else:
                assert s is not None and s.exists(), f'source missing for {name}'
                shutil.copy2(s, dst)
        if name in have:
            if have[name]['sha256'] != sha(dst):
                print('FAIL sha changed', name); return 1
        else:
            src.append({c: '' for c in cols} | {'file': name, 'sha256': sha(dst), 'source_path': origin, 'what': what, 'used_for': used})
    # controls: each saved page holds the words the card rests on
    assert 'encompasses cities in Santa Clara and Alameda counties' in (P / 'xc8-khanna-our-district.html').read_text(errors='replace')
    assert 'NVIDIA Headquarters' in (P / 'xc8-khanna-our-district.html').read_text(errors='replace')
    assert re.search(r'California \(CA\)\s*[–-]?\s*17th', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (P / 'xc8-clerk-K000389.html').read_text(errors='replace')))))
    assert 'Albanese\x1cLane' in (P / 'xc8-khanna-48h-2034953.fec').read_text(errors='replace')
    with open(P / 'SOURCES.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t'); w.writeheader(); w.writerows(src)
    stale = [r['file'] for r in src if (P / r['file']).exists() and sha(P / r['file']) != r['sha256']]
    print('pages saved;', len(src), 'rows; stale sha256 rows:', stale)
    return 0


if __name__ == '__main__':
    sys.exit(main())
