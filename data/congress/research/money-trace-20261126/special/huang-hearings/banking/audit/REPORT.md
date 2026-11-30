# Audit of the Banking hearing card set v1 (Scott, Warren), 2026-11-30T04:26Z

Independent element-by-element audit of build/banking-1..8 against the saved sources. The auditor did not build the set. All 56 SOURCES.tsv sha256 match. Every number was recomputed with the auditor's own parsers: the FEC .fec files, the BILLSTATUS XML, posts_all.tsv and rankings.tsv.

## Totals by verdict (findings.tsv, 52 rows)
- confirmed: 39
- wording: 12
- wrong: 1
- not supported: 0
- cannot check: 0

## Five most serious findings
1. **BK1-31 (card 4), wrong.** Report counts are by Senate number only, which breaks the project's companion rule (CLAUDE.md bills directive; bills/companion_counts.tsv). With companions counted:
   - AI OVERWATCH: 8 reports (3 own, 5 firm), not 2 (0 own).
   - GAIN AI: 2 (1 own), not 1 (0 own).
   - MATCH: 5 (2 own), not 4.

   Anthropic's own Q3 report names "H.R.6875 - AI OVERWATCH Act; provisions related to export controls and distillation".
2. **BK1-12 (card 2 headline), wording/fairness.** The dates are exact, but bracketing Scott's cosponsorship between a $3,500 and a $12,000 gift is the framing most open to a quid-pro-quo reading. The card never says BLADE was a bipartisan bill with four original sponsors: Hagerty, Kim (D), Scott and Cortez Masto (D).
3. **BK1-25 (card 3), wording.** The NRSC's own August report does list JFC-attribution memo lines for the Aug. 28 transfers. They name other donors and none of the nine. Card 3 says no report does so "yet for these gifts", and its headline sits next to the 22.4% share. That pairing invites the reader to think Anthropic money reached the NRSC. The record shows it did not.
4. **BK1-48 (card 8), wording.** The method describes only one Scott report. Card 1's "all to his joint fundraising committee" needs his other 21 reports tested. The auditor ran that test and found 0 hits, but the folder holds no table or check for it, and neither member's period start (Jan. 2025) is stated.
5. **BK1-05 (card 1), wording.** Warren's $0 is right for her 22 reports of Jan. 2025 to Sept. 2026. The test included memo text, and found no misspelling within edit distance 2 of "Anthropic"; the 6 substring hits are all "Philanthropy". "The 22 reports her 3 committees filed" reads as all her filings, so the period should be printed.

## Other wording findings
- Card 2:
  - Thread-list markers tell kinds apart by colour alone and contradict the chart legend.
  - On the chart, Warren's Feb. 10 triangle is hidden behind the Feb. 12 square.
  - The BLADE title lacks "of 2026".
  - The June 11 transcript is AI-generated, with the speaker inferred from context.
- Card 5: Scott never says Huang "owes" answers.
- Card 6:
  - The Axios topic line rests on the saver's paraphrase.
  - Punchbowl: "with Amodei and with Huang" claims separate meetings, which the excerpt does not.
  - Two truncated quotations end with a period inside the quotation marks.
- Card 7: Ziegler's employer is filed as "Anthropic PBC".

## Checked and confirmed (highlights)
- **Scott's gifts:** 9 lines and $75,000. The 22.4% share is 75,000 / 335,494.52, the line 11ai total, from 53 gifts by 38 other people.
- **Transfers:** $141,440 went to the NRSC on Aug. 28 in two lines. Cash at close was $236,724.57.
- **Receiver cells:** 0 / 0 / 0 / 75,000.
- **Ranking:** rank 19 of 100, with 62 senators receiving some money and 38 none.
- **Bills:**
  - All roles and dates are right.
  - No action after referral on any of the five bills.
  - House committee votes 42–0, 36–8 and 42–2.
- **Posts:** 5 of 178 and 2 of 79. All five quotations are word for word, and the choice of quotations is fair to both members.
- **Hearing notice and the Nov. 12 letters** match the card text.
- **Privacy and layout:**
  - No private addresses or family details appear.
  - Heights are within 3,300 px.
  - There are 8 cards, and no list has more than 9 rows.

Fairness: every card carries the motive line, and no card asserts a motive. Card 2's headline is the one framing flagged.

audit: complete
