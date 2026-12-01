# Number read, banking set, round 7 (read_n)

Scope: S/audit-r7/copy_n/banking-1..10.html. Each number, date, name, count and quotation was checked against the primary records. FEC e-filings were re-extracted from the daily bulk zips (fec-efile-bulk), including all 18 ActBlue and WinRed report versions in force (run on a worker). Also read: the FEC bulk files in the lake for 2020-2024, the LDA filing and LD-203 JSON, the bill status XML, saved letters, the transcript, Axios, the 8-Ks and posts_all.tsv. My extracts and scripts are in read_n/work/.

## Counts (findings.tsv, 108 rows)
confirmed 104 · wrong 2 · not supported 1 · wording 1

## Non-confirmed findings, most serious first
1. BLOCKING, card 5 headline: it prints "$186,100". The record gives $118,600: Ziegler $44,300, Lofgren $18,300 + $26,000, Markov $15,000 + $15,000 (NRSC 1955499, 1977833, 2014360). The card's own body line also says $118,600. Fix: "Three of the nine gave the NRSC, which Scott chairs, $118,600 of their own; Anthropic's PAC, $15,000".
2. BLOCKING, card 1 Nvidia sentence: it prints "Warren $1,595.90". The record gives $1,959.50: $1,304.00 on her campaign's reports plus $655.50 in 48 ActBlue-only earmarks, from 6 people in 59 gifts. The card's own parts add to $1,959.50, and card 8 prints $1,959.50. Fix: "$1,595.90" to "$1,959.50".
3. BLOCKING, card 1, 2020-2024 sentence: "people who list Nvidia gave Warren $8,028 (net of one $675 refund)". The figure is right for Warren for Senate (C00500843): $8,703 from 7 people, less the 22Y refund to McIntyre ($675, July 2, 2024, file 1812571). It leaves out her presidential committee, Warren for President, Inc. (C00693234). In FEC bulk 2020 (lake.fec_individual_contributions_2020) that committee lists 46 gifts dated Jan. 3 to March 23, 2020, totalling $5,377, from 24 people who list Nvidia. Read plainly ("gave Warren"), the sentence understates. Fix: "gave her Senate campaign $8,028 (net of one $675 refund)", or add C00693234 (and any other Warren committee of 2020-24) and print the new total. Check the other sets that print $8,028. Anthropic's side stays $0 either way: no Anthropic-employer line to C00693234.
4. POLISH, card 9 Nvidia paragraph: "$23,000 from other lobbyists at the firms" and "Of the $28,000, $23,000 (four gifts of Aug. 12-31, 2026) is on no lobbyist's report yet" are both correct. They are different sets of gifts: the first is six gifts from 2023 to 2026; the second is the three Aug. 2026 lobbyist gifts plus the firm PAC's $2,500. A reader will take them for one figure. Suggested wording: "Of the $28,000, four gifts of Aug. 12-31, 2026 ($23,000: three lobbyists' $20,500 on the Victory Fund's July-Sept. report and the firm PAC's $2,500) are on no lobbyist's report yet".

## Checked as the launch message asked
- Card 1, Warren's Nvidia side: the original report 2024347 files McIntyre's two lines as "Nvidia". The amendments 2043267 and 2048590 file them as "Nuidiacarp". Both are counted, per R11. The 2020-24 figure of $8,028 and its $675 refund are confirmed for her Senate committee; see finding 3.
- Card 9, the two $23,000 figures: both are right; see finding 4.
- Card 6 note: S. 3150 is named by number in 2 reports (Anthropic f1f12efe, Fierce b0e6f976), plus 1 by name only (Aquia Group, LLC, 7d16065c, Jan. 20, 2026). Anthropic's own Oct. 20, 2025 report names "GAIN AI" only as S.Amdt. 3505 to S. 2296, before S. 3150 existed, so leaving it out is right. 10 reports, Jan. 20 to Oct. 20, 2026. Nvidia's 36 reports: 6 / 11 / 0 / 1 / 0, and 5 for S. 3519. All confirmed.
- Card cross-references after the reorder: 1 to 9, 8 to 1 and 2, 9 to 1, 10 to 5 and 9. Each points at the right card.
- Rules: PAC gifts are dated by the PAC's own report (AnthroPAC Aug. 6, BHFS-E PC PAC Aug. 31). Individual gifts are dated by the receiving committee (Anderson Apr. 20). Dec. 1 is not mentioned. No street address appears. The either-filing rule (R201) was checked both ways for both companies: on Warren's committees no ActBlue earmark names Anthropic, and the 7 WinRed Anthropic earmarks to the Victory Fund give the same employer on both filings.
- Unreported Anthropic lines: the scan of all 22 + 22 reports, the original and amended Warren Q3 reports, the NRSC's 10 reports and the conduit earmarks found no Anthropic line that the cards do not count or disclose. The NRSC's 14 other lines and its 3 subscription payments are disclosed on cards 5 and 10.
- Figure on card 2: every mark sits within 1 day of its record date (axis 0.728 px a day), and the circle sizes follow the dollar amounts.

## What I could not check
- Savary Taylor's 2023 committee line in the FEC bulk (her LD-203 item was read).
- The lobbyist roster's employment of Brownstein, Kuipers Blake and Hoffmann at their firms on the gift dates (the firm names are read from the employer fields).
- Two 118th-Congress bill status files that are not on disk (S. 2226, S. 2321), so Tim Scott's cosponsor role on those bills was not read.
- Whether Warren had committees in 2020-24 other than C00500843 and C00693234.
- Card 10's "21 reports": 18 conduit report versions cover 2025-26; with three late-2024 versions the count is 21. Recorded as confirmed with a note.

ready to post: no (3 blocking)
audit: complete
