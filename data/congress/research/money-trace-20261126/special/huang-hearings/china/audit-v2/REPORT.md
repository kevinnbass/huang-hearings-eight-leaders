# China set v2 (v2.1): re-read of the changed elements and the round-1 dispositions

Auditor: a reader who did not build or first audit the set (2026-11-29 local). Read only; written only in audit-v2/.
Inputs: build/cards_text.tsv, build/china-1..9.png (all nine looked at whole), build/timeline_placed.tsv, build/timeline_marks.tsv,
tables/*, pages/* (SOURCES.tsv sha256 recomputed), the .fec filings named in tables/gifts.tsv and tables/not_counted.tsv,
M/lobbyists/*, M/bills/anthropic_report_bills.tsv, M/donor_gifts.tsv, research/posts-study-20261126/posts_all.tsv,
the three-chairmen repo at 56d2478, /home/kevin/nvidia/research/lobbyist_gifts_map.csv; rulings.tsv R199.

## Counts
58 rows in findings.tsv: 42 elements + 16 dispositions. confirmed 49, wording 7, wrong 2, not supported 0, cannot check 0.

## Not confirmed
- V2-12 (card 2 figure, wrong): Moolenaar's May 20, 2026 gift dot is centred at y=71, above the lane rule at y=76: it sits in the "Their committee" lane. C22 checks marks against each other, not against lane rules.
- V2-28 (card 6, wrong; v2 regression): "he reposted the committee 7 times". In the window he reposted @ChinaSelect 15 times; 7 of them name Huang or Nvidia. v1 had the qualifier.
- V2-13 (card 2 figure, wording): Khanna's $500 dot sits on the Moolenaar/Khanna rule; both post bands touch the next lane's rule. Khanna's band reads as part of the Anthropic-reports row.
- V2-14 (card 2 legend, wording): "(Moolenaar’s: reposts)" implies Khanna's band is all his own. It covers 5 posts, one a repost (@Elex_Michaelson, Nov. 23).
- V2-22 (card 1, wording): "Nothing found from Anthropic’s PAC or from its registered lobbyists". Card 9 lists 7 lobbyist rows found and read but not counted. "Nothing counted" would agree with card 9.
- V2-27 (card 6, wording): the box header "his own words" sits over the "See you December 1" repost, which is the committee's words.
- V2-31 (card 7, wording; carried from v1): "a minority hearing". The release says "a first-of-its-kind virtual hearing" and never says "minority".
- Dispositions CH-A1-27 and CH-A1-52 (wording): marked fixed, but they carry V2-14 and V2-27/V2-28 respectively.

## Fairness read (every headline, v2 sentences)
- No headline or card-2 row sets a gift date beside an act as an interval. No "N days", no "after his last gift", no shading and no before/after line remain.
- Card 7's after-the-letter box is gone.
- Card 5's "Before Huang" orders the two appearances, not gifts.
- No v2 sentence states a motive or characterises anyone. Every quotation was checked word for word against its saved page or post row.
- Baseline recomputed: 98.97% of counted Anthropic-employee dollars to serving members are dated after June 25, 2025 ($7,072,115.98 of $7,145,847.98). No card uses after-framing, so none needs it.
- One point for the session to judge, not counted as a defect (V2-07): in card 2's date list, Khanna's Sept. 20–25, 2026 gifts are the row directly above his Oct. 1 MATCH cosponsorship. No interval is printed, and the rows come from the stated rule.
- Gift dates follow R199: individuals' gifts carry the receiving committee's Schedule A dates. No PAC gift is in this set.

## Controls
- Overlap check: the same pairwise test, run on the placed marks, found no pair, and V2-12 shows the placement data can show a defect.
- Nvidia "not searched": the map that lacks Khanna holds 7 Moolenaar rows.
- Repost count: the same query finds 7 Huang/Nvidia reposts, which equals card 2's 7-post band for Moolenaar.
- Sources: sha256 was recomputed for all 32 files (0 mismatches). The repo-* copies equal the repo at 56d2478.

audit: complete
