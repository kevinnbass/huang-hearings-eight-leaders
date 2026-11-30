# Reader N, set china (Moolenaar, Khanna), round audit-r3

Pages read: audit-r3/copy_n/china-1.html to china-9.html (text, svg text, data- attributes). Rows: findings.tsv (143).

## Counts by verdict
- confirmed: 134
- wrong: 2
- wording: 6
- not supported: 0
- cannot check: 1

## Non-confirmed findings, most serious first
1. **Card 8, Abdul Rahman Jandali's rank: wrong.** The card prints #45. His $7,000 (1 member) ties Kate Jensen and Collin Burns at $7,000, and both of them are printed #55. Recomputed from donor_gifts.tsv (serving members, ties share), and givers.tsv also has 55. Fix: "#55".
2. **Card 1, Khanna's gift count: wrong.** The card prints "18 gifts". The count is 19: 18 itemised lines on Ro for Congress reports, plus ActBlue's $50 of June 13, 2025 (1909062, SA11AI_718970028). That $50 is already in the card's $55,800, its 13 people and its "26 gifts" together (18 + 7 = 25, so the card contradicts itself). Fix: "19 gifts".
3. **Card 4 headline: wording.** "the GAIN AI Act, a chip bill Moolenaar sponsors, and one more he cosponsors". The second bill is H.R. 9340, the Ratepayer Protection Act, which covers utility costs for large-load customers. It is not a chip bill. Fix: "…and a data-center power bill he cosponsors".
4. **Card 9, Moolenaar Victory Fund: wording.** The card says "its five reports on file". Of the five filings, two are Forms 1 (statements of organization) and three are Forms 3X. All five show 0 Anthropic lines. Fix: "its three reports of receipts on file" or "its five filings on file".
5. **Card 5, Khanna's quotation: wording.** "…mandatory third-party verification”" stops mid-sentence (the source continues ", even if that third party verification…") and has no ellipsis. Fix: add "…" before the closing mark.
6. **Card 5, Clark's answer: wording.** "…we first need to design those tests”" stops mid-sentence (the source continues "and really agree on those…") and has no closing ellipsis. Fix: "…design those tests …”".
7. **Card 5, label: wording (minor).** "Khanna asks" sits over a statement ("I appreciate Anthropic's thoughtful approach…"). The question comes after it. Fix: "Khanna says", or merge the two.
8. **Card 8 headline: wording (low).** "The three largest givers to Congress … all gave to these two" holds on the set's counted basis (Lofgren #1, Bills #2, Ziegler #3). On dollars reported by candidates' own committees, #3 is Todor Markov, who gave to neither. The rank note on the card defines the basis, so the headline can stay. Optionally say "by the dollars counted here".
9. **Card 9, 2023 lobbyist items: cannot check.** Keiser $750 on 6/22/2023 and Cox $500 on 6/30/2023 to Moolenaar are only in the pack table lob_not_counted.tsv. No primary LD-203 page for them is saved here. The 2024-06-28 $500 item is confirmed against ld203_items_three.jsonl and the Navigators ARI filing.

## Reattribution rule (11 CFR 104.8(d)(3) memo lines)
The rule is applied once, and only where the filing shows it. Khanna's Q2 2025 report (1901934) has two lines for Kate Jensen, 586 (P2026) and 587 (G2026), each $3,500, employer Anthropic, memo X, "* Reattributed from 3/14/2025 from spouse". Both are tied to tran 13148551, Christian Jensen −$7,000, employer Dragoneer. They are counted once, as khanna|2 and khanna|3 ($7,000). Christian Jensen's original lines of 3/14/2025 (1886959:200, 443, 559) list Dragoneer and are not counted. No other reattribution line in either committee's reports names Anthropic.

## Scan for Anthropic lines not counted
Sources read:
- all 18 F3 reports of both committees, plus the 2 superseded originals
- 26 F6 notices filed up to Nov. 2, 2026
- 5 Moolenaar Victory Fund filings
- the FEC indiv26 bulk lines naming Anthropic with either committee
- conduit tables (ActBlue and WinRed earmarks)
- AnthroPAC's F3X reports, Apr. to Oct. 14, 2026 (control: 111 SB23 lines read)

Result: every line naming Anthropic is a counted gift or one of 8 Moolenaar redesignation memo lines. Those 8 move primary money to the general election for gifts already counted (Ziegler, Lin, Bricken, Lofgren) and net to $0. No refund lines. No AnthroPAC gifts to either committee.

## What I could not check
- The 2023 LD-203 items (above).
- The current lake LDA tables end April 2026, so bill naming was checked against the raw lda.gov JSON in huang-three-chairmen-ties/data/*/raw/lda. Whether that pull holds every Anthropic and Nvidia filing up to Oct. 21, 2026 is assumed, not proven.
- Provenance note, not on any card: the gifts.tsv pointer for khanna|4 ("indiv26.zip sub_id 4082820251267533623") is not in indiv26.zip. The $50 line was confirmed in ActBlue's e-filing 1909062 instead.
- Note: rankings.tsv column printed_rank still says 17 for Khanna. rank_counted, which the card uses, is 11.

audit: complete
