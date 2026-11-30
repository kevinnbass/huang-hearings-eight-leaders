# hfac, audit-r3, reader n: report

I read the eight cards (copy_n/hfac-1..8.html, including the SVG data attributes and positions) against the primary records: FEC .fec filings for all six of Mast's and Meeks's committees, plus NRCC, AnthroPAC (C00946111), Adam Smith's committee and the other six leaders' committees; the 48-hour notices in fec-efile-bulk; the LD-2 JSON; the BILLSTATUS XML; the saved pages (all 46 sha256 values match SOURCES.tsv); posts_all.tsv; and a rendered image of the Nov. 12 scan. I recomputed every sum, count and day count by script.

## Counts by verdict (152 rows)
- confirmed: 145
- wrong: 3
- wording: 3
- cannot check: 1

## Findings that are not confirmed, most serious first
1. **Card 1, Meeks rank: wrong.** The card prints "#11 of all 433 House members". On the counted basis (the basis of Mast's #10), rankings.tsv gives Meeks rank 13, and the set's own tables/ranks.tsv says "#13 of all 433 House members". Twelve House members have more than $53,000, including Khanna at $55,800 and McClellan at $54,500. #11 is Meeks's own_doc rank, so the card uses one basis for Mast and another for Meeks. **Fix:** "#13 of all 433 House members".
2. **Card 8, Money paragraph: wrong.** The card says "the project attributes it to the NRCC ... (no line names the gift)". The NRCC's M7 report (file 2000696, filed July 20, 2026) has a memo line naming the gift: SA12.29609109, "GUPTA, RISHI", 2026-05-04, $3,000, "JFC ATTRIB: MAST VICTORY COMMITTEE", with ANTHROPIC in the occupation field. **Fix:** "Of one gift to Mast's joint committee, $3,000 is reported by none of his committees; the NRCC's own report lists it as its share of that gift (memo line, file 2000696)." Drop "the project attributes" and "(no line names the gift)".
3. **Card 3, note: wrong.** The card says "it reported seven that day". On June 29, 2026 AnthroPAC reported 13 contributions. Seven went to the named members (Moore's through Expect More Leadership PAC). The other six went to the NRCC ($15,000), GOP Winning Women 2026, Elect Democratic Women, the Congressional Black Caucus PAC, CHC Bold PAC and Aspire PAC ($5,000 each). Source: C00946111/1999114.fec. **Fix:** "it reported gifts to seven members that day (and six to party and caucus committees): Tom Barrett, ..."
4. **Cards 1 and 3, NRCC wording.** "not reported by his committees; attributed to the NRCC" is right on amount but reads as the project's inference. **Fix:** "reported by the NRCC as its share" (same source as item 2).
5. **Card 1, headline "received $110,000": wording, low severity.** $3,000 of it went on from Mast's joint committee to the NRCC, so the two men's own committees ended up with $107,000. This holds if "received" covers the joint committee, and card 1's body discloses the $3,000. **Optional fix:** "...$110,000 was given to their committees by people who list Anthropic as their employer".
6. **Card 1, footer "Independently audited; v6": cannot check.** It depends on audits outside this read.

## Checked with special care: dates of gifts placed beside events
- **Card 2 headline:** the $52,000 is nine lines from April 29 to May 11, 2026, each dated by the committee that received it (Mast for Congress, or Mast Victory Committee for Gupta and Lofgren on May 4). Axios, May 1, 2026 reports the committee's invitation to a May 4 gathering. Confirmed.
- **Card 3 headline:** Meeks Victory received the $25,000 on June 29, 2026, and AnthroPAC dated its $2,500 to Meeks June 29 in its own report. Confirmed under the set's rules. Meeks's campaign and leadership PAC dated their shares July 1, and his campaign logged the PAC check July 14; the card discloses the July 14 date.
- **Figure on card 2:** every gift dot, PAC square and landmark decodes to within 1 day of its date. Dots sum to $57,000 and $53,000. The six lobbying-report marks cover 8 reports on 6 posting dates.

## Other checks
- **Uncounted Anthropic lines:** none in his committees' reports. The 32 48-hour notices have 0 Anthropic lines. Outside his committees, only the NRCC memo in item 2 names a counted gift.
- **Earlier years:** the lake's 2020–2024 individual-contribution tables show no Anthropic gifts to these six committees. The 2026 table returns the 2025 lines, so the query could find hits. This supports card 5's "before anyone ... gave".

## What I could not check
- The count of 33 members with gifts in the window, and Mast's place as the top one, rest on the project's gifts_card for the other 31 members. I checked Smith's $29,000 against his filings.
- Expect More Leadership PAC is Blake Moore's only by the project's record. The FEC committee master lists it as a leadership PAC but does not name its sponsor.
- Whether H.R. 6879 has a Senate companion: I searched only the files on hand.

audit: complete
