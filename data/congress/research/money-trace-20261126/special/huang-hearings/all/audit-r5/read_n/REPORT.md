# Number-and-quotation read, set "all" (17 cards), round audit-r5, reader N

Read: audit-r5/copy_n/all-1..17.html (text, SVG text, data- attributes). Checked against the committees' FEC filings
(money-trace-20261126/filings), ActBlue and WinRed reports (fec-efile-bulk, read in full for the 18 latest-version
2025-26 reports and filtered to the eight leaders' 22 committees), the NRSC's ten 2026 reports, AnthroPAC's seven
reports, the NVPAC F1/F3X, SIA/ITI/TechNet PAC reports, the LDA API saves (LD-2 and LD-203) in
lobbyists-both-20261130/raw, BILLSTATUS XML, the saved pages under all/pages, posts_all.tsv, and the lake's FEC bulk
tables for 2020-2024. Sums, counts, ranks, day shares and mark positions recomputed by script.

## Counts by verdict (findings.tsv, 178 rows)
- confirmed 170
- wrong 2
- not supported 2
- wording 2
- cannot check 2

## Non-confirmed findings, most serious first

1. BLOCKING (card 13 headline, wrong). The card says Anthropic's firms gave "four of them $5,900". The records,
   and the card's own figure and body, give $9,500 (Meeks $1,500, Crawford $6,000, Himes $500, Scott $1,500).
   Fix: "...for Anthropic, four of them $9,500".

2. BLOCKING (card 10 headline, wrong). The card says "$116,800". The NRSC's reports give $118,600: Ziegler $44,300
   (Feb. 5), Lofgren $18,300 (Feb. 17) + $26,000 (Feb. 18), Markov $15,000 (Apr. 28) + $15,000 (Aug. 20, WinRed).
   Sources: C00027466 1955499, 1977833, 2014360. The card's own table also adds to $118,600.
   Fix: "...also gave $118,600 to the Senate Republicans' party committee (NRSC)...".

3. BLOCKING (card 13, not supported under the set's own dating rule). The Keelen $1,000 to Mast is dated Dec. 31, 2025
   from the lobbyist's LD-203. Mast's committee report dates Matthew Keelen's $1,000 Aug. 4, 2025, the day before Vogel
   Group's Nvidia registration took effect (Aug. 5, 2025). The same report shows a $1,000 from Jennifer Keelen on
   Dec. 31, 2025. The set dates an individual's gift by the receiving committee's date, and by that rule the gift is
   not counted. So the headline "$64,123" fails under that reading.
   Fix: drop it (Nvidia's firms $63,123.31; Mast $14,125; other lobbyists $47,525; "six of the eight" still holds),
   or print the headline as "$63,123 to $64,123".

4. BLOCKING (card 13, not supported). $973.31 to Meeks is counted under "the firms' PACs", and the legend says
   "the firm's own PAC". On BGR Government Affairs' 2026 mid-year LD-203 the contributor is "SELF" and no PAC is
   listed, so this is the firm itself, not a PAC.
   Fix: split the line as "$8,000 from the firms' PACs and $973.31 reported by one firm itself", or relabel the class
   "the firm or its PAC" in the body, the legend and the headline wording ("lobbyists, firms and their PACs").

5. POLISH (card 2, wording). The card says "a dot may sit less than a week from its date". Two dots sit just over a
   week from their dates: Himes's July 15, 2026 $3,500 (7.26 days) and Mast's Apr. 29, 2026 $3,500 (7.14 days).
   This was measured against the month gridlines (0.5 px a day). The other 131 marks are within 7 days.
   Fix: cap the spread at about 3.4 px, or say "about a week".

6. POLISH (card 12, wording). "one gift on a 48-hour notice of Oct. 19, 2026" reads as the date of the notice. The
   gift is dated Oct. 19, but the notice (FEC 2034953) is dated and filed Oct. 21, 2026.
   Fix: "one gift of Oct. 19, 2026, on a 48-hour notice (filed Oct. 21) that no report covers yet".

## What I could not check
- Card 12: Scott's $50 from people listing Nvidia in 2020-2024. Khanna's $8,250 and Warren's $6,560 were confirmed
  in the lake's FEC bulk tables, including ActBlue earmarks. No Scott line was found under his committee IDs or in
  WinRed earmark memos naming him.
- Card 17: "a separate study of the three chairs gives the same totals". I did not read that study.
- Not re-derived: the NRCC $3,000 share (card 9). It is arithmetic from the shares, and the card says so.

## Checked and sound (summary)
- Every Anthropic gift line was read on its filing: 65 by transaction ID, plus Edwards-Appell on C00776526/2026545
  and Gardner-Price on ActBlue 1909062.
- Totals, people counts, ranks (433 House / 100 Senate; 38 senators at $0), and the eight-day and one-day shares
  all hold.
- Every Anthropic line on the 22 receiving committees' reports is counted or disclosed. The uncounted ones are
  redesignation pairs (net zero), JFC transfer memos, AnthroPAC gifts (card 11), Tao Lin's METR lines, and Thomas
  Brown's not-employed lines to Warren.
- Nvidia figures were rebuilt from the committees' reports, ActBlue and WinRed earmarks and the F6 notice:
  - Khanna $18,069 + $1,191 + $3,500 = $22,760, from 22 people in 74 gifts, all in California.
  - Scott $82.95 from 2 people in 3 gifts.
  - Warren $709.50 from 5 people in 57 gifts.
- The NRSC's $292,486.63 through nine JFCs, and Nvidia's $226.82 there, hold.
- AnthroPAC's four gifts, same-day campaign counts (6/7/7/41), receipt dates, and party gifts hold.
- NVPAC: no candidate gifts, and no later report on file.
- SIA/ITI/TechNet: only the four printed gifts.
- Every bill role is confirmed in BILLSTATUS, with no withdrawals. Every report count for both companies matches
  the LDA filings (latest version per registrant and quarter).
- All 33 quotations are word for word, with cuts marked. The one difference: the Banking transcript quote spans an
  inline "[1:01:42]" time stamp, which is not speech.
- No Dec. 1 "hearing" wording and no street addresses.

ready to post: no (4 blocking)
audit: complete
