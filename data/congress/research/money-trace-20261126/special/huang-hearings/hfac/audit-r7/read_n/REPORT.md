# hfac, round audit-r7: independent number-and-quotation read (read_n)

Pages read: audit-r7/copy_n/hfac-1..9.html (text, svg text, data- attributes). Every number, date, count, name, bill, vote and quotation was checked against the saved filings and pages: the six committees' FEC filings (108 files from fec-efile-bulk), 18 ActBlue/WinRed reports streamed for every line earmarked to the six committees (21,622 lines), AnthroPAC, NVPAC, SIA, ITI, TechNet and BHFS PAC reports, the NRCC report 2000696, LD-203 reports (lobbyists-both raw), the lobbying reports of both companies (LDA raw json, 60 Anthropic and 44 Nvidia latest-version reports), the bill status files, and the saved pages. The Nov. 12 letter was read on its scanned image.

## Counts by verdict (findings.tsv, 170 rows, every card covered)
- confirmed: 161
- wrong: 7 (3 causes)
- not supported: 1
- wording: 1

## Non-confirmed findings, most serious first

1. BLOCKING. Card 5 headline: "Lobbyists at firms registered to lobby for Nvidia, and the firms' PACs, gave Mast and Meeks over $15,200 each". This is false on every basis. Mast $14,125 (lobbyists' own reports alone: $12,625) and Meeks $14,650 ($13,150). The card's own bars say $14,125 and $14,650.
   Fix: "... gave Mast and Meeks over $14,100 each ...". This holds with and without the two gifts in items 3 and 4.

2. BLOCKING. Card 2 headline: "$25,000 of Mast's $57,000 is dated within 13 days, April 29 to May 11, 2026". The nine lines dated Apr. 29 to May 11 sum to $52,000 (3,500+3,500+7,000+7,000+15,000+7,000+2,000+3,500+3,500). The figure band ("$52,000 in 13 days") and the footnote ("next to Mast's $52,000") agree with $52,000.
   Fix: "$52,000 of Mast's $57,000 is dated within 13 days, ...".

3. BLOCKING. Card 5 (and card 9) leaves out a gift that meets the card's own rule. Samantha Carl-Yoder gave Mast for Congress $250 on Sept. 29, 2025 (FEC 1920222, line 1377, tran SA11A.660778; name filed "CARLYODER", employer "BROWNSTEIN", occupation CONSULTANT, earmarked from WinRed).
   - She files LD-203s as a Brownstein Hyatt Farber Schreck lobbyist (registrant 7257) from 2023 to 2026. Her 2025 year-end report says "no contributions".
   - BHFS has been registered for Nvidia since July 15, 2025.
   - Lauren Diekman's $250 is counted. It was given the same day, through the same conduit, with the same employer string. The missing hyphen in the committee's spelling probably hid the match.
   - Fixes: Mast "Nvidia's firms $14,375"; BHFS row "15 lobbyists ... $11,375"; "3 of the 31 lobbyists here were"; data-seg mast-n-other 8375; card 9 "all 39 counted gifts re-read". The lobbyists'-own-reports figure ($12,625) is unchanged. These are 5 of the 7 "wrong" rows in findings.tsv.

4. POLISH (not supported). Rosemary Becchi gave Mast for Congress $500 on Nov. 21, 2025 (1932456, SA11A.668112, Millburn NJ, employer "information requested").
   - She is very likely the BHFS lobbyist of that name, who files LD-203s for BHFS from 2023 to 2026, but the line carries no employer. The set's rule for gifts found only in a committee's report (name and employer) therefore does not count it.
   - Record it as in doubt. The corrected card 5 headline holds with it (Mast $14,875) and without it.

5. POLISH (wording). Card 6 table heading "Chip bills before the committee". The GAIN AI Act (H.R. 5885) is referred to Foreign Affairs and not approved. It is named by 4 Anthropic reports (its own Q3 and Q4 2025; Aquia and Fierce Q4 2025) and 1 Nvidia report (Tiber Creek, Q4 2025), but it is not on the card. A reader may take the table as complete.
   Fix: retitle it "Chip bills the committee approved, and Meeks's own", or add the GAIN AI row (4 / 1, not approved). The headline is unaffected.

## Checked in particular (as asked)
- **Card 6's new row** (H.R. 6322 43-1, H.R. 6058 44-0, H.R. 8287 43-0, all approved Apr. 22, 2026): confirmed on the bill status files. Meeks cosponsored H.R. 8287 (Apr. 20, 2026) and is on neither of the other two; Mast is on none of the three. No lobbying report of either company names them or their Senate versions (S. 1473, S. 5400).
- **Card 6's headline**, recomputed over all seven approved chip bills: Anthropic's reports name 3 (6875, 3447, 8170); Nvidia's name 3 (6875, 3447, 2683), two the same. Every per-bill count was recomputed from the reports: 8/6, 5/11 (2 name only S. 1705), 5/0, 0/5, 0/0, and the union row 8/11. No other bill the committee approved is named; H.R. 3838 and H.R. 8800 were ordered reported by Armed Services.
- **Card 7's dates and ads sentence**:
  - Confirmed: Amodei roundtable Tuesday, Mar. 11, 2025; Fortune of May 2, 2025; Reuters (it gives only "Thursday"); Axios of May 1 with the May 4 gathering; Hudson on June 25, 2026; PFA plan of July 17; Anthropic's $20M on Feb. 12 and $20M more on July 21; Sept. 8 and Sept. 18.
  - Google video, Aug. 19 to Sept. 2, $20,000-25,000: 38 zip codes, all intersecting FL-21, 27 of them wholly (Census table).
  - TV: 6 spots ordered ($7,325); 5 invoiced ($5,725), aired Aug. 23-30; WPTV's invoice is not on file.
  - Every quotation is word for word, and its cuts are marked.

## Also scanned
- **Lines naming Anthropic**: no line in the six committees' filings or notices names Anthropic without being counted or disclosed. The only others are AnthroPAC's receipt lines (Mast July 29, Meeks July 14), which card 4 shows. There are no reattributions or refunds of the 13 givers.
- **Nvidia employer**: no Nvidia-employer line in any of the six committees or in ActBlue's or WinRed's lines to them through Oct. 14, 2026. The control: the same scan found all 11 ActBlue lines naming Anthropic, including Markov's "OPENAI".
- **Other lobbyists**: all 419 LD-203 filer names of the 16 firms were matched against every itemized line of the six committees. Inside a registration window, the only hits beyond the counted rows were Carl-Yoder, Becchi and one false match (a Carol Farr of Wauchula, a farmer's household, not Caroline Farr of Continental Strategy).

## Could not check
- **Other members' totals**: the House rank (#10, #13; counted basis, 433 members) and the 13-day comparison (20 members; Smith $29,000 next) use other members' totals from rankings.tsv and members.sqlite. Those totals were not re-derived from those members' filings. Note that rankings.tsv's printed_rank_text column shows Meeks #12 on another basis; #13 is right on the counted basis.
- **Crawford and Khanna ties on card 3**: checked in the pack database only. The Himes, Moolenaar and Tim Scott ties were spot-checked in their committees' filings.
- **Process claims**: "read twice, separately" and "member lists as saved Nov. 14" are statements about the set's process.

ready to post: no (7 blocking)
audit: complete
