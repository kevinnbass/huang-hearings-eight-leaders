# Number and quotation read: banking set (Scott and Warren, Senate Banking), round audit-r5

Reader: independent number reader (read_n). Pages read: audit-r5/copy_n/banking-1..10.html (text, svg text and figure marks).
Rows: findings.tsv (131 elements; every card covered).

## Counts by verdict
- confirmed: 128
- wrong: 3 (all BLOCKING)
- not supported: 0
- cannot check: 0
- wording: 0

## Non-confirmed findings, most serious first

1. **Card 9 headline: "$82,000" is wrong (BLOCKING).** The ten gifts the card lists come to $28,000 on Nvidia's side (8 gifts), and the card's own body says "$28,000 in 8 gifts". I checked each gift on the committee's own FEC report (FEC 1731513 via the bulk copy, 1943128, 2026545, 2026478) and on the LD-203s. Under every reading, Nvidia's side is larger than Anthropic's: $28,000 vs $1,500 with the committees' reports, and $5,000 vs $500 on the lobbyists' own reports alone.
   Fix: "Lobbyists at firms registered for Nvidia gave Scott’s committees $28,000; at Anthropic’s firms, $1,500. Warren: nothing from either".

2. **Card 8 headline: "$3,500 to $21,000 each" is wrong (BLOCKING).** The nine gifts are $3,500 (Kingsland) to $12,000 (Lofgren). Nobody gave $21,000 (FEC 2026545).
   Fix: "Nine people who list Anthropic as their employer gave $3,500 to $12,000 each, five of them on July 13".

3. **Card 9, BHFS-E, PC PAC row: the date "Sept. 16, 2026" breaks the set's own dating rule (BLOCKING).** The set says a PAC's gift is dated the day the PAC reported sending it. The Brownstein firm PAC's own August 2026 report (FEC 2012734, SB23) dates its $2,500 to Tomorrow Is Meaningful PAC **Aug. 31, 2026**. Sept. 16 is the date the receiving PAC booked it (FEC 2026478 line 36).
   Fix: change the row date to "Aug. 31, 2026". The row's place in the date order does not move, and the body's "Aug.–Sept. 2026" still holds.

## Specific checks asked for
- Card 9: I checked all ten gifts on the receiving committees' reports, including the 2023 line the builder did not re-read: Mary Savary Taylor, $1,000, June 28, 2023, to Tim Scott for America. It is in the amended Q2 2023 report, file 1731513, image 202310159598374420 (15E). That report is read from the lake's bulk copy because its .fec is not on disk, and 1731513 is the only Q2 2023 version. The same gift is on LD-203 983ebefd. Nickles was registered for Nvidia from June 1, 2023, and Taylor is not on its Q2 2023 LD-2.
  - The split by giver is confirmed: $2,500 from a lobbyist named for Nvidia (Rzepka), $23,000 from other lobbyists, and $2,500 from the firm's PAC.
  - The split by where the gift is recorded is confirmed: $5,000 on the LD-203s and $23,000 only on the committees' reports.
  - "$20,500 on the same Victory Fund report as the nine's $75,000" is confirmed: Brownstein $5,000, Kuipers Blake $12,000 and Hoffmann $3,500 are all on FEC 2026545, which also holds the nine's lines.
  - Completeness: every LD-203 item that honors Scott's or Warren's committees and is dated on or after the firm's registration is one of the card's five LD-203 rows. A scan of all 44 member reports for roster-firm employers found only the card's rows, plus one gift outside the rule: Hoffmann's $3,500 of Aug. 11, 2025, made three days before BGR registered for Nvidia and correctly not counted.
- Card 5, Nvidia report counts (all 36 reports on file): confirmed.
  - The 38 quarterly filings, including the 1A, 3A and 4A amendments, make 36 registrant-periods.
  - Each bill's count, taking each report in its latest version and matching the Senate or House number, is confirmed: S. 4456 6, S. 1705 11, S. 4281 0, S. 3150 1, S. 5252 0 (no match by name or "distillation" either), and S. 3519 or H.R. 2683 5.
  - The Anthropic counts 8/5/5/2/1 and the own/firm splits are confirmed.
- Card 4, "16 other gifts": confirmed. AnthroPAC's FEC 2013792 has 17 SB23 lines dated Aug. 6, 2026: the NRSC plus 16 others, including the DSCC's $15,000.

## Notes (confirmed; no change needed)
- Card 3: the NRSC's 13 memo lines for the Aug. 28 transfer total $166,400. That includes a −$38,000/+$38,000 Samani reallocation and is more than the $141,440 transfer, so "account for all of it" holds.
- Card 1: from April 2026, Fight PAC is also a participant in a second joint fundraising committee, the State Party Majority Fund (C00944520). Its reports have no Anthropic or Nvidia line.
- Card 9: the caveat "Warren's joint fundraising committee, only through Dec. 31, 2025" is narrower than it needs to be. The fund's three 2026 reports have no itemized receipts, so nothing is missed.
- Nvidia trade-group PACs (SIA, ITI, TechNet) and NVPAC: none gave to any Scott or Warren committee. The cards do not need a line for it.
- No line naming Anthropic goes uncounted in any of Scott's 22 reports, Warren's 22, the 10 NRSC reports or the conduit files. Every "anthrop" substring hit was philanthropy or anthropology. The NRSC's three subscription payments to Anthropic are disclosed on card 10.
- Card 2 figure: every mark sits within 1–2 days of its date, checked against the axis ticks. There are 9 gift dots.
- Rules the set claims: Dec. 3 is described as an open hearing. The Dec. 1 event is not mentioned. No street address is printed. AnthroPAC is dated by its own report. Individuals are dated by the receiving committee's date. Exception: the BHFS-E PAC row (finding 3).

## What I could not check from a primary .fec file
- Taylor's 2023 line is read from the FEC bulk copy in the lake, not from the .fec of filing 1731513, which is not on disk. The bulk copy carries the filing number and image number.

ready to post: no (3 blocking)
audit: complete
