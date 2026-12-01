# China set (Moolenaar, Khanna): number-and-quotation read, round 7 (read_n)

Pages read: audit-r7/copy_n/china-1.html … china-10.html (text, svg text and data- attributes).
Rows: findings.tsv (112 elements).

## Counts by verdict
- confirmed: 110
- wrong: 2 (both BLOCKING)
- not supported: 0
- cannot check: 0
- wording: 0

## Non-confirmed findings, most serious first

1. Card 1, headline: Nvidia total wrong (BLOCKING).
   The card prints "people who list Nvidia gave them $27,260, all to Khanna". The record gives $22,760: 43 lines on Khanna's reports ($18,069), 30 gifts that only ActBlue itemises ($1,191) and the Oct. 19, 2026 48-hour notice ($3,500). Cards 1 (body), 2 and 3 also print $22,760, so the digits look transposed.
   Fix: "... people who list Nvidia gave them $22,760, all to Khanna".

2. Card 3, the paragraph splitting the $22,760 (the $1,191 split): people count wrong (BLOCKING).
   The card prints "$1,191 in 30 gifts that only ActBlue, which passed them on, itemises (19 of them from 21 people not on his reports)".
   On ActBlue's reports, 19 of the 30 gifts ($886) come from 12 people who are on none of Khanna's reports: Anand, Azzam, Barclay, Chapman, Kalaveshi, Li, Mohaddess, Oberheu, Raja, Robinson, Romero and te Nijenhuis. The other 11 gifts ($305) come from 3 people who are on his reports: McCaffrey 8, Alvarez 2, Hagog 1. The card's 21 cannot be right, because 19 gifts cannot come from 21 people. The people total only reaches 22 with 12: 9 on his reports, 12 more from ActBlue, and Albanese from the notice.
   Fix: "(19 of them from 12 people not on his reports)".

## Checked in particular (from the launch message)
- **Card 3, the three gifts whose two filings differ:** confirmed on both filings in each case.
  - Pritchard, $500, Sept. 11, 2024: ActBlue lists "UCI & NVIDIA"; Khanna's report lists "UC IRVINE" (FEC bulk rows).
  - Countouris, $20, April 22, 2025: Khanna's report (1901934, line 347) lists Nvidia; ActBlue (1909062) lists NOT EMPLOYED.
  - Qadri, $250, July 16, 2026: Khanna's report (2025567, line 6712) lists Nvidia; ActBlue (2034267) lists SEELOZ.
  - No other gift's filings differ, in either direction, for either company. Every Anthropic line on ActBlue and WinRed matches the receiving committee's employer, so "three here, all Nvidia's" holds.
- **Card 3, the $1,191 split:** the dollars and the gift count are right ($1,191, 30 gifts). Only the people count is wrong (finding 2). 18,069 + 1,191 + 3,500 = 22,760.
- **Card 3, the district sentence:** every fact is on the saved page pages/xc8-khanna-our-district.html (sha256 matches SOURCES.tsv). The page says "17 th Congressional District of California, which encompasses cities in Santa Clara and Alameda counties", and "NVIDIA Headquarters" is in its list of the district's sites.
- **Card 6, the list of 12 more bills for each member:** both lists hold.
  - Moolenaar's 4 sponsored and 8 cosponsored bills, and Khanna's 3 sponsored and 9 cosponsored, are all correct on the status files and lake records.
  - No Anthropic lobbying report names any of them, by number or by short title.
  - Every chip-export measure Moolenaar backs (chip-bills-gap leaders.tsv: 8) appears on card 5 or card 6. Khanna backs one, the MATCH Act.
  - H.R. 6207 (Chip EQUIP Act, Moolenaar cosponsor) is left out, as the measurement records: it is an import procurement rule, and its title does not mention AI.

## Other observations (no change needed)
- rankings.tsv gives Khanna printed_rank 17 but rank_counted 11. The card's #11 follows the stated basis (counted, 433 serving members). The other column may confuse later builders.
- Moolenaar's campaign also lists a second joint fundraising committee, Western Michigan Victory Fund (C00782631). Its 11 filings for 2025–26 itemise no receipts, so "none" on card 3 and card 10 still holds.
- The Nov. 12 release calls Huang "former NVIDIA CEO", and Moolenaar's Nov. 12 statement speaks of his firing. The cards' "Nvidia's Jensen Huang" (the founder) is not false. The cards do not mention the firing or the later reinstatement that Khanna's Nov. 23 post refers to.

## What I could not check fully
- The 2019–24 Nvidia gifts ($8,250) were checked on FEC bulk rows in the lake, not on the original e-filings.
- The giver ranks on card 2 and the member ranks rest on M/donor_gifts.tsv and rankings.tsv (all 535 sets). I recomputed them from those rows, but did not re-derive every other member's filings.
- The series-wide lobbyist totals on card 10 ($63,150 / $37,150 / $6,625; $9,500 / $7,000 / $3,500) were re-summed from the v2 gifts.tsv rows. I verified the four Moolenaar items on the LD-203 and FEC reports. The rows for the other six leaders, and the 2023–24 items not counted before registration, were not re-derived here.
- For Khanna's bills, I checked Senate twins of Senate-only bills in Anthropic's reports by exact title match on lake data through June 18, 2026.
- There is no LD-203 honoree file for Khanna for 2025 in the raw folder. For 2025, Khanna's $0 from lobbyists rests on a name match of both companies' LD-2 lobbyist rosters against his FEC reports.
- The small-gift sentence is checked against the FEC rule. Whether the same sentence appears in the other four sets is outside this set.

## Rules the set claims to follow
- Dec. 1 is never called a hearing.
- No street address is printed.
- The reattributed Jensen gift counts for the person named.
- Individuals' gifts are dated by the receiving committee, except the one ActBlue-only gift, which the card says is dated from ActBlue.
- No PAC gift is counted.
- The companion rule is applied to lobbying reports.
- The either-filing employer rule is applied the same way to both companies.

ready to post: no (2 blocking)
audit: complete
