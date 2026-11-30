# china set, round audit-r4, number reader (read_n)

Pages read: audit-r4/copy_n/china-1.html .. china-10.html (text, SVG text, data- attributes).
Rows checked: 149 (findings.tsv). Verdicts: confirmed 145, wrong 2, wording 2, not supported 0, cannot check 0.

## Non-confirmed findings, most serious first

1. BLOCKING, card 1 headline: "$85,750 from people who list Anthropic as their employer to the two leaders". The filings give $87,550 ($31,750 to Moolenaar + $55,800 to Khanna). The body of the same card says "Together $87,550", and card 2's columns add up to $87,550. Fix: "$87,550 from people who list Anthropic as their employer ...".
2. BLOCKING, card 3 headline: "22 people who list Nvidia gave Khanna $22,760 in 47 gifts". The count is 74: 43 lines on his campaign's reports, 30 that only ActBlue itemises, and 1 on a 48-hour notice. The table on the same card and card 1 both print 74. Fix: "in 74 gifts".
3. POLISH, card 3, "Before 2025 ... $8,250 to Khanna from 8 people who list Nvidia". The $8,250 is right ($7,750 on committee lines, which match the lake line for line, plus a $500 ActBlue earmark), but the gifts come from 7 people. The 8 counts Ani Vaidya and Aniruddha Sudhir Vaidya as two: the same Sunnyvale computer engineer, who also filed as "Ani Sudhir", and whom the table above shows as one giver. Fix: "from 7 people" (or "8 names as filed").
4. POLISH, card 6, GAIN AI Act note: "Four more reports name the act without its House number ... two for Nvidia (the same quarters)". Anthropic's two do name it. Nvidia's Q3 and Q4 2025 reports (5970151e amended by adf866b5; ade7c6b4 amended by e76ce48d) say only "S.A. 3505" in their NDAA line and never give the act's name. Fix: "... and two for Nvidia (the same quarters), which cite it only as Senate amendment 3505".

## Verified against the primary records (highlights)
- Khanna's campaign reports (filings/C00503185, latest versions): the 18 Anthropic lines add up to $55,750, plus Gardner-Price's $50 that only ActBlue's 1909062 itemises, giving $55,800 from 13 people in 19 gifts. Fifteen of the gifts are $3,500, so the median is $3,500. Kate Jensen's reattribution memo is word for word (from Christian Jensen, Dragoneer, March 14, 2025). Jandali's line carries the 60-day memo. No refunds.
- Nvidia's side for Khanna, recomputed from his reports, from the ActBlue reports in force (re-grepped from the original bulk zips) and from notice F6 2034953: report lines $18,069 (43 gifts, 9 people), ActBlue-only $1,191 (30 gifts, 12 more people), notice $3,500 (Albanese, Oct. 19, filed Oct. 21). That totals $22,760 from 22 people in 74 gifts. The median is $25, with 42 of the 74 at $25 or less. The largest gift is $3,500, all 74 lines carry California addresses, and the best seven-day total is $5,265. The top-five rows and "17 more, 61 gifts, $2,510" match. Twelve of Khanna's 13 Anthropic givers are in California (Tao Lin files from Worcester, Mass.).
- Moolenaar: I scanned all 48 of his campaign, MVF and TULIP PAC filings for 2025–26, plus WinRed and ActBlue. Anthropic: $31,750 from 6 people in 7 gifts (the redesignation memo pairs net to zero). Nvidia: none. MVF has five filings and no Anthropic line.
- AnthroPAC (7 reports, 111 SB23 lines): nothing to either member. NVPAC: Form 1 dated Aug. 27, 2026; its one report has no SB23 (15 SB21b lines, all fees). The trade-group PACs (57 report versions re-opened): nothing to either.
- Ranks: Khanna #11 and Moolenaar #51 on the counted basis (rankings.tsv rank_counted; note its printed_rank column still says #17 for Khanna). Givers' ranks on card 2 match a recomputation over serving members only. donors.tsv, which also counts candidates, gives different ranks; the card's caption states the members-only basis, so the card is right.
- Lobbying: I recounted from the LDA JSON. Anthropic: 8, 5 (3 + 2 naming only S.1705), 5, 0; GAIN 2; H.R. 9340 1; 10 distinct reports. Nvidia: 6, 11 (13 versions, with the two amendments counted as one report each), 0, 5; GAIN 1. Roles, dates and official titles match the BILLSTATUS files. H.R. 9340's related Senate bill S.5028 appears only in the report already counted. No other Moolenaar or Khanna bill on the AI-or-chips list is named in an Anthropic report, by number or by title.
- Quotations checked word for word: the Nov. 12 letter, the Nov. 12 release, the transcript (5 excerpts), posts (204 and 17 collected; 4 own posts plus 1 repost; 7 of 15 reposts name Huang or Nvidia), the Moolenaar statement, the Stanford event page, the Aug. 10 letter (24 signers), the Sept. 17 release, and Anthropic's PFA page. The PFA ad ran Aug. 5–25 per Google (UTC), in MI-2.
- District: the Clerk's profile shows CA-17. Khanna's "Our District" page says "encompasses cities in Santa Clara and Alameda counties" and lists "NVIDIA Headquarters" (sha256 matches SOURCES.tsv). Nvidia's LD-2 address is Santa Clara, CA.
- Figure (card 4): all 53 marks sit within one day of their dates; the gift marks add up to $31,750 and $55,800.
- Rules: Dec. 1 is never called a hearing, there are no street addresses, gifts are dated by the receiving committee, and the reattributed gift is counted for Kate Jensen.

## What I could not check fully
- The raw employer and occupation fields of the four name-only lobbyist lines on card 10. I took them from the set's table and did not re-read them.
- The ActBlue scan was by employer word; unitemised gifts are invisible, as the cards say.

ready to post: no (2 blocking)
audit: complete
