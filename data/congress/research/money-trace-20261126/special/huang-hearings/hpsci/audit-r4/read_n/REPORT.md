# Number-and-quotation read, hpsci set (House Intelligence: Crawford and Himes), round audit-r4

Pages read: audit-r4/copy_n/hpsci-1.html to hpsci-7.html (text, figure SVG coordinates, data attributes).
Checked against the primary records: the five committees' FEC filings (fec-efile-bulk index and daily zips, 113 filings),
ActBlue and WinRed reports (18 latest versions, Jan. 2025 to Oct. 14, 2026, my own scan), AnthroPAC's 10 filings,
NVPAC's 2 filings, the LDA API listings for Anthropic (70) and Nvidia (50), LD-203 items, BILLSTATUS files,
saved releases, letters, transcripts, and the posts collection (posts_all.tsv, sha256 a8f967f6...).

## Counts by verdict (98 elements)
- confirmed: 95
- wrong: 2
- wording: 1
- not supported: 0
- cannot check: 0

## Non-confirmed findings, most serious first

1. **BLOCKING, card 2 headline (hpsci-2).** It says "Peter Lofgren, gave $53,000 of the $74,500 (47%)". Lofgren gave
   $35,000: two lines of Oct. 5, 2026, $20,000 and $15,000, to Crawford Victory Committee (FEC 2038375, SA11AI.4129
   and SA11AI.4131). 35,000 / 74,500 = 47.0%, while $53,000 would be 71%. The table on the same card and card 1 both say
   $35,000. Fix: "gave $35,000 of the $74,500 (47%)".
2. **BLOCKING (wrong number, low stakes), card 7 Money (hpsci-7).** It says "the five committees’ 131 filings (48-hour
   notices included)". The archive on disk holds 113 filings of the five committees (C00462374, C00927939, C00570770,
   C00434191, C00494112; index through Nov. 29, 2026): 100 reports and 48-hour notices, plus 13 Form 1 and Form 99
   filings. The set's own Nvidia measurement also read 58 + 55 = 113. Fix: "113 filings", or "100 reports and 48-hour
   notices" if Forms 1 and 99 are left out.
3. **POLISH, card 5 dated record, Nov. 2026 line (hpsci-5).** "Crawford: 4, 12 letters to Huang; 13 with Himes (card 6)"
   can be read as a third letter to Huang that Himes co-signed. The Nov. 13 letter went to Lutnick, and Himes signed no
   letter to Huang (the same card says so). Fix: "4, 12 letters to Huang; 13 letter to Lutnick with Himes (card 6)".

## Points of note (confirmed)
- Card 3's "since" dates hold against the first posted report of each company naming each bill or its Senate companion.
  Anthropic: AI OVERWATCH Apr. 19, 2026 (Aquia Q1); Chip Security and MATCH July 20, 2026 (Anthropic and Fierce Q2);
  Remote Access Security Act never named. Nvidia: Chip Security July 18, 2025 (Nvidia Q2 2025); OVERWATCH and Remote
  Access Security Act Apr. 20, 2026 (Nvidia and Nickles Q1 2026); MATCH never named.
- Card 5's AnthroPAC counts hold against the PAC's own reports. July 7: 8 SB23 lines going to 7 members (Crawford,
  Coons, Rounds, Rogers twice through American Security PAC, Cramer, Warner, Mast). Sept. 25: 46 lines going to 43
  members (41 candidate committees, including Himes, plus Britt's and Schmitt's leadership PACs) and 3 other committees
  (DCCC, the New Democrat Coalition Action Fund, House Conservatives Fund). The receipt dates (Aug. 5 and Sept. 30)
  match the recipients' reports.
- Every figure mark on card 5 sits within 1 day of its date. The running-total steps add up to $45,500 and $29,000, and
  the shaded band runs July 14 to Oct. 5, 2026.
- No uncounted line naming Anthropic was found in the five committees' filings, the 48-hour notices, or the
  ActBlue/WinRed earmarks. The 6 ActBlue earmarks are the Himes gifts the set already counts. No line naming Nvidia was
  found. Control: the same scan finds the 11 Anthropic lines.
- Every quotation is word for word, and each cut is marked.

## What I could not check fully
- The count of Himes's 196 bills comes from the set's table, which was built from bill status files. I did not recount
  it against congress.gov. I checked that none of the 196 bills or their related bills appears in any bill number named
  in the 120 Anthropic and Nvidia API filings for 2024–26.
- The 10 pre-2024 Anthropic filings in the 80-file census were taken from tables/ld2_census.tsv. I did not re-read them.
- The ranks of other members rest on rankings.tsv. I recomputed the ranks from it but did not rebuild all 433 totals from
  the filings.

ready to post: no (2 blocking)
audit: complete
