# Story-and-fairness read, hfac (House Foreign Affairs), round audit-r6

**Retelling from the headlines alone.** People who list Anthropic as their employer gave $110,000 to the committees of Mast and Meeks, the two House Foreign Affairs leaders whose committee Huang faces Dec. 1. People who list Nvidia gave nothing. $52,000 of Mast's share came within 13 days, more than any other House member got in those days. Eight of the 13 givers also gave to leaders of the other committees Huang faces. Meeks's gifts came in two waves, the second on the day Anthropic's PAC gave him $2,500. Lobbyists at Nvidia's firms gave each man more than $12,500; those at Anthropic's firms gave little. Both companies' lobbying reports name the committee's chip bills, two of them the same, led by Mast's own. Amodei and Huang each met the committee behind closed doors in 2025. Meeks says the closed-door interview should not replace a public hearing. The story holds together card to card, and the strongest material comes first.

**Counts by verdict:** confirmed 7; wording 6; not supported 1 (14 rows).
Severity: 2 BLOCKING, 5 POLISH.

## Non-confirmed findings, most serious first
1. **Card 4 headline (BLOCKING, not supported).** "two coordinated waves": no filing shows the givers coordinated. Proposed: "Meeks's gifts came in two waves: $28,000 in October 2025, then $25,000 on June 29, 2026, the day Anthropic's PAC gave him $2,500". The build image already has this; the html copy carries "coordinated".
2. **Card 5 body (BLOCKING, wording).** "One $1,000 gift to Mast ... was hidden": implies concealment. Proposed: "... is not counted." The build image already has this.
3. **Card 1 headline (POLISH).** "Dec." ends one line and "1;" starts the next in the image. Use a non-breaking space ("Dec.&nbsp;1").
4. **Card 1 definition (POLISH).** Add the either-filing case: "...in the occupation field; on one of Meeks's givers' gifts ($7,000), in the campaign's filing though ActBlue's lists OpenAI (card 3)." Card 3's sentence on Todor Markov is fair as it stands: it states what each filing shows and nothing more.
5. **Card 7 date label (POLISH).** "May 2, 2025" sits beside "Neither gives the date." Proposed label: "Reported May 2, 2025".
6. **Card 6 method (POLISH).** "Nvidia's counts: a second, separate reading of the same filings, which finds the same Anthropic reports." Proposed: "The counts were made twice, separately; both readings find the same reports."
7. **Card 7 ads row (POLISH).** "$40 million" on a July 17 line, when the second $20 million came on July 21 (card 9). Proposed: "a group to which Anthropic announced $20 million in February and $20 million more on July 21, named Mast in its ad plan (July 17)."

## Judgements asked for
- **Card 5 (rebuilt):** fair to both companies and to both members. It applies one rule to both companies and compares like with like in the headline. It qualifies the Meeks figure with "by his committee's report", states that lobbyists' gifts are their own money and that firms have many clients, and says 3 of 30 lobbyists were named for the company. It is kept separate from the employer totals and the company PACs and sets no gift beside any act. The headline holds on both bases. Its only defect is "was hidden" in the copy.
- **Card 3, Markov sentence:** fair. It states each filing's employer and the counting rule, and no more.
- **Card 1 headline:** the words are sound; only the "Dec. / 1" line break needs a fix.

## Three changes that would most improve the set
1. Remove "coordinated" from card 4's headline.
2. Replace "was hidden" with "is not counted" on card 5.
3. Keep "Dec. 1" on one line in card 1's headline, and mention the either-filing case in card 1's definition.

Note: these two BLOCKING wordings appear only in the html copy (copy_s). The build images (build/hfac-4.png, build/hfac-5.png) and build html read "two waves" and "is not counted". A text diff of all nine copy pages against the build found no other differences.

ready to post: no (2 blocking)
audit: complete
