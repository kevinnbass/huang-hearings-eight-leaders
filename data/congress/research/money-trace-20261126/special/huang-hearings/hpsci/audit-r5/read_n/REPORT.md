# hpsci, audit-r5, number reader (read_n)

Pages read: audit-r5/copy_n/hpsci-1..7.html (text, SVG text, SVG coordinates mapped to the axes).
Rows in findings.tsv: 97. confirmed 94 · wrong 2 · not supported 0 · cannot check 1 · wording 0.

## Non-confirmed findings, most serious first

1. Card 5, headline. BLOCKING. Prints "18% of the $74,500 came July 14–Oct. 5, 2026". The card's own shaded label says $60,500, and the gift lines give $60,500 / $74,500 = 81.2%. The digits are transposed.
   Fix: "81% of the $74,500 came July 14–Oct. 5, 2026; $14,000 in Aug.–Sept. 2025".
2. Card 2, the "Not counted" row. BLOCKING. Prints $9,000 for the giver whose employer is filed as "METR". Crawford for Congress's July–Sept. 2025 report (FEC 1919777, lines SA11A.15872 and SA11A.15873, dated Sept. 8, 2025) shows $3,500 (primary) + $2,500 (general), aggregate $6,000. tables/not_counted.tsv agrees.
   Fix: print "$6,000".
3. Card 4, "Himes's 196 bills (through Oct. 26, 2026)". Cannot check. The count comes from the set's own table (196 rows, latest role date Oct. 26, 2026). I did not rebuild his full list of bills from govinfo. My scan of every Anthropic and Nvidia filing for those 196 bills (and 177 related bill numbers) found none named, so the claim "neither names any" holds for the bills in that list.

## Checked and sound (highlights)
- All 11 counted gift lines, 6 givers, the totals, where the money went and the JFC (no transfers through Oct. 14), against the committees' own .fec files. I scanned all 113 filings of the five committees (Crawford campaign, Crawford Victory Committee, RAC PAC, Himes for Congress, BEEPAC; 48-hour notices included). Found: no other line naming Anthropic, no Nvidia-employer line, and no refunds. The FEC bulk individual file (Nov. 22), conduit memo lines included, agrees.
- Card 2 lobbyist table, every cell, against the saved LD-203s, the committees' FEC lines and the firms' LDA registrations and reports. Ballard was registered for Anthropic on Apr. 10, 2026, Navigators by Mar. 27, 2026, Thorn Run in Dec. 2025, Brownstein for Nvidia in Aug. 2025, Tiber Creek since before 2023. Keiser is the only lobbyist named for the client (5 of 6 not named). The headline holds by the lobbyists' own reports alone and with the committees' reports.
- Card 5 lobbyist markers, each at its committee date (within 1 day). Ledwin's June 2023 gift is before the axis, and card 2 carries it. Every other mark (gifts, PAC squares, bills, statements, report markers, the November strip) sits within 1 day of its record, and the running totals step to $45,500 and $29,000.
- Card 5's November row: each date is backed by a saved letter, release, post or transcript.
- Card 6 headline: the Himes quotation is word for word against the NPR/KUNC transcript (Nov. 10, 2026), said of Jensen Huang. The Crawford fragments are exact against his Nov. 16 post. The other three quotations are exact, with each cut marked.
- Cards 3–4 lobbying counts, rebuilt by my own scan of the 80 Anthropic and 58 Nvidia LDA filings: 10 Anthropic reports in all (4 in-house, 6 outside), and per bill 5/2/8/5. Nvidia's latest versions give 11/1/6/0, with 13 H.R. 3447 filings counting amendments. The "since" dates and the uncounted no-number and S.Amdt. 3505 reports also match.
- "Nvidia, whose chief executive": I checked this because the Nov. 12 release calls Huang "former NVIDIA CEO". He was reinstated as CEO on Nov. 23 (Himes release), so it is true as of Dec. 1.
- AnthroPAC: 8 gifts on July 7 (Rogers twice, through American Security PAC) and 46 on Sept. 25 (3 to non-member committees). NVPAC registered Aug. 27, 2026, and its one report shows no gifts.
- Rules: Dec. 1 is never called a hearing, no street address is printed, PAC gifts are dated by the day sent and individual gifts by the day received.

## What I could not check
- The raw ActBlue and WinRed reports (74 GB). I checked earmarks only through the FEC bulk individual file, which lists itemised conduit memo lines; earmarks under $200 that no one itemised cannot be seen in it.
- The other committee members' totals on card 1 (Cline, Krishnamoorthi, etc.) were checked against rankings.tsv, not rebuilt from each member's filings. Crawford's and Himes's ranks were recounted from that table.
- Himes's full list of 196 bills (see item 3).

ready to post: no (2 blocking)
audit: complete
