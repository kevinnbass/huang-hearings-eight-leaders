# hpsci, round audit-r7, number reader (read_n)

Read: the 7 pages in audit-r7/copy_n (text, SVG text and coordinates, data- attributes), against the committees' FEC filings
(all 113 e-filings of the five committees, read from fec-efile-bulk), ActBlue/WinRed earmark lines, AnthroPAC's and NVPAC's
reports, LD-203 items, LDA API filings and the 80 saved Anthropic LD-1/LD-2 pages, bill status files (including the
BILLSTATUS-119 bulk zips for Himes's bills), letters, releases, transcripts and the posts collection.

## Counts by verdict (findings.tsv, 112 rows)
- confirmed: 109
- wrong: 2 (both BLOCKING)
- cannot check: 1
- not supported: 0; wording: 0

## Non-confirmed findings, most serious first
1. BLOCKING, card 2 headline: "$35,000 of the $74,500 (74%)". 35,000 / 74,500 = 46.98%. Fix: "(47%)".
2. BLOCKING, card 4 headline: "Anthropic's lobbying reports name four of the six chip-export bills Crawford cosponsors". The bill status
   files of all 13 House measures among the 22 chip-export measures show Crawford on five (H.R. 3447, 5885, 6322, 6875, 8170), with no
   borderline bill either, and the card's own table lists five. Fix: "four of the five chip-export bills Crawford cosponsors".
3. cannot check, card 4 table: short descriptions of H.R. 6875 ("a license to export certain advanced chips"), H.R. 8170 and H.R. 5885.
   The saved status files carry no CRS summary for them. The Chip Security Act and Stop Stealing our Chips Act descriptions match their summaries.

## Checked specifically as asked
- Card 4: there is no sixth Crawford chip-export bill and Himes has none (BILLSTATUS, fetched Nov. 27-30). The 10 reports are 4 in-house
  (f1f12efe, 90cc74f3, 812e5787, d0b9f104) and 6 from firms (b0e6f976, 342832c2, eae91755, 9389667a, 7c921e66, 2cc797fa). None names
  all five. The fifth row (H.R. 6322, cosponsor Apr. 21, 2026, in no report of either company) is right.
- Card 5, April 21: two triangles at x = 276.8 (= Apr. 21, 2026), for MATCH and Stop Stealing our Chips. H.R. 8283, cosponsored the same day, is
  an AI bill, not a chip-export bill, and is rightly not drawn.
- Card 3 "by" and "since" dates are the posting dates of the first report naming each bill: Anthropic Apr. 19 and July 20, 2026;
  Nvidia July 18, 2025 and Apr. 20, 2026. All right.

## Could not check, or checked only in part
- The other committee members' totals (card 1 list) and the rank positions (#23, #63 tied) come from rankings.tsv. I re-derived Crawford's,
  Himes's and Cline's totals from line records, not every member's from filings.
- The Himes-bill search by title (Anthropic) was not repeated. My check covered number and related bill only.
- The one LD-2 amendment among the 69: from the census flag and the API's 2A record, not re-read.

ready to post: no (2 blocking)
audit: complete
