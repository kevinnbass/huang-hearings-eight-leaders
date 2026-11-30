# Reader N: numbers and quotations, combined Huang set (copy_n, 16 cards)

Read 2026-11-30. Inputs: audit-v4/copy_n/all-1..16.html (text, svg text, data- attributes); primary records: FEC .fec filings under money-trace-20261126/filings/, the Senate LD-2 JSON under research/primary/, BILLSTATUS XML, saved pages under all/pages/ (31 of 31 match SOURCES.tsv sha256), posts_all.tsv, rankings.tsv, and the three-chairmen repository README. Sums, shares, counts of people, ranks, day offsets of figure dots, report counts and post counts were all recomputed by script.

## Counts by verdict (findings.tsv, 317 rows)
- confirmed: 307 (65 of them are gift dots, each checked against its filing line)
- wrong: 3
- not supported: 3
- wording: 1
- cannot check: 3

## Non-confirmed findings, most serious first
1. **wrong: card 12, headline.** "Scott is #17 of 100 senators". The source has #19: rankings.tsv printed_rank is 19, and my recount finds 18 senators above $75,000. Card 1 and card 12's own figure label both print #19. Fix: "Scott is #19 of 100 senators".
2. **wrong: card 12, table row Scott.** "#17 of 100". Fix: "#19 of 100".
3. **wrong: card 6, headline.** "the three largest givers gave $134,500, 36.9% of the $340,050". The correct share is 134,500 / 340,050 = 39.55%. Fix: "39.6% of the $340,050".
4. **not supported: card 7 (and card 16 method), completeness of Khanna's givers.** Ro for Congress's Q2 2025 report (filing 1901934, lines 586-587) carries $7,000 reattributed on May 14, 2025 from Christian Jensen (Dragoneer) to Kate Jensen, employer Anthropic, Head Of Sales: $3,500 primary and $3,500 general, on memo lines. The counted basis drops reattribution memo lines, but the cards say only "net of refunds", so "Twelve people gave to Khanna" and $48,800 leave this out without saying so. Fix, either:
   - count it: 13 people and $55,800, then recompute Khanna's rank and the set totals; or
   - add to card 7: "A $7,000 gift reattributed from her spouse to Kate Jensen (Anthropic) is filed as memo lines and is not counted", and to card 16: "reattributions filed as memo lines are not counted".
5. **not supported: card 2 note and card 16, dating rule.** Both say each gift is "dated by the receiving committee's Schedule A". One of the 65 lines (Delia Gardner-Price, $50, 2025-06-13, to Khanna) is not on Ro for Congress's Schedule A. It is below the itemization threshold there, and its date and amount come from ActBlue's conduit report (sub_id 4082820251267533623; hard_money.csv HM17053). Fix: add "(one $50 ActBlue earmark is dated by the conduit's report)". The amount affects nothing printed beyond Khanna's "2 more, each under $300, $300".
6. **not supported: card 16 method, same line** (the counterpart of item 5). The fix is the same.
7. **wording: card 5 headline, "Warren four times".** Four lines name Warren, but the June 10 line is Anthropic writing to her. By the headline's own verbs ("met, questioned, written to or spoken about") she acted three times. Fix: "Warren in four records", or "Warren three times, and Anthropic wrote to her".

## What I could not check
- Card 1: "No saved page says whether the Intelligence and China committees' ranking members take part". This is a negative. I found no such statement in the pages I read; the closest is Himes's "we expect to see him on Capitol Hill next week".
- Card 5: "Crawford: no such record among the pages the four committee sets saved". This is a negative, and I did not re-search every page of the four sets.
- The ranks of the other 525 members come from rankings.tsv. I recomputed the ranks from it, but I did not re-derive every other member's total from the filings.

## Checks that passed (summary)
- **Gift lines.** All 65 match on date, amount, name and Anthropic employer: 63 against their cited filing lines, Edwards Appell in 2026545, Gardner-Price on ActBlue's line.
- **Missed lines and refunds.** A scan of every on-file report of the 11 receiving committees for Anthropic-employer lines found no uncounted direct line other than the Kate Jensen reattribution. The METR lines are Tao Lin's two to Crawford, as card 8 says. No refunds were made to the 29 givers.
- **Totals and ranks.**
  - Member totals, people counts and gift counts all match.
  - Committee and chair/ranking sums match.
  - The receiver-ledger bars match, including the $110,000 in two joint committees and the "traced further" split.
  - All ranks except Scott's on card 12 match, as do the 283 and 38 members with none.
- **Card 2 figure.** The 65 dots sum to $340,050, and every dot sits within 6.98 days of its date. The landmarks and report marks are at their dates.
- **Bills.** BILLSTATUS roles and dates check out for all 13 bill numbers. From the raw LD-2 JSON I recounted 8/5/5/2/1/1/1 reports (ten in all, posted Jan. 20 to Oct. 20, 2026), the two GAIN mentions with no bill number, and Remote Access and SAFE Chips in no Anthropic report.
- **Card 10.**
  - The five direct NRSC lines and AnthroPAC's Aug. 6 send date (its own report, 2013792) match; the NRSC records receipt Aug. 26 and the PAC's name as filed.
  - The 17 memo lines from five of the nine, under nine other joint committees, sum to $292,486.63.
  - The Tim Scott Victory Fund's Aug. 28 transfer memo lines name none of the nine.
- **Quotations.** All are word for word, with cuts marked, and with the dates, URLs and attributions given. Card 5's contact lines all check out, including the 24 signers of the Aug. 10 letter and both Moolenaar and Khanna questioning Clark. The post counts for all eight leaders match.
- **Rules.** The PAC gift is dated by the PAC's report. Dec. 1 is never called a hearing, and Dec. 3 is an open Senate Banking hearing.

audit: complete
