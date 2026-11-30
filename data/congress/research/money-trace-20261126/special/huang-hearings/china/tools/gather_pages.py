"""Copy the saved pages this set rests on into pages/ (no refetch: every page was already saved on this machine), record where each came
from and its sha256 in pages/SOURCES.tsv, and write a text copy (.txt) for quote checks: html by BeautifulSoup, pdf by pdftotext -layout
(a text layer, not OCR). Run: python3 -I tools/gather_pages.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
NVP = Path('/mnt/data/projects/nvidia_huang/primary')
LM, LK = M / 'lanes/mt6-moolenaar/pages', M / 'lanes/mt6-khanna/pages'
CL = M / 'special/donor-lofgren-peter/pages'
# (local name, source file, original address or what it is, what the set uses it for)
PAGES = [
    ('intel-20261117-press.html', LM / 'press-20261117-intel.html', 'House Intelligence Committee press release, Nov. 17, 2026 (saved by lane mt6-moolenaar, row MOO-013)', 'Dec. 1 transcribed interview'),
    ('chairmen-letter-20261104.pdf', LM / 'letter-20261104.pdf', 'Letter of Nov. 4, 2026 from the three chairmen to Jensen Huang (lane mt6-moolenaar, MOO-012)', 'first request: brief the committees Nov. 18'),
    ('chinaselect-20261112-second-request.html', LM / 'ctx-08.html', 'Select Committee on China press release, Nov. 12, 2026 (MOO-067, MOO-116)', 'second request; four bills named'),
    ('chinaselect-20261123-statement.html', LM / 'ctx-01.html', 'Joint statement of the three chairmen, Nov. 23, 2026 (MOO-119)', 'interviews Dec. 1 and 2 as planned'),
    ('chinaselect-20261112-moolenaar-statement.html', LM / 'ctx-91.html', 'Moolenaar statement on Huang resignation, Nov. 12, 2026 (MOO-115)', 'his words'),
    ('hearing-20250625-transcript.pdf', LM / 'hearing-118428-transcript.pdf', 'Transcript, Select Committee hearing of June 25, 2025, Algorithms and Authoritarians (MOO-072, KH010)', 'both questioned Jack Clark'),
    ('hearing-20250625-transcript-nvstore.txt', NVP / 'house-hrg-zs00-20250625-transcript/text.txt', 'Same transcript, text copy in the nvidia saved-pages store (id house-hrg-zs00-20250625-transcript)', 'quote check'),
    ('khanna-letter-amodei-20260810.pdf', LK / 'letter-amodei-aug10.pdf', 'Letter of Aug. 10, 2026 to Dario Amodei signed by Khanna (lane mt6-khanna, KH038)', 'Khanna presses Anthropic'),
    ('khanna-select-dems-20260917.html', LK / 'hearing-announce-sep23.html', 'Select Committee Democrats press release, Sept. 17, 2026 (KH011)', 'Khanna presses Anthropic'),
    ('stanford-20260409-event.html', LK / 'stanford-nvidia-event.html', 'Stanford GSB event page, Apr. 9, 2026, Huang and Khanna (KH058)', 'counter-fact: shared stage with Huang'),
    ('stanforddaily-20260410.txt', NVP / 'tb-r4c-r6h28-61/text.txt', 'Stanford Daily, Apr. 10, 2026 (nvidia store id tb-r4c-r6h28-61)', 'counter-fact'),
    ('khanna-cnn-20261118.html', LK / 'cnn-nvidia-20261118.html', 'CNN, Nov. 18, 2026 (KH044)', 'Khanna on Nvidia'),
    ('khanna-ranking-member-20260107.txt', NVP / 'tb-r4c-r5s27-5/text.txt', 'khanna.house.gov release, Jan. 7, 2026 (nvidia store id tb-r4c-r5s27-5)', 'ranking member since Jan. 2026'),
    ('cl-committee-membership-current.html', CL / 'cl-committee-membership-current.html', 'congress-legislators committee-membership-current.yaml, fetched 2026-11-29 (saved by special/donor-lofgren-peter)', 'posts: chair and ranking member'),
    ('cl-committees-current.html', CL / 'cl-committees-current.html', 'congress-legislators committees-current.yaml, fetched 2026-11-29', 'committee name'),
    ('hfac-20261105-release.txt', NVP / 'house-hfac-letter-pr/text.txt', 'House Foreign Affairs press release, Nov. 5, 2026 (nvidia store id house-hfac-letter-pr)', 'first request released'),
]
BILLS = M / 'bills'
for b in ['hr2683', 'hr3447', 'hr5885', 'hr6875', 'hr8170']:
    PAGES.append((f'BILLSTATUS-119{b}.xml', BILLS / f'BILLSTATUS-119{b}.xml', f'govinfo BILLSTATUS 119 {b} (bills/SOURCES.tsv)', 'bill title, dates, roles'))
PAGES.append(('BILLSTATUS-119hr9340.xml', M / 'lanes/mt6-escobar/pages/BILLSTATUS-119hr9340.xml', 'govinfo BILLSTATUS 119 hr9340 (saved by lane mt6-escobar)', 'bill title, dates, roles'))

REPO = Path(_RCH)
PAGES += [
    ('repo-lobbying_family_reports.csv', REPO / 'research/lobbying_family_reports.csv', 'huang-three-chairmen-ties (published repo, register C091), research/lobbying_family_reports.csv', 'GAIN AI Act reports naming the act without a number'),
    ('repo-nv13_numbers.csv', REPO / 'research/nv13_numbers.csv', 'huang-three-chairmen-ties research/nv13_numbers.csv', 'reconcile: the repo figure for Moolenaar'),
    ('repo-google-political-ads-pfa-20260916.csv', REPO / 'sources/google-political-ads-pfa-20260916.csv', 'Google political-ads report rows for Public First Action, saved Sept. 16, 2026 (repo sources/)', 'ad naming Moolenaar'),
    ('repo-ad-moolenaar-mi2.txt', REPO / 'sources/ads/moolenaar-mi2.txt', 'Google Ads Transparency page for ad CR04292619503667249153, read 2026-11-13 (repo sources/ads/)', 'ad naming Moolenaar'),
    ('anthropic-20260721-pfa.html', LM / 'anthropic-20260721.html', 'anthropic.com, Jul. 21, 2026: another $20 million to Public First Action (lane mt6-moolenaar, MOO-009)', 'the $40 million and its stated restriction'),
    ('lda-7d16065c-aquia-2025q4.html', LM / 'lda-7d16065c.html', 'LD-2, Aquia Group for Anthropic, 2025 Q4 (MOO-050)', 'GAIN AI Act by name, no number'),
    ('lda-ba2fc44f-anthropic-2025q3.html', LM / 'lda-ba2fc44f.html', 'LD-2, Anthropic in-house, 2025 Q3 (MOO-062)', 'GAIN AI Act as S.Amdt. 3505'),
]

H = M / 'special/huang-hearings/hfac/pages'
PAGES += [
    ('chairmen-letter-20261112.pdf', H / 'hfac-letter-huang-20261112.pdf', 'Letter of Nov. 12, 2026 from the three chairmen to Huang, PDF from foreignaffairs.house.gov (copied from special/huang-hearings/hfac; nvidia store ms-gap-suits-huang-nov12-letter-f4dbbb)', 'closed-door, transcribed interview on Dec. 1'),
    ('chairmen-letter-20261112.ocr.txt', H / 'hfac-letter-huang-20261112.ocr.txt', 'machine reading (gemini-3.8-flash) of that scanned PDF, nvidia saved-pages store (copied from special/huang-hearings/hfac)', 'quote check'),
    ('repo-select-committee-letter-nov12.txt', REPO / 'sources/select-committee-letter-nov12.txt', 'three-chairmen repo: its reading of the same letter as posted by @ChinaSelect (sources/)', 'second reading of the letter'),
]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    from bs4 import BeautifulSoup
    out = HERE / 'pages'
    rows = []
    for name, src, what, use in PAGES:
        if not Path(src).exists():
            print('MISSING', src); sys.exit(1)
        dst = out / name
        shutil.copyfile(src, dst)
        h = sha(dst)
        assert h == sha(src)
        txt = ''
        if name.endswith('.pdf') and name != 'chairmen-letter-20261112.pdf':
            t = dst.with_suffix('.txt')
            r = subprocess.run(['pdftotext', '-layout', str(dst), str(t)])
            if r.returncode != 0:
                print('pdftotext failed', dst); sys.exit(1)
            txt = t.name
        elif name.endswith('.html'):
            s = BeautifulSoup(dst.read_bytes(), 'html.parser')
            for x in s(['script', 'style', 'noscript']):
                x.decompose()
            t = dst.with_suffix('.txt')
            t.write_text(re.sub(r'\n\s*\n+', '\n', s.get_text('\n')))
            txt = t.name
        rows.append({'file': name, 'sha256': h, 'source_path': str(src), 'what': what, 'used_for': use, 'text_copy': txt})
    with open(out / 'SOURCES.tsv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter='\t')
        w.writeheader(); w.writerows(rows)
    print('pages', len(rows))


if __name__ == '__main__':
    main()
