# hfac, round audit-r4: number and quotation read (read_n)

Cards read: audit-r4/copy_n/hfac-1.html to hfac-8.html (text, svg text, data attributes). Every element was checked against the primary
records: FEC filings (committee reports, 48-hour notices, AnthroPAC's reports, trade-group and Nvidia PAC reports, ActBlue and WinRed
reports from the daily archives), LD-2 JSON, bill status XML, saved pages and the posts collection. Rows: findings.tsv (168).

## Counts by verdict
- confirmed: 165
- wrong: 3 (all BLOCKING)
- not supported: 0; cannot check: 0; wording: 0

## Non-confirmed findings, most serious first

1. Card 2, headline. BLOCKING. Prints "in those days no other House member's committees got over $26,000 from people who list Anthropic
   as their employer". Recomputed over all House members from donor_gifts.tsv for April 29 to May 11, 2026, dated by the receiving committee:
   Adam Smith's committees got $29,000 (11 lines; his campaign's Q2 amendment, FEC file 2001287, adds up to $29,000). Next were Guthrie and
   Obernolte at $21,000 each. The headline is false as printed, and it contradicts the card's own footnote ("Adam Smith's $29,000").
   Fix: "... no other House member's committees got over $29,000 ...".
2. Card 4, body. BLOCKING. Prints "Its own report lists 11 gifts that day". AnthroPAC's June 2026 report (FEC file 1999114, sha256 matches
   SOURCES.tsv) has 13 SB23 lines dated June 29, 2026: 7 to members' committees and 6 to other committees, $62,500 in all. The card's own
   lists name 7 + 6 = 13. Fix: "Its own report lists 13 gifts that day".
3. Card 2, footnote. BLOCKING (a small number, but wrong). Prints "Compared over all 433 House members ... 21 had such gifts in those days".
   Among the 433 serving members it is 20. The 21st is Scott Wiener ($16,500), a candidate (is_candidate=yes in rankings.tsv), not one of
   the 433. Fix: "20 had such gifts" (or "21, counting one candidate").

## Notes (confirmed, no change needed)
- Card 5, Nvidia's H.R. 3447 count of 11: there are 13 filings, but the two NVIDIA originals for Q3 2025 and Q4 2025 are replaced by their
  amendments (3A adf866b5 and 4A e76ce48d). 11 is the count of reports in force.
- Card 1: the Nov. 12 letter quotation ends with a comma inside the quotation marks where the source has a period. That is the standard US
  convention.
- Card 6, ads: Public First Action also ran Florida-wide Google videos (one Aug. 19 to Sept. 2, $60,000 to $70,000) that reached his area.
  The card counts only the ad aimed at his zip codes, which is the defensible reading.
- Reed Hastings (Anthropic board member; filed as Self-Employed, Investor) gave Meeks $3,500 on a 48-hour notice of Oct. 29, 2026 (FEC file
  2044622). It falls outside the employer rule and is rightly not counted.
- Card 6 numbers, all re-read from the primary files: $40 million (Anthropic's July 21 page); 38 zip codes, $20,000 to $25,000,
  Aug. 19 to Sept. 2 (Google CSV); 38 of 38 in FL-21, 27 wholly (Census table); 5 spots for $5,725 from 4 station invoices (WPBF $1,575,
  WTVX 2 x $1,500, WPEC $900, WFLX $250), Aug. 23 to 30; 6 ordered for $7,325 (card 8). Every card 6 quotation is word for word, and the cuts
  carry ellipses.
- Independent Nvidia checks: (a) 108 filings of the six committees, including every F6 48-hour notice, have no line naming Nvidia under any
  spelling. The control: the same scan finds all 21 counted Anthropic lines. (b) In the 18 ActBlue and WinRed report versions in force
  (Jan. 2025 to Oct. 14, 2026), 21,622 lines name one of the six committees and none names Nvidia. The control: the 6 Anthropic earmarks to
  Meeks's committees are found. (c) Every SIA, ITI, TechNet and NVPAC report on file was scanned for gifts to the six committees. Only the
  four printed gifts turned up (SIA to Mast $1,000 on Oct. 28, 2025 and $2,500 on Apr. 28, 2026; SIA to Meeks $2,500 on May 7, 2026; ITI to
  Mast $1,000 on Dec. 30, 2025).
- Figure, card 2: every gift dot, PAC square, landmark and lobbying mark sits on its date (scale taken from the month gridlines). The dots
  add up to $57,000 and $53,000.
- Fairness rules: Dec. 1 is never called a hearing, no street address is printed, and Nvidia's side sits beside Anthropic's in the body and
  in like-for-like table columns.

## What I could not check
- Nothing material. The lake (fec_itcont_2026) was used only as an extra cross-check. It was loaded on April 8, 2026, so it covers only
  part of the period; the primary scans above do not depend on it.

ready to post: no (3 blocking)
audit: complete
