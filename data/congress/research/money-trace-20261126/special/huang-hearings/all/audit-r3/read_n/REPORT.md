# Reader n: set `all` (16 pages, audit-r3/copy_n)

Read only copy_n pages and primary records (FEC .fec filings of all 20 committees of the eight leaders, NRSC and AnthroPAC; ActBlue conduit lines; LDA JSON for 2026 and lake.lda_filings for 2025; BILLSTATUS XML; saved pages with sha256; posts_all.tsv; rankings.tsv). Every sum, count, rank and share recomputed by script.

## Counts by verdict (203 rows)
- confirmed 195
- wrong 2
- wording 4
- not supported 0
- cannot check 2

## Non-confirmed findings, most serious first

1. **Card 12, headline: wrong.** It says "Of 433 House members, 238 received nothing". rankings.tsv has 283 serving House members at $0, and the card's own figure note says "the 283 with none". **Fix:** "283 received nothing".
2. **Card 6, headline: wrong.** It says the three largest givers' $134,500 is "36.8%" of $347,050. 134,500 / 347,050 = 38.755%. **Fix:** "38.8%".
3. **Cards 9, 10 and 16, AnthroPAC gifts to four of the eight: wording (disclosure).** The receiving committees' reports carry four AnthroPAC lines that no card counts or shows:
   - Meeks $2,500 (sent 2026-06-29, received 07-14, filing 2046473)
   - Mast $2,500 (sent 07-07, received 07-29, filing 2004593)
   - Crawford $1,000 (sent 07-07, received 08-05, filing 2025883)
   - Himes $2,000 (sent 09-25, received 09-30, filing 2023953)

   That is $8,000 in all, per AnthroPAC's own reports (1999114, 2007147, 2031402). The cards say only that the PAC is "not in these totals". Card 10 shows the PAC's $15,000 to the NRSC, so a reader could infer the PAC gave the leaders nothing. **Fix:** add one line, for example to card 9's note or card 16: "Anthropic's PAC also gave Mast $2,500, Meeks $2,500, Himes $2,000 and Crawford $1,000 (dated by the PAC's reports; not in these totals)."
4. **Card 12, note "Ranks as the project's ranking of every member prints them": wording.** The printed ranks are right: #11 for Khanna and #13 for Meeks equal rankings.tsv `rank_counted` and my own recount. But the ranking's `printed_rank` and `printed_rank_text` columns say "#17" for Khanna and "#12" for Meeks, which looks stale (it predates the Kate Jensen reattribution). **Fix:** "Ranks recomputed from the counted totals in the project's ranking (ties share a rank)". Separately, the ranking's printed_rank column should be refreshed.
5. **Card 8, note "Two lines filed with another employer (METR) are not counted and not shown": wording.** The two lines are Tao Lin's to Crawford for Congress on 2025-09-08 ($3,500 + $2,500, employer METR, filing 1919777). Lin is a card 6–7 giver, not one of card 8's. **Fix:** "Two lines by Tao Lin to Crawford's campaign (Sept. 8, 2025, $6,000), filed with employer METR, are not counted." Other METR lines on these committees (B. West to Meeks, S. Von Arx to Moolenaar) are by people outside the set.
6. **Cards 3 and 4, "Reports filed through Oct. 20, 2026": wording, low.** Navigators Global's Q3 2026 report for Anthropic was posted Oct. 21, 2026 (7b077098). It names none of the bills, so the counts are unchanged. **Fix:** "third-quarter reports (the last posted Oct. 21, 2026)".

## Reattribution rule (as asked)
The rule is applied once, and only where the filing shows it. Khanna's Q2 2025 report (1901934) carries:
- Christian Jensen −$7,000 (trans 13148551, memo "Reattributed … to spouse", employer Dragoneer)
- Kate Jensen +$3,500 P and +$3,500 G (13148552/3, memo "Reattributed from 3/14/2025 from spouse", employer Anthropic), dated 2025-05-14

The original $7,000 primary gift of 3/14/2025 is on 1886959, filed with Dragoneer. Only Kate Jensen's two lines are counted. No other reattribution memo touches an Anthropic line in any of the 20 committees scanned. Jandali's memo ("Refund or reattribution will be made within 60 days") is a notice. No refund or reattribution of his appears through the pre-general report (2036910), and his $7,000 is counted as filed, as card 7 says.

## Scan for uncounted lines naming Anthropic
Receiving committees scanned (all filings on disk, with a fuzzy employer match that also catches "ANTRHOPIC"):
- Mast: C00632257, C00583161, C00583153
- Meeks: C00430991, C00833319, C00377143
- Crawford: C00462374, C00927939, C00570770
- Himes: C00434191, C00494112
- Moolenaar: C00561530, C00938795, C00583526
- Khanna: C00503185
- Scott: C00540302, C00776526, C00827519
- Warren: C00500843

ActBlue and WinRed conduit lines earmarked to these committees came from efile_grep.

Results:
- Every Anthropic-employer contribution line found is counted.
- Lines not counted are only of these kinds: redesignation, JFC-transfer and reattribution memo lines (correctly not double counted); the AnthroPAC lines in item 3; and Tao Lin's METR lines.
- No Anthropic-employer line was found for Warren. Control: the same scan finds the Himes and Khanna earmarks.

Outside the receiving committees: Trenton Bricken gave the NRSC $44,300 directly on 2026-07-09. That is outside card 10's scope (he did not give to Scott), and the card's numbers are unaffected.

## What I could not check
- Card 7: "his next report, public from Dec. 3–4, 2026" is a future filing.
- Card 5: "Crawford: no record of contact" is a negative limited to the saved pages, as the card says.
- Plain-words bill summaries: checked only against bill titles.
- Lobbyists' (LD-203) gifts: outside the cards' stated scope; not audited.
- 2026 LD-2 reports: read from saved LDA JSON (C93, C181, bulk-20261126), because the lake stops at Q4 2025.

audit: complete
