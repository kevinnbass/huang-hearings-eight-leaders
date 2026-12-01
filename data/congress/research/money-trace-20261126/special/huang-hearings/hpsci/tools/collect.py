"""Copy the saved pages this set cites into pages/ (copies, never moves) and write pages/SOURCES.tsv (id, url, origin path, sha256, bytes, what it is for).
Run: python3 -I tools/collect.py   (idempotent: a copy whose sha256 equals the origin's is left as is)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, shutil, json
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]                      # research/money-trace-20261126
ROOT_ = M.parents[1]                     # congress
PRI = Path((_RNV + '/research/primary'))
L = M / 'lanes'
P = HERE / 'pages'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
ROWS = [
 # id, origin, url, use
 ('hfac-20261105-release.html', PRI/'house-hfac-letter-pr/body.html', 'https://foreignaffairs.house.gov/news/press-releases/chairmen-mast-moolenaar-and-crawford-request-jensen-huang-brief-congress-on-link-to-chinese-intelligence-asset', 'first request to Huang, published Nov. 5, 2026 (nvidia store id house-hfac-letter-pr)'),
 ('hfac-20261104-letter.pdf', PRI/'art-own-hfac-letter-1104/body.pdf', 'https://foreignaffairs.house.gov/sites/evo-subsites/republicans-foreignaffairs.house.gov/files/evo-media-document/11.4.26nvidialetter.pdf', 'the Nov. 4 letter, signed by the three chairmen'),
 ('hfac-20261104-letter.txt', PRI/'art-own-hfac-letter-1104/text.txt', 'https://foreignaffairs.house.gov/sites/evo-subsites/republicans-foreignaffairs.house.gov/files/evo-media-document/11.4.26nvidialetter.pdf', 'text layer of the Nov. 4 letter (nvidia store)'),
 ('hfac-20261112-release.html', L/'mt6-crawford/pages/hfac-huang-nov12.html', 'https://foreignaffairs.house.gov/news/press-releases/chairmen-mast-moolenaar-and-crawford-send-second-request-to-jensen-huang-and-nvidia-to-brief-congress-on-the-chinese-intelligence-asset', 'second request; "Congress must immediately pass the AI OVERWATCH Act, Chip Security Act, MATCH Act, and Remote Access Security Act in the NDAA"'),
 ('hfac-20261123-release.html', L/'mt6-crawford/pages/hfac-huang-nov23.html', 'https://foreignaffairs.house.gov/news/press-releases/chairmen-mast-moolenaar-and-crawford-release-statement-on-jensen-huang-s-reinstatement', 'chairmen on the reinstatement'),
 ('hfac-20251219-overwatch-release.html', L/'mt6-crawford/pages/hfac-overwatch-release.html', 'https://foreignaffairs.house.gov/news/press-releases/chairman-mast-introduces-ai-overwatch-act-to-secure-america-s-technological-dominance', 'Crawford at the AI OVERWATCH Act launch'),
 ('hpsci-20260421-joint-china.html', L/'mt6-crawford/pages/hpsci-joint-china-20260421.html', 'https://intelligence.house.gov/2026/04/21/chairmen-crawford-mast-statement-on-joint-briefing-on-tech-competition-with-china/', 'Crawford and Mast on export controls'),
 ('aol-20261115-crawford-thehill.html', L/'mt6-crawford/pages/thehill-crawford-nov15.html', 'https://www.aol.com/articles/crawford-says-premature-place-blame-190607000.html', 'The Hill report of Crawford on The Hill Sunday, Nov. 15'),
 ('fox-20261122-live.html', L/'mt6-crawford/pages/fox-nov22-live.html', 'https://www.foxnews.com/live-news/ai-news-markets-correction-11-22-26', 'Fox News: Crawford on the Lutnick letter (nine days earlier) and the NDAA'),
 ('anthropic-20251118-nvidia-partnership.html', L/'mt6-crawford/pages/anthropic-nvidia-partnership.html', 'https://www.anthropic.com/news/microsoft-nvidia-anthropic-announce-strategic-partnerships', 'Anthropic: partnership with Nvidia'),
 ('anthropic-20260721-public-first.html', L/'mt6-crawford/pages/anthropic-jul-public-first.html', 'https://www.anthropic.com/news/donation-public-first-action', 'Anthropic: "we support policy efforts to tighten export controls on advanced chips"'),
 ('heck-20261122-post.html', L/'sweep-endorsed-bills/pages/anthropic-heck-chip.html', 'https://www.teapaw.org/SarahKHeck/status/2124299523094954480', 'Sarah Heck post of Nov. 22, 2026 (mirror page; author and date from the X embed below)'),
 ('heck-20261122-embed.json', L/'sweep-endorsed-bills/pages/anthropic-heck-endorsement.json', 'https://publish.x.com/oembed?url=https://x.com/SarahKHeck/status/2124299523094954480', 'X oEmbed: author Sarah Heck, date November 22, 2026'),
 ('aspen-agenda-heck-title.txt', L/'mt6-amo/pages/aspen-amo-500033911-web.txt', 'https://disclosures-clerk.house.gov/gtimages/MT/2026/500033911.pdf#page=12', 'House travel filing agenda: "Sarah Heck, Head of Public Policy, Anthropic"'),
 ('npr-kunc-20261110-himes.html', L/'mt6-himes/pages/kunc-himes-nvidia.html', 'https://www.kunc.org/2026-11-10/rep-jim-himes-d-conn-on-the-national-security-implications-of-the-nvidia-scandal', 'NPR Morning Edition transcript, Himes, Nov. 10'),
 ('cbs-20261115-himes.html', L/'mt6-himes/pages/cbs-himes-nvidia.html', 'https://www.cbsnews.com/news/jim-himes-connecticut-democrat-face-the-nation-transcript-11-15-2026/', 'Face the Nation transcript, Himes, Nov. 15'),
 ('hpscidem-20250516-middle-east.html', L/'mt6-himes/pages/himes-middle-east-ai.html', 'https://democrats-intelligence.house.gov/news/documentsingle.aspx?DocumentID=1380', 'Himes and others on the Middle East AI deals, May 16, 2025'),
 ('meritalk-20260512-himes.html', L/'mt6-himes/pages/meritalk-himes-mythos.html', 'https://www.meritalk.com/articles/pentagon-cto-says-anthropic-wont-be-dod-vendor-but-mythos-raises-national-security-stakes/', 'MeriTalk: Himes on the Pentagon and Anthropic, May 12, 2026'),
 ('cl-committee-membership-current.html', M/'special/donor-lofgren-peter/pages/cl-committee-membership-current.html', 'https://github.com/unitedstates/congress-legislators (committee-membership-current.yaml)', 'committee posts (HLIG: Crawford Chairman, Himes Ranking Member)'),
]
for u in ['342832c2-08e4-49cf-99d3-8c0a79549a6c','90cc74f3-1bd5-40c1-bba0-8d6e00fbb200','eae91755-71b5-4876-89fa-b65a1e0fb75a','9389667a-a5ea-4572-bf77-a71207627990',
          '812e5787-90df-48ef-a801-500468d63047','7c921e66-2c9a-4838-afc6-82fc4633c673','2cc797fa-e091-4272-96a3-bc0f11dc1c3e','d0b9f104-2212-4fcc-8304-5c978c366768',
          'f1f12efe-e53f-4396-886b-2fb674e4e22e','b0e6f976-3cb6-499d-885e-9ae42150c81e','7d16065c-e4c6-465e-8b1b-1dc1e0bd3105','ba2fc44f-6b7a-42c0-abc8-a833ef824d69']:
    ROWS.append((f'ld2-{u}.html', L/f'mt6-crawford/pages/ld2-{u}.html', f'https://lda.gov/filings/public/filing/{u}/print/', 'LD-2 lobbying report filed for Anthropic'))
for b in ['hr3447','hr5885','hr6875','hr8170','hr2683']:
    ROWS.append((f'BILLSTATUS-119{b}.xml', M/'bills'/f'BILLSTATUS-119{b}.xml', f'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119{b}.xml', 'bill status: sponsor, cosponsors and dates, titles'))
ROWS.append(('bill-119hr9624-rh.html', L/'mt6-crawford/pages/bill-9624-rh.html', 'https://www.govinfo.gov/content/pkg/BILLS-119hr9624rh/html/BILLS-119hr9624rh.htm', 'H.R. 9624 as reported: Crawford introduced it July 9, 2026; reported Nov. 18, 2026'))
ROWS.append(('chinaselect-20261112-letter.png', Path((_RCH + '/sources/select-committee-letter-nov12.png')), 'https://pbs.twimg.com/media/HW962j_XEAAQb33.png?name=orig', 'the chairmen’s Nov. 12 letter to Huang (image attached to https://x.com/ChinaSelect/status/2121064505367240850); copy from the published chairmen repository'))
ROWS.append(('chinaselect-20261112-letter-reading.txt', Path((_RCH + '/sources/select-committee-letter-nov12.txt')), 'https://pbs.twimg.com/media/HW962j_XEAAQb33.png?name=orig', 'the repository builder’s reading of the Nov. 12 letter image; the quoted sentences were checked against the image in this round'))
ROWS.append(('atlantic-20251105-geotech.html', M/'lanes/mt6-obernolte'.replace('research/money-trace-20261126/','')/'pages/atlantic-launch.html', 'https://www.atlanticcouncil.org/news/press-releases/atlantic-council-launches-geotech-commission-on-artificial-intelligence/', 'Atlantic Council GeoTech Commission roster: "Sarah Heck, Head of External Affairs, Anthropic" (Nov. 5, 2025)'))
# v5 (cross-check X02, X09): the April 16, 2025 Moolenaar-Krishnamoorthi letter to Huang, and H.R. 9624's bill status (a member of the govinfo bulk zip)
B = Path((_RCH + '/data'))
ROWS.append(('chinaselect-20250416-nvidia-letter.pdf', B/'committees/raw/letters/2025-04-16_Nvidia-Letter.pdf', 'https://chinaselectcommittee.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/Nvidia%20Letter.pdf', 'Moolenaar and Krishnamoorthi to Huang, April 16, 2025 (Select Committee on China)'))
ROWS.append(('chinaselect-20250416-nvidia-letter.txt', B/'committees/raw/letters/2025-04-16_Nvidia-Letter.txt', 'https://chinaselectcommittee.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/Nvidia%20Letter.pdf (pdftotext -layout, chairmen repository MANIFEST.sha256)', 'text of the April 16, 2025 letter: dated April 16, 2025; to Mr. Jensen Huang; signed John Moolenaar, Chairman, and Raja Krishnamoorthi, Ranking Member'))
# v5 (card 3 re-read): the LDA API listings for Anthropic and Nvidia as the chairmen repository saved them (its raw/MANIFEST.sha256 gives the URLs)
for f, u in [('anthropic-2024', 'client_name=anthropic&filing_year=2024&page_size=25'), ('anthropic-2025', 'client_name=anthropic&filing_year=2025&page_size=25'),
             ('anthropic-2026', 'client_name=anthropic&filing_year=2026&page_size=25'), ('anthropic-2026-p2', 'client_name=anthropic&filing_year=2026&page=2&page_size=25'),
             ('nvidia-2024', 'client_name=nvidia&filing_year=2024&page_size=25'), ('nvidia-2025', 'client_name=nvidia&filing_year=2025&page_size=25'),
             ('nvidia-2026', 'client_name=nvidia&filing_year=2026&page_size=25')]:
    ROWS.append((f'lda-api-{f}.json', B/f'lobbying/raw/lda/{f}.json', f'https://lda.gov/api/v1/filings/?{u}', 'LDA API filing list (all filings for the client and year; read for the card 3 re-read, audit-xcheck/)'))
ZIPROWS = [('BILLSTATUS-119hr9624.xml', B/'lobbying/raw/billstatus/bulk/BILLSTATUS-119-hr.zip', 'BILLSTATUS-119hr9624.xml',
            'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr9624.xml', 'H.R. 9624 bill status: introduced July 9, 2026; ordered reported by voice vote July 20, 2026; reported Nov. 18, 2026')]
for n in ['1705', '3150', '4456', '4281', '4615']:   # v5 (card 3 re-read): the Senate companions' bill status
    ZIPROWS.append((f'BILLSTATUS-119s{n}.xml', B/'lobbying/raw/billstatus/bulk/BILLSTATUS-119-s.zip', f'BILLSTATUS-119s{n}.xml',
                    f'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s{n}.xml', 'Senate bill status (companion check, card 3 re-read)'))
# v6 (audit-r2): the LD-203 reports behind the two lobbyists' gifts to Crawford (chairmen repository raw file, its MANIFEST gives the API query),
# H.R. 3514's status file (short title), and Himes for Congress's Q3 2025 report (FEC 1920779, the Bills redesignation memo lines)
ROWS.append(('ld203-items-three.jsonl', B/'money/raw/lda/ld203_items_three.jsonl', 'https://lda.gov/api/v1/contributions/?contribution_honoree=<Mast|Moolenaar|Crawford>&filing_year=<2024..2026>',
             'LD-203 reports naming the three chairmen as honorees (Andy Keiser, Navigators Global, 8aa234bf; Jasmine Zaki, Ballard Partners, e86ac139)'))
ROWS.append(('BILLSTATUS-119hr3514.xml', M/'lanes/mt6-omar/pages/BILLSTATUS-119hr3514.xml', 'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr3514.xml',
             'H.R. 3514 bill status: short title (Himes cosponsor)'))
ZIPROWS.append(('fec-1920779.fec', M/'fec-efile-bulk/20251015.zip', '1920779.fec', 'https://docquery.fec.gov/dcdev/posted/1920779.fec',
                'Himes for Congress, July-Sept. 2025 report: the Steven Bills lines (a $7,000 gift and its redesignation memo lines)'))
# v7 (audit-r3): the receiving committee's report of Andy Keiser's gift (Rural America Counts PAC, FEC 1976862, Apr. 1-30, 2026; line SA11A.16427 dated Apr. 14),
# and the published chairmen report's README (its title and date, named on card 7)
ROWS.append(('fec-1976862.fec', B/'money/raw/fec/efile/C00570770/1976862.fec', 'https://docquery.fec.gov/dcdev/posted/1976862.fec',
             'Rural America Counts PAC (Crawford’s leadership PAC), April 2026 monthly report: Andrew Keiser, Navigators Global, $3,500 received Apr. 14, 2026'))
ROWS.append(('chairmen-repo-README.md', Path((_RCH + '/README.md')), 'https://github.com/kevinnbass/huang-three-chairmen-ties',
             'the published report on the three chairmen (title, status line and date as its README prints them)'))
# v8 (Nvidia's side): the measurement of gifts from people who list Nvidia as their employer, counted by the Anthropic rule
# (special/huang-hearings/nvidia-side-20261130; its tables and the Nvidia PAC's own filings), AnthroPAC's own reports for July and Sept. 2026,
# and the Form 1 statements of organization that name the sponsors of the leadership PACs AnthroPAC gave to on those days
NV = M / 'special/huang-hearings/nvidia-side-20261130'
for f, use in [('tables/by_member.tsv', 'Nvidia-side measurement: per member, gifts from people who list Nvidia (and, as control, Anthropic) as employer; Crawford and Himes $0'),
               ('tables/gifts_nvidia.tsv', 'Nvidia-side measurement: every line read (counted, conduit, notice, memo, unitemized) with its FEC filing pointer'),
               ('tables/committees_read.tsv', 'Nvidia-side measurement: the committees and reports read per member (Crawford 3 committees, Himes 2; through Oct. 14, 2026)'),
               ('tables/control_anthropic.tsv', 'Nvidia-side measurement: the same code with employer Anthropic reproduces the rankings (Crawford $45,500, Himes $29,000)'),
               ('tables/pac_reports_read.tsv', 'Nvidia-side measurement: the PAC reports read (NVPAC; SIA, ITI, TechNet PACs)'),
               ('tables/pac_gifts.tsv', 'Nvidia-side measurement: trade-group PAC gifts to the eight leaders (none to Crawford or Himes)'),
               ('READ_SUMMARY.txt', 'Nvidia-side measurement: summary and what was searched'),
               ('CHECKS.txt', 'Nvidia-side measurement: its checks (0 FAIL), with the Anthropic control')]:
    ROWS.append(('nvidia-side-' + f.split('/')[-1], NV / f, 'special/huang-hearings/nvidia-side-20261130/' + f, use))
ROWS.append(('nvpac-2009877.fec', NV / 'nvpac/2009877.fec', 'https://docquery.fec.gov/dcdev/posted/2009877.fec', 'NVIDIA Corporation Employees Federal PAC (C00960070), Form 1 statement of organization, Aug. 27, 2026; connected organization NVIDIA Corporation'))
ROWS.append(('nvpac-2022059.fec', NV / 'nvpac/2022059.fec', 'https://docquery.fec.gov/dcdev/posted/2022059.fec', 'NVPAC report Aug. 17-Sept. 30, 2026: its only report; no gift to any candidate or committee (Schedule B: 15 operating expenses)'))
for fn, use in [('2007147', 'Anthropic PBC Political Action Committee (C00946111), monthly report for July 2026: every gift dated July 7, 2026'),
                ('2031402', 'Anthropic PBC Political Action Committee (C00946111), monthly report for Sept. 2026: every gift dated Sept. 25, 2026')]:
    ROWS.append((f'anthropac-{fn}.fec', M / f'filings/C00946111/{fn}.fec', f'https://docquery.fec.gov/dcdev/posted/{fn}.fec', use))
ROWS.append(('roster-serving.csv', ROOT_ / 'research/roster_serving.csv', 'project table research/roster_serving.csv (the House Clerk\'s and Senate\'s lists)', 'serving members and their FEC candidate ids (maps AnthroPAC\'s recipients to members)'))
for fn, day, use in [('1883402', '20250401', 'Alabama First PAC, Form 1: leadership PAC sponsor Katie Britt (S2AL00145)'),
                     ('2049605', '20261125', 'Winning For America PAC, Form 1: leadership PAC sponsor Eric Schmitt (S2MO00544)'),
                     ('1880275', '20250313', 'House Conservatives Fund, Form 1: no sponsoring candidate named')]:
    ZIPROWS.append((f'fec-{fn}.fec', M / f'fec-efile-bulk/{day}.zip', f'{fn}.fec', f'https://docquery.fec.gov/dcdev/posted/{fn}.fec', use))
# v9 (lobbyists, both companies): the lobbyists-both measurement (special/huang-hearings/lobbyists-both-20261130), the receiving committees' own reports
# of each counted gift to Crawford and Himes, and the LD-203 reports (as the measurement pulled them from lda.gov) that list them
LB = M / 'special/huang-hearings/lobbyists-both-20261130'
for f, use in [('tables/by_member.tsv', 'lobbyists-both measurement: per member, lobbyists\' and firm PACs\' gifts, Anthropic\'s firms and Nvidia\'s firms, split named / other / firm PAC'),
               ('tables/gifts.tsv', 'lobbyists-both measurement: every gift read, counted or not, with its LD-203 and FEC pointers'),
               ('tables/roster.tsv', 'lobbyists-both measurement: the firms registered for each company, with dates, and the lobbyists named'),
               ('READ_SUMMARY.txt', 'lobbyists-both measurement (v2, written by its tools/summary2.py): the rule, the results, what is not yet public'),
               # v10: the corrected measurement's change list, coverage per committee and its checks (the v1 summary is no longer cited: same path, v2 bytes)
               ('CHANGES_v2.tsv', 'lobbyists-both measurement: every change from v1 to v2 (re-dated PAC rows, counted/not counted)'),
               ('tables/coverage.tsv', 'lobbyists-both measurement v2: every report and 48-hour notice on file per committee, and the coverage end of each'),
               ('tools/checks2.py', 'lobbyists-both measurement v2: its checks, each with a control')]:
    ROWS.append(('lobbyists-both-' + f.split('/')[-1], LB / f, 'special/huang-hearings/lobbyists-both-20261130/' + f, use))
for cid, fn, use in [('C00462374', '1995534', 'Crawford for Congress, report covering April 2026: Jasmine Zaki (Ballard Partners) $2,000 + $500, Apr. 30, 2026'),
                     ('C00462374', '2037456', 'Crawford for Congress, report covering Jan.-March 2026 (amended): Matthew Leffingwell (Tiber Creek Group) $1,000, Mar. 31, 2026'),
                     ('C00434191', '1965764', 'Himes for Congress, Jan.-March 2026 report: Robert Robilliard $1,000 (Feb. 2) and the Brownstein firm PAC $1,000 (received Feb. 9; the PAC dates it Jan. 29)'),
                     ('C00434191', '2014801', 'Himes for Congress, April-June 2026 report: Jason Rosenstock (Thorn Run Partners) $500, Apr. 23, 2026')]:
    ROWS.append((f'fec-{fn}.fec', M / f'filings/{cid}/{fn}.fec', f'https://docquery.fec.gov/dcdev/posted/{fn}.fec', use))
# v10: the Brownstein firm PAC's own report (BHFS-E PC PAC, C00390583), which dates its $1,000 to Himes Jan. 29, 2026 (line 120)
ROWS.append(('fec-1947386.fec', LB / 'fec/files/C00390583/1947386.fec', 'https://docquery.fec.gov/dcdev/posted/1947386.fec',
             'BHFS-E PC PAC (Brownstein Hyatt Farber Schreck PAC), report covering Jan. 2026: $1,000 to Himes for Congress dated Jan. 29, 2026 (line 120)'))
for fn in ['reg85071-2026-p001', 'reg401104288-2026-p001', 'reg20744-2026-p001', 'reg20744-2023-p001', 'reg7257-2026-p003', 'reg7257-2026-p004', 'reg400534596-2026-p002']:
    ROWS.append((f'ld203-{fn}.json', LB / f'raw/ld203/{fn}.json', 'https://lda.gov/api/v1/contributions/?registrant_id=' + fn.split('-')[0][3:] + '&filing_year=' + fn.split('-')[1],
                 'LD-203 contribution reports of the registrant (lobbyists and firm), as the lobbyists-both measurement pulled them (raw/MANIFEST.tsv)'))
# v11 (r6 brief B1-B3): the three measurements of 2026-11-30, copied whole (sha256 below)
CBG = M / 'special/chip-bills-gap-20261130'
for fn, use in [('READ_SUMMARY.txt', 'chip-export bills: what the project lists miss (22 measures; Crawford five, Himes none)'),
                ('leaders.tsv', 'chip-export bills of the eight leaders with Anthropic and Nvidia report counts (Crawford: H.R. 3447, 5885, 6322, 6875, 8170)'),
                ('contradictions.tsv', 'corrected wording per set and card (hpsci card 4 headline, table head, table foot)'),
                ('bills.tsv', 'the 22 chip-export measures and the borderline ones, with reasons')]:
    ROWS.append((f'chipgap-{fn}', CBG / fn, 'measurement special/chip-bills-gap-20261130/' + fn, use))
ROWS.append(('BILLSTATUS-119hr6322.xml', CBG / 'pages/BILLSTATUS-119hr6322.xml', 'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr6322.xml',
             'bill status: H.R. 6322, Stop Stealing our Chips Act (Kean); Crawford cosponsor April 21, 2026; CRS summary'))
SPV = M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2'
for fn, use in [('READ_SUMMARY.txt', 'Nvidia employer spellings and refunds v2: Crawford and Himes $0 in both periods (unchanged)'),
                ('by_member_v2.tsv', 'Nvidia side by member, v2'), ('cards_affected.tsv', 'card wording changed by v2 (hpsci: every Nvidia figure unchanged)'),
                ('refunds.tsv', 'refunds to counted Nvidia givers'), ('first_filed.tsv', 'lines decided by the first-filed rule'), ('new_lines.tsv', 'lines added by the v2 spelling list')]:
    ROWS.append((f'nvspell2-{fn}', SPV / fn, 'measurement special/huang-hearings/nvidia-side-20261130/spelling-v2/' + fn, use))
ECR = M / 'special/employer-conflicts-reverse-20261130'
for fn, use in [('READ_SUMMARY.txt', 'employer on two filings (committee vs conduit), both directions (ruling R201)'),
                ('conflicts.tsv', 'every counted line whose two filings give different employers (none for Crawford or Himes)'),
                ('card_sentences.tsv', 'card sentences per conflict (none for Crawford or Himes)'),
                ('pairs.tsv', 'every counted line paired with its other filing (11 Crawford/Himes lines: 6 same, 5 not through a conduit)')]:
    ROWS.append((f'emprev-{fn}', ECR / fn, 'measurement special/employer-conflicts-reverse-20261130/' + fn, use))
# v12 (r7 brief): METR's own about page (card 2's not-counted line), the lobbyists v3 files, the committees v3 files
ROWS.append(('metr-about.html', PRI / 'ea-ag-quoted-3/body.html', 'https://metr.org/about', 'METR about page (nvidia store ea-ag-quoted-3, fetched 2026-11-24): "METR ... is a nonprofit"; "Model Evaluation and Threat Research"'))
LB3 = M / 'special/huang-hearings/lobbyists-both-20261130'
for fn, use in [('CHANGES_v3.tsv', 'lobbyists v3: the one gift added (Mast)'), ('tables/in_doubt.tsv', 'lobbyists v3: lines in doubt, not counted (none for Crawford or Himes)'),
                ('cards_affected.tsv', 'lobbyists v3: wording per set (hpsci unchanged on every basis)')]:
    ROWS.append(('lobbyists-both-v3-' + fn.split('/')[-1], LB3 / fn, 'measurement special/huang-hearings/lobbyists-both-20261130/' + fn, use))
CV3 = M / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/committees-v3'
for fn, use in [('READ_SUMMARY.txt', 'every committee of the eight, 2020-2026: Crawford and Himes $0 from people who list Nvidia in both periods'),
                ('by_member_v3.tsv', 'by member, both companies, both periods'), ('committees.tsv', 'the 59 committees read'),
                ('cards_affected.tsv', 'wording per set (no hpsci row)'), ('shared_context.tsv', 'shared joint committees, context only')]:
    ROWS.append((f'nvcomm3-{fn}', CV3 / fn, 'measurement special/huang-hearings/nvidia-side-20261130/spelling-v2/committees-v3/' + fn, use))
out = []
for pid, src, url, use in ROWS:
    dst = P / pid
    if not dst.exists() or sha(dst) != sha(src):
        shutil.copyfile(src, dst)
    out.append([pid, url, str(src), sha(dst), str(dst.stat().st_size), use])
import zipfile
for pid, z, member, url, use in ZIPROWS:
    dst = P / pid
    data = zipfile.ZipFile(z).read(member)
    if not dst.exists() or dst.read_bytes() != data:
        dst.write_bytes(data)
    out.append([pid, url, f'{z}!{member}', sha(dst), str(dst.stat().st_size), use])
# pages this folder fetched itself (fetch_log.tsv)
for r in csv.reader(open(P / 'fetch_log.tsv'), delimiter='\t'):
    if r[3] == '200':
        f = P / r[7]
        out.append([r[7], r[1], 'fetched by tools/fetch.py ' + r[6], sha(f), str(f.stat().st_size), 'fetched for this set'])
# v8: FEC API committee records fetched by this round (2026-11-30; the key is never stored): designation and sponsor of the PACs AnthroPAC gave to
for c in ['C00439521', 'C00326439', 'C00821058', 'C00826362']:
    f = P / f'fec-api-committee-{c}.json'
    out.append([f.name, f'https://api.open.fec.gov/v1/committee/{c}/', 'fetched 2026-11-30 with scripts/fec_trace.get (read only)', sha(f), str(f.stat().st_size), 'FEC committee record: designation (leadership PAC) and sponsor_candidate_ids'])
with open(P / 'SOURCES.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['file', 'url', 'origin', 'sha256', 'bytes', 'use']); w.writerows(out)
print(len(out), 'sources')
