# Number-and-quotation read, set `all` (17 cards), round audit-r6 (reader n)

Read from audit-r6/copy_n/all-1..17.html only, against primary records: the 22 committees' FEC e-files (latest version of each report, scanned by script), the 48-hour notices, ActBlue and WinRed reports (17 versions in force Jan 2025 to Oct 14, 2026, scanned for the 22 committee IDs), AnthroPAC, NVPAC, SIA, ITI and TechNet PAC reports, the NRSC's ten 2026 reports, LD-2 and LD-203 filings (lobbyists-both raw/), BILLSTATUS XML, saved pages, the members' posts file, and the lake (FEC individual files 2020-2024).

## Counts by verdict (199 rows)
- confirmed: 190
- wrong: 4
- not supported: 1
- wording: 2
- cannot check: 2

## Non-confirmed findings, most serious first

1. **Card 1, headline: "$374,050"** — wrong. BLOCKING. The 67 lines sum to $347,050. That is also the sum of the card's own eight figures, and cards 2, 6, 9 and 12 print it. Fix: "$347,050".
2. **Card 13, headline: "by the lobbyists' own reports alone, $31,750 to six"** — wrong. BLOCKING. On the LD-203 basis the six get Mast $12,625 + Meeks $13,150 + Crawford $1,500 + Himes $2,000 + Moolenaar $2,875 + Scott $5,000 = $37,150. Card 1 prints $37,150, so the two cards contradict each other. Fix: "$37,150 to six".
3. **Card 8, headline: "Thirteen more people … $92,050 in all"** — wrong. BLOCKING. The 13 rows on the card sum to $90,250. Cross-check: card 6's $124,550 minus the $34,300 from the nine who gave only to Khanna = $90,250. Fix: "$90,250".
4. **Card 12, earlier years: "Warren $6,560"** — wrong under the card's own "net of refunds" rule. BLOCKING. The figure includes Bruce McIntyre's $675 of May 8, 2024 (memo "REFUND ISSUED SUBSEQUENT PERIOD"), and Warren's committee refunded it on July 2, 2024 (22Y line, file 1812571). Net: $5,885. Fix: "$5,885", or "$6,560, of which $675 was refunded". Khanna's $8,250 and Scott's $50 are confirmed, and no other refunds to these givers were found.
5. **Card 15: "Khanna shared a Stanford stage with Huang in April 2026"** — not supported. BLOCKING (minor). The saved page only lists the event (Thu Apr 9, 2026; "will not be livestreamed"). No saved record shows that it took place. Fix: "was billed to share a Stanford stage with Huang on April 9, 2026 (… the event page)", or cite a record that it happened.
6. **Card 13: "One $1,000 gift dated before the firm's registration took effect is not counted"** — wording. POLISH. "One" reads as if it were the only gift left out for its date. In fact many gifts by these firms' lobbyists from before the registrations are out under the same rule (by_member before_registration_by_rule_usd). The sentence means the Keelen gift, whose two filings put it on either side of Vogel's Aug. 5, 2025 registration. Fix: "One $1,000 gift whose two filings date it on either side of the firm's registration is not counted."
7. **Card 17: "Memo entries (notes to other lines) are not counted"** — wording. POLISH. The counted Kate Jensen reattribution lines are themselves memo-coded (X) on file 1901934, lines 586-587. Fix: add "other than the reattribution above".
8. **Card 3: "Sarah Heck of Anthropic"** — cannot check. POLISH. The saved post does not state her employer. "Our own defenses" and the anthropic.com/news link imply it. No change is needed unless a source for her title is wanted.
9. **Card 17: "A separate study of the three chairs gives the same totals"** — cannot check. The repository study was not re-run.

## Items checked in particular (as asked)
- **Card 13.** All 59 counted lobbyist and firm-PAC rows were checked against their FEC lines (name, date, amount) and their LD-203 items. Each firm's registration was in force on the gift date (raw LD-1/LD-2). The named/other split matches the LD-2 lobbyist lists for the quarter. The bar segments equal the sums. The headline holds on every basis: from 2023, Nvidia $63,150 to six and Anthropic $9,500 to four; from 2024, Nvidia $61,650 to six and Anthropic $9,500 to four. On the LD-203 basis it is Nvidia $37,150 to six and Anthropic $7,000 to three. No gift is marked in doubt. "Six of the eight", "four" and "three" all hold. The only error is the $31,750 (finding 2). Scott's $23,000 is $5,000 + $12,000 + $3,500 (Tim Scott Victory Fund, WinRed, Aug. 12-17) plus the BHFS PAC's $2,500, which is dated Aug. 31 by the PAC's own report and was received Sept. 16. Meeks's Thorn Run gifts (Edwards and Rosenstock, Sept. 2026) are confirmed.
- **Cards 6 and 12, gifts whose two filings name different employers.** Re-derived from both filings:
  - Markov's $7,000 of Oct. 25, 2025: Meeks's campaign files Anthropic PBC on two lines of $3,500; ActBlue (1953256) files OPENAI on one line of $7,000.
  - Countouris's $20 of Apr. 22, 2025: committee Nvidia, ActBlue NOT EMPLOYED.
  - Qadri's $250 of July 16, 2026: committee Nvidia, ActBlue SEELOZ.
  - Pritchard's $500 of Sept. 11, 2024: ActBlue "UCI & NVIDIA", committee UC IRVINE.

  The either-filing rule is applied the same way to both companies. Among 46 matched conduit/committee pairs, no other pair differs.
- **Card 1's new sentence pointing to card 13.** Confirmed ($63,150 to six, $9,500 to four; own reports $37,150 and $7,000). Card 13 is the card that is wrong.
- **Card 2's figure.** The 67 dots equal the filing lines exactly. Every mark sits within 0.1 px of its date's axis position. Per-member sums equal the totals. The 10 report marks, the PAC squares at the PAC's dates, and the bill and post marks all match their sources.

## Not checked / limits
- The three chairs' repository study (card 17).
- Heck's employer (finding 8).
- The ActBlue and WinRed reports for Oct. 15 onward, which are not yet filed.

Side note, not on any card: rankings.tsv column `printed_rank` is stale for Khanna (17) and Meeks (12). The cards correctly print the `rank_counted` values (11 and 13), which match my recomputation.

ready to post: no (5 blocking)
audit: complete
