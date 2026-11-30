# Independent number-and-quotation read: hpsci (audit-r3, reader n)

Pages read: audit-r3/copy_n/hpsci-1.html to hpsci-7.html (text, svg text, svg geometry, data- attributes, bar widths).
105 elements checked (findings.tsv): confirmed 100, wrong 2, wording 3, not supported 0, cannot check 0.

## Non-confirmed findings, most serious first

1. **hpsci-5 headline: wrong.** "the other $16,000 came in Aug.–Sept. 2025". The 2025 gifts are Bills $7,000 (Aug. 28, 2025, FEC 1920779) and Ziegler $7,000 (Sept. 11, 2025, FEC 1919777), which make $14,000. $74,500 − $60,500 = $14,000. Fix: "the other $14,000 came in Aug.–Sept. 2025".
2. **hpsci-2 headline: wrong.** "$35,000 of the $74,500 (45%)". 35,000 / 74,500 = 46.98%. Fix: "(47%)".
3. **hpsci-5 figure, Crawford acts row: wording.** The row shows 5 marks for Nov. 4–17 (Nov. 4, 12, 15, 16, 17). It has no mark for the Nov. 13 letter to Lutnick that Crawford sent with Himes (the HouseIntelDems post; card 6), but Himes's row does mark Nov. 13. Fix: add a Crawford mark on Nov. 13 and relabel it "6 in Nov. 4–17", or state that the rows show a selection. His Nov. 22 Fox remarks and the Nov. 23 three-chairmen statement (quotes.tsv C6 and D2) are also unmarked.
4. **hpsci-5 figure, lobbyist diamond: wording (small rule breach).** The marker sits at Apr. 15, 2026, the LD-203 date. The receiving committee, Rural America Counts PAC (FEC 1976862, SA11A.16427), reports the gift on Apr. 14, 2026. The set's rule dates an individual's gift by the receiving committee. Fix: move it to Apr. 14 (and other_money.tsv's date). The 1-day gap is within the 7-day tolerance.
5. **hpsci-4 note and sources line, hpsci-7 "Bills": wording.** "on file through Oct. 20, 2026". The filings on file include Navigators Global's Q3 2026 report for Anthropic (7b077098), posted Oct. 21, 2026, 19:45 EDT. It names none of the bills counted, so no count changes. Fix: "on file through Oct. 21, 2026", or say the Oct. 21 filing was read and names none.

## Scan for uncounted Anthropic lines
I extracted all 113 electronic filings (2025-01-01 to 2026-11-29) of Crawford for Congress, Crawford Victory Committee, Rural America Counts PAC, Himes for Congress and BEEPAC from the fec-efile-bulk zips, including 48-hour notices. A grep for ANTHROP / ANTRHOP / ANTROP finds:
- the 11 counted lines;
- Bills's two Sept. 1, 2025 memo redesignation lines (net zero, disclosed on card 7);
- the two AnthroPAC receipts (shown apart).

There are no refunds and no other Anthropic line. The ActBlue earmark lines in the bulk indiv26 extract are the same gifts. The METR-filed Tao Lin lines ($6,000) are disclosed on card 2. The Zaki and Keiser lines match card 7.

## What could not be fully checked
- The other 10 committee members' totals and all 433 House ranks were checked against rankings.tsv only, not rebuilt from each member's filings. The Crawford and Himes ranks were recomputed from that table.
- ActBlue and WinRed's own reports were not extracted (too large). The bulk indiv26 lines naming Anthropic were used in their place.
- Himes's 196 bills: I took the count from himes_bills_vs_reports.tsv. My own search of the 80 saved filings for each bill and its related bills found 0, with a control (the same search finds H.R. 6875 in 8 filings).
- The Dec. 1 letter: I read the image (chinaselect-20261112-letter.png) and confirmed its date, words and signers.

audit: complete
