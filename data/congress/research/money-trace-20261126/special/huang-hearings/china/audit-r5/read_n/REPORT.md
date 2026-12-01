# Number-and-quotation read, set china (audit-r5, read_n)

Read: the ten pages audit-r5/copy_n/china-1.html to china-10.html (text, SVG text and data- attributes). Checked against the primary records: the committees' own .fec reports (Khanna C00503185, Moolenaar C00561530, Moolenaar Victory Fund C00938795, TULIP PAC C00583526, 48-hour notices to 2026-11-02), ActBlue's and WinRed's reports themselves (12 ActBlue and 6 WinRed filings streamed and filtered for lines earmarked to either committee), AnthroPAC, NVPAC, SIA, ITI and TechNet PAC reports, lake FEC itemized tables for 2019-24, the saved LD-2 filings of Anthropic, its firms and Nvidia and its firms, the saved LD-203 reports, the BILLSTATUS files, the hearing transcript, the letters, the releases and posts_all.tsv. Every sum, count, person count, median, day count and figure position was recomputed by script.

## Counts by verdict (findings.tsv, 128 rows)
- confirmed: 121
- wrong: 4 rows (3 separate findings; one cross-card row restates two of them)
- wording: 3
- not supported: 0
- cannot check: 0 (limits listed below)

## Non-confirmed findings, most serious first

1. BLOCKING, card 4 headline. Printed: "$12,000 to Moolenaar on May 16–20, 2026". The record: $21,000 (Tao Lin $7,000 on May 16, Trenton Bricken $7,000 on May 19, Peter Lofgren $7,000 on May 20; filings/C00561530/1993939.fec lines 70, 75, 83). The figure label and the bursts box on the same card already say $21,000 in 3 gifts. Fix: "and $21,000 to Moolenaar on May 16–20, 2026".

2. BLOCKING, card 3, lobbyists paragraph. Printed: "$2,265 from Steven Pfrang of BGR Government Affairs". The record: $2,625 ($875 each on Sept. 30, 2025, Dec. 31, 2025 and March 31, 2026; 1920520.fec l.174, 1972977.fec l.83, 1962240.fec l.170; LD-203 6dbeac15 and 1f67a7dc). As printed, $2,265 plus the $250 Tiber Creek gift does not add up to the $2,875 on the same line. Fix: "$2,625 from Steven Pfrang".

3. BLOCKING, card 10, "Dec. 1." line. Printed: "the chairmen's letters of Nov. 4 and Nov. 12 ('a closed-door, transcribed interview on December 1, 2026')". Only the Nov. 12 letter has those words. The Nov. 4 letter asks for "a joint, closed-door briefing" on Nov. 18, 2026 (pages/chairmen-letter-20261104.txt). Fix: "the chairmen's letter of Nov. 12 ('a closed-door, transcribed interview on December 1, 2026'); their Nov. 4 letter had asked for a closed-door briefing on Nov. 18."

4. POLISH, card 3, "Earlier, kept apart: $8,250 to Khanna from 7 people who list Nvidia, 2019–24". The sum is right. The 7 holds if (a) the four Vaidya name forms (ANI; ANI SUDHIR; ANIRUDDHA; ANIRUDDHA SUDHIR) are one person, which is well supported: same Sunnyvale computer engineer at Nvidia, and the middle name Sudhir appears with both first names; and (b) Mike Pritchard's $500 of Sept. 11, 2024 is counted from ActBlue's line ("UCI & NVIDIA"). But Khanna's own report itemises that same gift (15E) with employer UC Irvine, and the set's rule is to count from the receiving committee's line. On that rule the figure is $7,750 from 6 people. Fix (either): print $7,750 from 6 people, or keep $8,250 from 7 and add "(one listed 'UCI & Nvidia' to ActBlue; Khanna's report lists UC Irvine)".

5. POLISH, card 9. "We ask that you publicly release the logs regarding the incident." The sentence goes on ("and answer the following questions by August 24, 2026:"), yet the card adds a period inside the quotation marks with no ellipsis. The meaning is unchanged. Optional fix: add an ellipsis.

6. POLISH, card 4. "cannot be used to influence the election of any candidate" stops before "for federal, state, or local office" with no ellipsis. The meaning is unchanged. Optional fix: add an ellipsis or quote through "office".

## Checked and sound (highlights)
- The employer-listed totals for both companies match the filings exactly: Anthropic $31,750 / 6 people / 7 gifts and $55,800 / 13 / 19; Nvidia $22,760 / 22 / 74 = $18,069 on the committee's reports (9 people, 43 lines) + $1,191 that only ActBlue itemises (30 lines, 12 more people) + $3,500 on the Oct. 19 48-hour notice filed Oct. 21. Ranks #51 and #11 (counted basis). Giver ranks hold. The California counts hold (22 of 22; 12 of 13). The median gifts hold ($25; $3,500).
- Lobbyists: $2,875 in four gifts to Moolenaar from lobbyists at Nvidia's firms (three from Pfrang, named on BGR's Nvidia filings in those quarters; one from Smedile, Tiber Creek, not named). The total is the same from the LD-203s alone and from the committee's reports; nothing is marked in doubt. Anthropic's firms gave nothing that counts to either member, and Khanna got nothing from either side's firms. The 3, 9 and 4 not-counted items and the June 28, 2024 ARI note hold.
- No line naming Anthropic on either committee's reports, JFC, leadership PAC or 48-hour notices is left out. Redesignation memo pairs net to zero. ActBlue and WinRed memo duplicates are not double-counted. There are no refunds. AnthroPAC, NVPAC and the SIA, ITI and TechNet PACs gave nothing to either.
- Bills: Anthropic's report counts (8/5/5/0; GAIN 2; Ratepayer 1; 10 reports in all) and Nvidia's (6/11/0/5; GAIN 1; Ratepayer 0) match the filings, counting each original-plus-amendment pair once. The GAIN AI note on card 6 holds against both companies' filings: Anthropic's 2025 Q3 report names the act alongside S.Amdt. 3505, and Aquia's 2025 Q4 report names it. Nvidia's 2025 Q3 and Q4 in-house reports cite only "S.A. 3505" in the FY2026 NDAA line, with no "GAIN". Sponsor and cosponsor roles and dates match BILLSTATUS.
- The ad note on card 4 matches the saved Google ad page: first shown Aug. 5, last shown Aug. 24, 2026, the on-screen words, and the call-him ask. The $40 million and Anthropic's words match its July 21, 2026 post.
- Every quotation on cards 1, 5, 7, 8 and 9 is word for word. The Dec. 1 event is never called a hearing. No street address appears. Every figure mark sits within 7 days of its date, and the gift dots add up to $31,750 and $55,800.

## Could not check
- Cosponsorships after June 18, 2026 (where the lake ends) for bills Anthropic names that were introduced later (H.R. 9497, H.R. 9925), and the roles on a few of the members' "other bills" that have no saved status file (H.R. 9546, 11048, 9985, H.Res. 1471, H.R. 10044, 10538). I did not check these beyond the set's own table.
- Whether Khanna has any committee other than his campaign. The FEC index names none.
- Info only, not a finding: Thomas Huff (employer "Mellanox", an Nvidia subsidiary) gives Khanna small monthly gifts. The literal rule ("list Nvidia") leaves him out. The FCC file shows the same group also bought TV time on WXMI naming Moolenaar.

ready to post: no (3 blocking)
audit: complete
