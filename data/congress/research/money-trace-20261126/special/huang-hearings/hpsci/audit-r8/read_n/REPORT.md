# hpsci, round audit-r8: independent number and quotation read (read_n)

Read: the 7 pages in audit-r8/copy_n (text, SVG text, data- attributes) against the FEC filings (report versions in force and 48-hour notices of the five committees, AnthroPAC and NVPAC reports, FEC bulk indiv26 and cm26), LD-2 and LD-203 filings, bill status files (single and bulk), saved pages and the posts collection. Every sum, count and day count was recomputed by script.

Counts by verdict (120 rows): confirmed 115, wrong 4, wording 1, not supported 0, cannot check 0.

## Non-confirmed findings, most serious first

1. Card 1, headline total. BLOCKING. Prints "$75,400". The record gives $74,500 (Crawford $45,500 + Himes $29,000, 11 lines). Cards 2 and 5 print $74,500. Fix: "$74,500".
2. Card 5, headline. BLOCKING. Prints "18% of the $74,500 came July 14–Oct. 5, 2026". The record gives $60,500 / $74,500 = 81.2%. The same card shades $60,500. Fix: "81% of the $74,500 came July 14–Oct. 5, 2026".
3. Card 5, figure: the two rings for Lofgren's Oct. 5 gifts. BLOCKING. The axis scale is 0.594 px a day, fitted to the six month ticks. Oct. 5 falls at x 376.0, where the running-total step is drawn.
   - The $20,000 ring (r 8.3) sits at x 367.5, which is Sept. 21: 14.3 days before Oct. 5.
   - The $15,000 ring (r 7.2) sits at x 384.5, which is Oct. 19: 14.3 days after Oct. 5 and after the Oct. 14 end of the reports on file.
   - Both are twice the 7-day tolerance.
   - Fix: draw both at x 376.0, stacked vertically as the two Sept. 11, 2025 dots are.
4. Card 5, figure: the shaded band. POLISH. data-band says 2026-07-14..2026-10-05, but the rectangle runs from x 321.6 to 393.2, which is July 5 to Nov. 3.
   - The 9-day lead at the start is dot padding, and it half-covers the July 7 PAC square.
   - The end follows the misplaced Oct. 19 ring.
   - After the ring fix, end the band at about x 385. If possible, keep the band off the Sept. 25 PAC square, whose $2,000 is not in the $60,500. The $60,500 and its split ($38,500 / $22,000) are right.
5. Card 1, "none passed on through Oct. 14, 2026" (Crawford Victory Committee). POLISH. This is true of the $35,000. The committee did pass $26,600 to the NRCC on Mar. 12, 2026, from a Feb. 19 receipt, so read as about the committee the sentence is false. Fix: "none of it passed on through Oct. 14, 2026".

## Points the launch message asked for

- **Card 4 total row.** Recounted from the report rows by the card's own rule: the bill or its Senate companion by number, and Nvidia in latest versions.
  - Anthropic: 10. In-house 4: f1f12efe, 90cc74f3, 812e5787, d0b9f104. Firms 6: b0e6f976, 342832c2, eae91755, 9389667a, 7c921e66, 2cc797fa.
  - Nvidia: 12. That is the 11 latest versions naming H.R. 3447/S. 1705, plus Tiber Creek's 4da03236 for H.R. 5885.
  - No report names H.R. 6322, so none names all five. Every per-bill cell and the "13 with amendments" are confirmed.
- **Card 5 figure.** Band and rings as above. Every other mark (gift dots, PAC squares, lobbyist marks, the 10 report icons, acts, the November panel) sits within 1 day of its date. The running totals reach $45,500 and $29,000, within rounding.
- **Card 5 PAC line.** AnthroPAC's M10 report has 46 SB23 lines dated Sept. 25, 2026:
  - 1 is to Himes;
  - 40 are to candidate committees of 40 other serving members;
  - 2 are to leadership PACs of members not otherwise given (Winning For America PAC, Schmitt; Alabama First PAC, Britt), which makes 42 members;
  - 3 are to other committees (DCCC, New Democrat Coalition Action Fund, House Conservatives Fund; cm26 lists no sponsor for the last).

  The July 7 line is confirmed: 8 lines, the "one twice" being Mike Rogers (campaign plus American Security PAC).
- **Card 2 METR wording.** "A separate AI-evaluation nonprofit" holds against pages/metr-about.html, which says METR "is a nonprofit", runs evaluations, and "has not accepted funding from AI companies".
- **Item 11 scan, both members.**
  - **What was scanned:** 92 report versions in force and 48-hour notices of Crawford for Congress, Crawford Victory Committee, Rural America Counts PAC, Himes for Congress and BEEPAC (7,026 Schedule A lines and 75 F65 lines), plus the ActBlue/WinRed earmark lines in FEC bulk indiv26.
  - **(a) Lines naming either company:** none that the cards do not count or disclose. The only other line is METR, which is disclosed. There are 0 Nvidia lines. Control: the scan finds all 11 counted lines and the AnthroPAC lines.
  - **(b) Lobbyist-roster names:** 513 names, matched loosely, gave 31 hits. 7 are the counted lobbyist gifts (control). The other 24 are different people, or gave before the firm registered for the company (for example K. Bradley, last on a BHFS LD-203 in 2023, and Charles Harris of Washington, CT, who is not Vogel's Cory Harris). None is uncounted or in doubt.
  - **Scope:** the committees counted match committees.tsv. Shared joint committees carry no transfers to Crawford's committees in 2025–26.

## What I could not check

- The ranks (#23, #63 tied) and the other 24 members' totals on card 1 were checked against rankings.tsv only (recomputed rank order), not re-derived from all 433 members' filings.
- The conduit scan used the FEC bulk individual file (indiv26 as of Nov. 22). I did not re-read the 74 GB of ActBlue/WinRed efiles.
- I did not judge the wording or the story (that is the story reader's job).

ready to post: no (3 blocking)
audit: complete
