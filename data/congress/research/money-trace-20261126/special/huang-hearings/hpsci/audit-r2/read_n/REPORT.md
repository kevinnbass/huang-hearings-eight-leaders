# hpsci (Crawford, Himes; House Intelligence): number-and-quotation read, audit-r2 copy_n

Reader: an independent subagent of session d18de85a. Pages read: audit-r2/copy_n/hpsci-1..7.html (text, svg text, svg mark positions, bar widths).
Findings: audit-r2/read_n/findings.tsv (102 rows).

## Counts by verdict
- confirmed 92
- wrong 2
- wording 6
- cannot check 2
- not supported 0

## Non-confirmed findings, most serious first
1. **wrong: card 1, Crawford's rank.** The card says "#21 of all 433 House members". rankings.tsv gives rank_counted 23 and printed_rank_text "#23 of all 433 House members". My recount of the 433 House rows finds 22 members above $45,500 (auchincloss $46,250 at #22; garbarino, lee-fl and mcclain tied at #19 with $47,000). The chairmen repo's EMP003 also says "23 of 433 (22 received more)". Fix: "#23 of all 433 House members".
2. **wrong: card 3 headline, "11 reports in all".** Ten distinct reports name any of the four bills by number or by Senate companion: 4 in-house and 6 by firms. The card's own table says 10, and pair_summary has anthropic_reports_naming_them = 10. I scanned the LDA API json myself and got the same 10. Fix: "... is named in Anthropic’s lobbying reports, 10 reports in all".
3. **wording: card 4 note, "Of the shaded $60,500, $22,000 is his."** The sentence just before it is about Moolenaar and Krishnamoorthi, so "his" reads as Krishnamoorthi, and on that reading it is false. The $22,000 is Himes's: 3,500 + 5,000 + 3,500 + 5,000 + 5,000. Fix: "$22,000 is Himes’s". "Both had backed chip export limits before" has the same problem. Fix: "Crawford and Himes had both backed ...".
4. **wording: card 5, Himes on CBS (Nov. 15).** The words are exact, but the quotation is cut at both ends with no ellipsis. The source reads "But again, if you read ... chips to China, and the question is, why?". Fix: “… if you read the reporting here, it looks like he has been the barrier inside the government to stopping the flow of these Nvidia chips to China …”.
5. **wording: card 4 dated row Dec. 19, 2025.** The card has “starve China of the compute they need”, but the source continues "to compete". This is a trailing cut with no ellipsis. Fix: add "to compete", or add an ellipsis.
6. **wording: card 4 figure.** One of Crawford's six bill triangles sits at Nov. 18, 2026, the date H.R. 9624 was reported. The legend says "bill cosponsored or introduced", and that event is neither. Fix: remove the mark, or give "reported" its own mark and legend words. The other five triangles sit on their bill-status dates.
7. **wording: card 7, "Lobbyists: only one named for Anthropic ... is counted".** Lobbyist money is in no total ("Not in these totals", cards 1 and 6). Fix: "... is shown". Also in "Members and posts from the congress-legislators committee file", posts do not come from that file. Fix: "Members from ...".
8. **wording (disclosure, optional): undisclosed memo lines.** Himes for Congress's Q3 2025 report (FEC 1920779) has two memo lines for Steven Bills / Anthropic dated 2025-09-01: -$3,500 "Redesignated to General 2026" and +$3,500 "Redesignated from Convention 2026". They net to zero and the totals are right. The original $7,000 was designated "Convention 2026".

## Scan of the receiving committees
I read every e-filing in fec-efile-bulk/index.tsv (through 2026-11-29) for C00462374, C00927939, C00570770 (RAC PAC, Crawford's leadership PAC), C00434191 and C00494112. I searched for any spelling of Anthropic ("ANTHR", "ANTRH" and similar).
- Every line found is counted or disclosed: the 11 counted lines, the two AnthroPAC receipts, the "ANTRHOPIC" misspelling, and the METR-employer gifts shown as not counted.
- The one exception is the Bills redesignation memo pair in finding 8.
- No refunds, no reattributions, and no earmark memo lines name Anthropic.
- The JFC's only transfer is $26,600 to the NRCC on 2026-03-12, before the Lofgren gifts.
- Control: the scan found all 11 counted lines and both AnthroPAC lines.

## What I could not check
- That SA 3505 "carries" the GAIN AI text: the amendment text is not saved.
- The FEC website's own list of the JFC's filings (Nov. 29). I used the local e-file index instead.
- Whether each member's list of unnamed AI bills is complete. The bills listed are verified; the search for others was not repeated.
- The footer's "Independently audited; v5".
- Nvidia's 11 for H.R. 3447 holds only if amendments (3A, 4A) are excluded; with them the count is 13. The card does not state that method.

audit: complete
