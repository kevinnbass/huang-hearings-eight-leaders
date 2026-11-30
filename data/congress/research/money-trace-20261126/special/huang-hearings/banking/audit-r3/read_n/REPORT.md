# banking set, audit-r3, reader n

Pages read: audit-r3/copy_n/banking-1..9.html. Checked against: FEC filings (Scott's 22 reports, Warren's 22, the NRSC's 10 for 2026, AnthroPAC's 7), the efile index, LDA JSON, bill status XML, the letters, the transcript, the release, the Axios copies, posts_all.tsv, the 8-Ks and rankings.tsv. Every sum, count, percentage and date was recomputed by script.

Findings rows: 88. Confirmed: 84. Wrong: 2. Wording: 2. Not supported: 0. Cannot check: 0.

## Findings that are not confirmed, most serious first
1. WRONG, card 4 headline: "$116,800". The NRSC's own reports give $118,600 for the three: Ziegler $44,300 (Feb. 5), Lofgren $18,300 (Feb. 17) and $26,000 (Feb. 18), Markov $15,000 (Apr. 28) and $15,000 (Aug. 20, through WinRed). The card's own body says $118,600. Fix: change the headline to "$118,600".
2. WRONG, card 8 headline: "six gave on July 13". By the fund's report, five gave on July 13 (Ehrlich, Johnston, Lin, Markov, Ziegler). Chen gave on July 14, as the card's own table shows. Fix: "five gave on July 13" (or "six on July 13–14").
3. WORDING, card 4: "14 more lines naming Anthropic as employer, from other people". The count is right, but the sentence follows the memo-line sentence, so it reads as 14 memo lines. In fact 12 are memo lines (Gupta 6, Denison 3, Merrill, Sellitto, Jones) and 2 are direct receipts (Bricken $44,300 on July 9; Burns $5,000 through WinRed on Oct. 6). Fix: "14 more lines naming Anthropic as employer, from other people (12 memo lines, 2 direct gifts), not shown."
4. WORDING, card 9 ("every cited source is saved with a fingerprint"): 116 of 118 hashes match. rankings.tsv and donor_other_federal.tsv have changed since they were hashed. Scott's rank (#19) and the counts (62 with gifts, 38 with none) still hold. Fix: refresh those two SOURCES.tsv rows.

## Notes (confirmed, for the record)
- Card 2 figure: there is one diamond per filing day (7 days), not one per report (10 reports). The legend makes no claim about count.
- Card 2: BLADE had four senators on Aug. 5. McCormick and Shaheen joined on Aug. 7.
- Card 4: one Lofgren memo line is filed as "PETER A." ($48,123, Winning for America Fund). It has the same employer and occupation, and it is counted among the 17 lines.
- Card 5: Anthropic's own Q3 2025 report (Oct. 20, 2025) names GAIN AI as S.Amdt. 3505 to S. 2296. That is outside the stated window of Q4 2025 to Q3 2026.
- Card 6: Warren's count uses the post's own text. Three more posts are bare links whose quoted or card text names Nvidia.
- Scan for undisclosed lines: across the 44 member-committee reports, the only Anthropic lines are the nine counted. Every NRSC Anthropic line is either counted or disclosed (the 14 lines from other people, the 3 subscription payments). There are no refunds, reattributions or unlisted earmarks.

## What could not be checked
- The ranks of the other 99 senators came from rankings.tsv. They were not rebuilt from each senator's filings.
- Huang's identity as "Jen-Hsun Huang" in the 8-K was taken as the same person.

audit: complete
