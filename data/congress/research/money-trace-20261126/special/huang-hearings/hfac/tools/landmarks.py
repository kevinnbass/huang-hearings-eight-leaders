"""Dated landmarks and quotations for the hfac pair, each resting on a saved page in pages/ (or a post in posts_all.tsv).
Run: python3 -I tools/landmarks.py  -> tables/landmarks.tsv, tables/quotes.tsv
Every row names its page and a passage that must appear on that page word for word (checks.py C3 reads pages/txt/).
Bill, report and vote dates are not typed here: they are read from tables/ (committee_votes.tsv, hr6875_report_dates.tsv, hr6875_roles.tsv)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'
def rd(n): return list(csv.DictReader(open(T / n, newline=''), delimiter='\t'))
votes = {r['code']: r for r in rd('committee_votes.tsv')}
roles = {r['member']: r for r in rd('hr6875_roles.tsv')}
rep = rd('hr6875_report_dates.tsv')
POSTS = 'posts_all.tsv'

# n, date, date_to, lane, kind, label (short, on the figure key), page, passage on the page
L = [
    (1, '2025-03-11', '', 'mast', 'contact', 'Mast hosts Dario Amodei, closed-door',
     'majorityleader-20250311-amodei.html', 'Chairman Mast hosted a full-committee, closed door roundtable with Anthropic CEO and Co-Founder Dario Amodei'),
    (2, '2025-07-28', '', 'meeks', 'contact', 'Meeks letter: controls are not trade leverage',
     'hfacdem-meeks-h20-20250728.html', 'Using these tools as leverage in commercial negotiations with an authoritarian competitor undermines their core purpose'),
    (3, roles['mast']['introduced'], '', 'both', 'bill', 'Mast files H.R. 6875; Meeks files H.R. 6879',
     'BILLSTATUS-119hr6879.xml', '<introducedDate>2025-12-18</introducedDate>'),
    (4, votes['hr6875']['date'], '', 'both', 'bill', 'H.R. 6875 approved; Meeks cosponsors',
     'BILLSTATUS-119hr6875.xml', votes['hr6875']['action_text']),
    (5, rep[0]['posted'], rep[-1]['posted'], 'anthropic', 'lobbying', 'Anthropic’s lobbying reports name H.R. 6875',
     '', ''),
    (6, '2026-05-04', '', 'committee', 'contact', 'Committee’s Silicon Valley gathering, as invited (who attended is not shown)',
     'axios-hfac-valley-20260501.web.txt', 'One informal gathering on May 4 will "bring together leaders from across the technology sector'),
    (7, '2026-07-17', '', 'anthropic', 'ads', 'Public First Action, Anthropic-funded: ads name Mast',
     'pfa-consensus-20260717.html', 'Rep. Brian Mast , FL-21'),
    (8, '2026-09-08', '', 'anthropic', 'company', 'Anthropic backs the bills, quits trade group ITI',
     'axios-iti-20260908-yahoo.html', "Anthropic supports all three bills and is ending its membership in ITI over the group's efforts to block them from passing."),
    (9, '2026-09-18', '', 'meeks', 'contact', 'Meeks letter cites Anthropic’s researchers',
     'hfacdem-ai-dialogue-letter-20260918.pdf', 'researchers from Anthropic and Open AI — America’s top two AI labs — warned the world'),
    (10, '2026-11-03', '', 'both', 'election', 'Election day', '', ''),
    # v5 (cross-check X01): the two joint letters of the three chairmen are two rows; the first (dated Nov. 4, released Nov. 5) asked for a briefing on Nov. 18,
    # only the second (Nov. 12) set the Dec. 1 interview or a subpoena. Not the first letter to Huang: Moolenaar and Krishnamoorthi wrote to him on April 16, 2025.
    (11, '2026-11-04', '', 'mast', 'contact', 'Joint letter (released Nov. 5): briefing Nov. 18',
     'hfac-letter-huang-20261104.txt', 'We formally request that you appear in room 2172 of the Rayburn House Office Building on November 18, 2026, to brief our committees.'),
    (12, '2026-11-12', '', 'mast', 'contact', 'Second letter: Dec. 1 interview or subpoena',
     'hfac-letter-huang-20261112.ocr.txt', 'we request that you appear for a closed-door, transcribed interview on December 1, 2026.'),
    (13, '2026-11-24', '', 'meeks', 'contact', 'Meeks calls for a public hearing',
     'hfacdem-meeks-public-hearing-20261124.html', 'A transcribed interview is critical to our oversight efforts but it should not replace a public hearing. Chairman Mast should convene one.'),
    (14, '2026-12-01', '', 'committee', 'hearing', 'Huang’s closed-door, transcribed interview',
     'hfac-huang-reinstatement-20261123.html', 'Jensen Huang and Tim Teter have confirmed they will appear for their transcribed interviews on December 1st and December 2nd as previously planned'),
]
assert roles['mast']['introduced'] == '2025-12-18' and roles['meeks']['role_date'] == votes['hr6875']['date']
with open(T / 'landmarks.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['n', 'date', 'date_to', 'lane', 'kind', 'label', 'page', 'passage'])
    for r in L: w.writerow(r)

# quotations printed on the cards: who, date, where, text (exact, as on the page or post)
Q = [
    ('mast', '2026-11-23', 'post', 'https://x.com/RepBrianMast/status/2124871506182197620', POSTS,
     'As Chairman of the @HouseForeignGOP, export controls on our most advanced AI chips has been a top priority.'),
    ('mast', '2026-11-23', 'post', 'https://x.com/RepBrianMast/status/2124871506182197620', POSTS, 'The American people deserve answers.'),
    ('mast', '2026-11-23', 'statement', 'with Moolenaar and Crawford, committee release', 'hfac-huang-reinstatement-20261123.html',
     'Jensen Huang and Tim Teter have confirmed they will appear for their transcribed interviews on December 1st and December 2nd as previously planned'),
    ('mast', '2026-11-09', 'TV', 'Fox News live page', 'fox-mast-20261109.html', 'If China gets American chips, then America loses'),
    ('mast', '2026-01-14', 'hearing', 'opening remarks, committee release', 'hfac-mast-opening-20260114.html',
     'Nvidia has made such good chips that if they were sold freely to the CCP, the CCP would likely overtake us in the AI arms race.'),
    ('meeks', '2026-11-24', 'statement', 'committee Democrats’ release', 'hfacdem-meeks-public-hearing-20261124.html',
     'A transcribed interview is critical to our oversight efforts but it should not replace a public hearing. Chairman Mast should convene one.'),
    ('meeks', '2026-01-21', 'markup', 'Roll Call', 'rollcall-overwatch-20260121.html',
     'While I wish the bill before us today directly prohibited the sale of H200s, it nevertheless puts in place robust guardrails that would delay those sales and allow for congressional review and oversight going forward,'),
    ('meeks', '2025-07-28', 'letter', 'with Rep. Krishnamoorthi, committee Democrats’ release', 'hfacdem-meeks-h20-20250728.html',
     'Using these tools as leverage in commercial negotiations with an authoritarian competitor undermines their core purpose,'),
    ('mast', '2026-06-25', 'event', 'Hudson Institute transcript', 'hudson-mast-20260625.html',
     'Anthropic identified holes in our system and then was able to fix them, and they alerted the United States of America ahead of time, so we won that.'),
    ('meeks', '2026-11-24', 'post', 'https://x.com/HouseForeign/status/2125242067693838588', POSTS,
     'Statement from Ranking Member @RepGregoryMeeks calling on NVIDIA CEO Jensen Huang to testify at a public committee hearing'),
    ('mast', '2026-06-25', 'event', 'Hudson Institute transcript', 'hudson-mast-20260625.html', 'We didn’t win.'),
    ('anthropic', '2026-07-21', 'statement', 'Anthropic’s page on its second gift', 'anthropic-publicfirst-20260721.html',
     'cannot be used to influence the election of any candidate for federal, state, or local office'),
    # v7 (reader round 3): what Mythos was, in Mast's words on the same page; Nvidia's closed-door meeting with the committee (rule 1: the same kind of fact for Nvidia)
    ('mast', '2026-06-25', 'event', 'Hudson Institute transcript', 'hudson-mast-20260625.html', 'a Mythos model that can go out there and circumvent security'),
    ('nvidia', '2025-05-02', 'news', 'Fortune, May 2, 2025', 'fortune-nvidia-hfac-20250502.txt',
     'Nvidia CEO, Jensen Huang, addressed the upcoming rules in a recent meeting with the House Foreign Affairs Committee.'),
    ('nvidia', '2025-05-02', 'news', 'Reuters, as republished by Dunya News (undated copy)', 'reuters-dunya-nvidia-hfac.txt',
     'The issues were raised during a closed-door meeting between Nvidia executives and the U.S. House of Representatives Foreign Affairs Committee on Thursday.'),
]
with open(T / 'quotes.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['member', 'date', 'kind', 'where', 'page', 'text'])
    for r in Q: w.writerow(r)
print('landmarks', len(L), 'quotes', len(Q))
