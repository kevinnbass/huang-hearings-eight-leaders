# Audit v2 of the Banking hearing card set (Scott, Warren), 2026-11-30T04:38Z

I am an independent re-reader. I did not build this set or audit v1. I checked all 13 dispositions in ../audit/dispositions.tsv against the v2 cards (../build) and the saved sources. I also read every new sentence (diffed against ../build-v1/cards_text.tsv), read every headline for fairness, and looked at each PNG whole.

All 79 SOURCES.tsv sha256 values match, including the NRSC filing 2014360. Every count was recomputed with my own parsers:
- the .fec files
- BILLSTATUS XML
- bills/anthropic_report_bills.tsv and companion_reports.tsv
- posts_all.tsv
- pdftotext of the letters

## Totals by verdict (findings.tsv, 22 rows)
- confirmed: 19
- not supported: 1
- wording: 2
- wrong: 0
- cannot check: 0

Of the 13 dispositions, 12 hold on the v2 cards. BK1-38 does not.

## Findings not confirmed
1. **BK2-13 (card 6, BK1-38), not supported.** Card 6 says "Axios reports Warren told reporters they discussed chip export restrictions and AI safety." No saved Axios text says this. The topics appear only under "Context from the same page:" in the saved excerpt. That line is the saver's paraphrase. The fix: save the article lines that say it, or drop the sentence. The quoted Axios sentence itself is word for word.
2. **BK2-19 (card 2), wording.** "A record shows dates, not a motive" appears in the note and again in the footer.
3. **BK2-20 (card 8), wording.** The card says "every page saved in pages/". In fact the FEC filings and the posts file are referenced in place, though each is listed with its sha256 in SOURCES.tsv.

## Key confirmations
- **BK1-31: report counts.** Under the companion rule the counts are:
  - S. 4456: 8 (3 own, 5 firm)
  - S. 1705: 5 (2/3)
  - S. 4281: 5 (2/3)
  - S. 3150: 2 (1/1)
  - S. 5252: 1 (1/0)

  That makes 10 distinct reports, filed Jan. 20 to Oct. 20, 2026. The rule is stated on cards 1, 4 and 8. Card 2 has 7 diamonds, one for each distinct filing date.
- **BK1-26: NRSC memo lines.** Two transfers from the fund are dated Aug. 28: $107,015 and $34,425. Under them are 13 memo lines naming 9 people, none of them the nine. Neither the NRSC's September report nor its pre-general report has any Tim Scott Victory Fund line. Card 3's headline holds under every reading.
  - For the session (not on the cards, not part of the $75,000): the same NRSC filing lists Todor Markov, one of the nine, giving the NRSC $15,000 directly on Aug. 20, 2026 (aggregate $30,000). It also lists AnthroPAC giving the NRSC $15,000 on Aug. 26.
- **BK1-12: card 2 headline.** No gift appears in the headline. The four original sponsors and their parties are right: Hagerty R, Kim D, Scott R, Cortez Masto D. McCormick and Shaheen joined on Aug. 7. The dated list still shows Aug. 4 gift, Aug. 5 bill, Aug. 10 gift in date order, as the timeline directive requires, with the motive line beside it.
- **BK1-20: shapes.** Every list shape matches its legend shape. The chart positions match the dates. The Feb. 10 triangle is visible, and June 11 is drawn as a flag.
- **BK1-40: quotations.** Every quotation is word for word. Every cut quotation ends with an ellipsis.
- **BK1-05 and BK1-48: report periods.**
  - Warren: 22 reports for Jan. 1, 2025 to Oct. 14, 2026, with 0 lines naming Anthropic.
  - Scott: 22 reports for Jan. 1, 2025 to Sept. 30, 2026, with 9 lines, all in 2026545.
- **Other dispositions.**
  - BK1-13: the bill title is right.
  - BK1-15: the machine-transcript label is in place.
  - BK1-35: the Scott quotation is right.
  - BK1-39: no card names Punchbowl (control: v1 card 6 did).
  - BK1-44: names and employers are as filed.
- **Fairness.** No headline sets a gift date beside an act. None uses "after" framing, asserts a motive or characterises anyone.
- **Layout.** The PNGs are 2,235 to 3,240 px tall, all within 3,300.

audit: complete
