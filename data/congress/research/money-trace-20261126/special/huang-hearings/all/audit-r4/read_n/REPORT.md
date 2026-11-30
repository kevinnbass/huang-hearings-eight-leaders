# Number-and-quotation read, set "all" (16 pages, all-1 ... all-16), round audit-r4, reader n

Read: the 16 pages in audit-r4/copy_n only, against the primary records (FEC filings re-read line by line, LDA filings, bill status XML, saved pages, the posts collection). No build, story, ROUNDS, DESIGN, earlier audit or planted file was opened.

## Counts by verdict (findings.tsv, 224 rows)
- confirmed: 218
- wrong: 2
- wording: 2
- cannot check: 2
- not supported: 0

## Non-confirmed findings, most serious first

1. **Card 12, headline: "$27,260 of it to Khanna"** (wrong). BLOCKING. The Nvidia figure for Khanna is $22,760: $18,069 itemised by his campaign (43 lines, 9 people, re-read in C00503185 reports), $1,191 in ActBlue earmarks (30 lines, 12 more people), and $3,500 on 48-hour notice 2034953 (Albanese, gift dated Oct. 19, 2026). The card's own table and body, card 1 and card 7 all say $22,760. The headline has the digits transposed, and its "of it" share would be larger than the $23,552 total. **Fix:** "$27,260" -> "$22,760".

2. **Card 6, headline: "the three largest givers gave $134,500 of the $347,050 to these eight, 33.8%"** (wrong). BLOCKING. 134,500 / 347,050 = 38.76%. **Fix:** "33.8%" -> "38.8%".

3. **Card 12, "Earlier years ... people who list Nvidia gave Khanna $8,250"** (wording). POLISH. The total comes from the 2020, 2022 and 2024 cycle bulk files and includes a $500 gift dated Dec. 3, 2019 (2020-cycle file). By calendar year 2020–2024 it is $7,750. The parenthetical "(the FEC's bulk files, 2020–2024)" makes this true as worded. **Optional fix:** "(the FEC's bulk files for the 2020–2024 election cycles)".

4. **Card 5, "the automatic transcript names no speaker"** (wording). POLISH, optional. This is true of speaker labels. But at [1:01:36] a witness refers to "the question that Chairman Scott also led with, with respect to Alibaba and the anthropic distillation", so the transcript itself ties the opening question to Scott. Nothing on the card is wrong; this fact could only strengthen it. No change is required.

Cannot check (not errors):
- Card 1: "No saved page says whether the Intelligence and China committees' ranking members take part". This is a negative about saved pages, and no contrary page was seen.
- Card 12: "people who list Anthropic gave the eight nothing" in 2020–2024. Only the pack's pre-2025 table was checked (no row for the eight). I did not re-derive it from the bulk files.

## What was checked, by primary source
- **All 67 Anthropic gift lines:** each re-read in the committee's filing by transaction id (66), plus the Gardner-Price $50 in ActBlue report 1909062. I checked date, amount, name and employer/occupation as filed. The member totals, people counts, ranks (against rankings.tsv), the card 6/7/8 giver rows and marks, and the card 9 placement (incl. JFC transfer memo lines in Mast, Valor, Meeks and Build America reports) all agree.
- **Scan for uncounted Anthropic lines:** every report version in force and every 48-hour notice of the 22 committees (campaign, JFC, leadership PAC). The scan found all 67 counted lines (control). Nothing uncounted turned up apart from memo redesignations and JFC-transfer memos. The Jandali memo line and the Kate Jensen reattribution are counted and disclosed. The Tao Lin (METR) and Thomas Brown (not employed) lines are excluded and disclosed. The AnthroPAC receipts are on card 11. The Jensen reattribution lines carry memo code X in the filing; the set counts them under its stated reattribution rule and says so on cards 7 and 16.
- **Nvidia side:** committee-itemised lines re-derived by my own scan (Khanna $18,069 / 9 people / 43 lines; Warren $54 / 2 / 9; others 0). I also read the 48-hour notice 2034953, both WinRed reports for Scott (all 3 lines, $82.95), and ActBlue 2038132 (3 lines sampled). NVPAC's F1 and its only F3X (operating lines only), SIA, ITI and TechNet PAC reports (only the 4 printed gifts reach the 22 committees), and the NRSC Nvidia line ($226.82) were all checked too.
- **NRSC (card 10):** direct gifts $118,600 (3 of the nine), and $292,486.63 via 9 other JFCs from 5 of the nine, re-summed from the 10 NRSC reports. The AnthroPAC receipt of Aug. 26 was checked as well.
- **AnthroPAC (card 11):** 7 reports. The sent dates, the receipt dates on the recipients' reports, the campaign counts per day (6, 7, 41) and the party gifts all agree.
- **Lobbying (cards 3, 4):** I recounted the Anthropic reports (8/5/5/2/1/1/1, with own vs firm splits) and the Nvidia reports (6/11/0/5/1, with amendments 3A/4A counted once) from the LDA JSON by bill number in both chambers. The GAIN no-number reports were checked against their texts.
- **Bills:** every sponsor and cosponsor role and date for the eight, from the BILLSTATUS XML (incl. SAFE Chips, BLADE's four Aug. 5 sponsors).
- **Quotations:** every quotation on the cards is word for word against saved pages or posts_all.tsv, with cuts marked and dates and speakers matching.
- **Card 2 figure:** 67 gift marks sum to each lane's total, and every mark sits within 6.9 days of its date. The "eight days" claim checks out (51.4%), as do 77% and 57%, the post counts, the 10 report marks and the landmark dates.
- **Rules:** a PAC gift is dated when sent, an individual's by the receiving committee; Dec. 1 is never called a hearing; no street address is printed.

## Not checked
- Every ActBlue and WinRed line for Khanna and Warren (74 GB). Only samples were re-read (4 lines, all matching); the totals rest on the nvidia-side table for those lines.
- The ActBlue reports after June 2025 were not scanned for Anthropic earmarks the committees did not itemise. The 22 committees' own reports were scanned in full.
- Ranks were checked against rankings.tsv, not re-derived from every member's filings.

The rest of the set is sound: every other number, date, name, bill, vote, count and quotation checked out against the records.

ready to post: no (2 blocking)
audit: complete
