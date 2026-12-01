# hpsci, audit-r7, story-and-fairness reader (read_s)

## Retelling from the headlines alone
Six people who list Anthropic as their employer gave $74,500 to the two leaders of House Intelligence, Crawford (chair) and Himes (ranking member). One of them, Peter Lofgren, gave $35,000 of it (47%) on one day to Crawford's joint fundraising committee, none yet reported as passed on. On Nov. 12 Crawford and two other chairmen urged passage of four chip-export bills; Anthropic's Sarah Heck urged three of them on Nov. 22; lobbying reports for Anthropic had named those three by July 20, Nvidia's three of the four by April 20. Anthropic's reports name four of the five chip-export bills Crawford cosponsors (10 reports), Nvidia's three; neither names any of Himes's bills. 81% of the money is dated July 14-Oct. 5, 2026. Both men have publicly criticised Huang and Nvidia. The last card gives the method.

## Counts by verdict
confirmed 9; wording 10 (BLOCKING 2, POLISH 8); wrong 0; not supported 0; cannot check 0.

## Non-confirmed findings, most serious first
1. r7s-001, card 1 lead (BLOCKING). "steered to the committee's two leaders" -> "to the committee's two leaders". "Steered" says someone directed the money; the record shows six people's own gifts. The build image already lacks the word.
2. r7s-002, card 3 headline (BLOCKING). "Anthropic's Sarah Heck echoed three of them" -> "Anthropic's Sarah Heck urged three of them". "Echoed" says Anthropic followed the chairmen; the card's own record shows its reports named the bills months earlier ("We've long championed"). The build image has "urged".
3. r7s-003, card 5 body (POLISH, fix recommended). "asks about his 'interactions with a ... intelligence asset'" -> "The chairmen's first joint letter to Huang (dated Nov. 4) ... asks about Huang's 'interactions ...'". The paragraph names only Crawford and Himes.
4. r7s-004, card 5 figure (POLISH). The shaded band ends at Oct. 5 and Lofgren's two rings sit half outside it, overlapping as an "8": extend the band a few days past Oct. 5 and set the rings side by side.
5. r7s-006, card 4 total row (POLISH). Nvidia's cell is empty while the headline gives Anthropic's "10 reports in all": fill Nvidia's distinct count, or drop "10 reports in all" from the headline.
6. r7s-005, card 4 headline (POLISH). "neither company's names any of Himes's 196 bills" -> "neither company's reports name any of the 196 bills Himes sponsored or cosponsored".
7. r7s-007, card 3 headline grammar (POLISH). "... on Nov. 22. Lobbying reports filed for Anthropic had named those three by July 20, 2026; Nvidia's had named three of the four by April 20, 2026".
8. r7s-008, card 2 (POLISH). "employer filed as 'METR'" -> add ", a separate AI-evaluation organisation, not Anthropic".
9. r7s-009, card 5 dated record (POLISH). Drop "- what he said, not why anyone gave"; the footer limit covers it, and the tag names a link it denies.
10. r7s-010, card 5 body (POLISH). "46 on Sept. 25: to Himes ..." -> "and 46 gifts on Sept. 25: one to Himes (received Sept. 30), the rest to 42 other members and 3 other committees".

## Judged as asked
- Card 3 headline: the facts and the side-by-side with Nvidia are fair; the verb in the html copy ("echoed") is not; the grammar is heavy but parseable.
- Card 4 with its fifth row: H.R. 6322 fits; the headline, the label, the total line and card 5's second April 21 triangle agree.
- Card 5 at phone width: labels and marks are readable and identity is by shape and legend; the one fault is that the Oct. 5 rings sit on the edge of the shaded band.

## Three changes that would most improve the set
1. Remove "steered" (card 1) and "echoed" (card 3) so the html matches the neutral build wording.
2. Name Huang in card 5's letter sentence.
3. Card 4: give Nvidia's distinct report count beside Anthropic's 10.

ready to post: no (2 blocking)
audit: complete
