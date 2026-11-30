# Reader N: banking set (Scott, chair; Warren, ranking member), round audit-r2

Read: copy_n/banking-1..9.html (visible text, svg text and mark positions, bar widths). Checked against primary records:
FEC filing 2026545 (Tim Scott Victory Fund), all 22 reports of each member's committees, all 10 NRSC reports of 2026 (and the
12 of 2025 as a control on the card 4 headline), AnthroPAC's 7 reports, govinfo bill status files, LD-2 JSON (2026) and
lake.lda_filings (2025), the saved letters, transcript, Axios copy, committee notice, GOP leadership release and posts_all.tsv.
Sums, shares, counts of people, ranks and figure dates recomputed by script.

## Counts by verdict (findings.tsv, 141 rows)
confirmed 132; wrong 3; wording 4; cannot check 2; not supported 0.

## Non-confirmed findings, most serious first
1. WRONG, card 3 headline: "Anthropic employees gave 24.2% of his joint committee's itemised gifts that quarter".
   Source: 75,000 / 335,494.52 = 22.36% (filing 2026545, line 11(a)(i); tables/fund_q3.tsv 0.223551). The card's own bar is drawn at 22.36%.
   Fix: "22.4%".
2. WRONG, card 3 body: "The 9 Anthropic employees gave 24.2% of it". Same source. Fix: "22.4%".
3. WRONG, card 1 Scott line: "#16 of 100 senators". rankings.tsv rank_counted = 19 ("#19 of all 100 senators");
   senate_counted.tsv puts Budd 16, Lujan 17, Van Hollen 18, Scott 19. Fix: "#19 of 100 senators".
4. WORDING, card 5 S. 3150 report count: Aquia Group's Q4 2025 LD-2 for Anthropic (lake.lda_filings 7d16065c, posted
   2026-01-20) lists "Export Controls GAIN AI Act" with no bill number. Counted by number the card's 2 (1 own, 1 firm) holds;
   counted by title it is 3 (1 own, 2 firm) and 11 reports in all. Fix: say that a report counts when it names the bill by number,
   or count this report.
5. WORDING, card 2 legend: the square is "cosponsors a bill Anthropic's reports name (or its House version)", but Warren's
   cosponsorship of S. 1748 (KOSA, Dec. 9, 2025; named in Anthropic's Oct. 20, 2026 report) is not drawn. Fix: add the square or
   say "a Banking bill Anthropic's reports name".
6. WORDING, card 3: "$141,440 ... the only money the fund sent on that quarter". The two SB22 lines were the fund's only transfers,
   but it also paid out $53,597.27 in operating costs (SB21B). Fix: "the only transfer the fund made that quarter".
7. WORDING (disclosure), card 4/9: the NRSC's 2026 reports also carry three disbursements to payee ANTHROPIC for subscriptions
   (2026-04-03 $128.41 and 2026-04-30 $21.20 in 1977833; 2026-05-06 $42.40 in 1986046). These are not gifts and are not material.
   Optional fix: a line on the sources card. No other line naming Anthropic in the Scott committees, the Warren committees
   or the NRSC is missing from the cards (no refunds, reattributions or redesignations found).

## Could not check
- Card 4: "it funds the party's Senate races, not his own campaign" is a description with no primary record.
- Footer build metadata ("Built Nov. 29, 2026 ... v4").
- WinRed's own reports (C00694323) were not on disk. The earmarks were read from the receiving committees' memo fields only.
- The June 11 speaker is identified by context only, as the card says. The transcript has no speaker labels.

## Rules
No breach found. AnthroPAC is dated by its sending date (Aug. 6) and individuals by the receiving committee's date. The companion
rule is applied (see 4 above). The cards do not mention Dec. 1, and Dec. 3 is called an open hearing, as the notice says. No street
address is printed.

Working files left in this folder: _nrsc_scan.jsonl and _nrsc_keep.json, rows of the NRSC scan with individuals' address
fields removed. The delete guard blocked their removal; they can be ignored.

audit: complete
