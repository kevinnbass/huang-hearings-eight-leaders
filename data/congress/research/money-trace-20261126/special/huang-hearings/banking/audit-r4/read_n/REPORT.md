# Number reader, set banking, round audit-r4 (copy_n pages banking-1..9)

Counts by verdict (findings.tsv, 129 rows): confirmed 126, wrong 3, not supported 0, cannot check 0, wording 0.
The 3 wrong rows are 2 distinct defects (one appears on two cards).

## Non-confirmed findings, most serious first

1. BLOCKING. Card 4 headline: "Three of the nine gave the NRSC, which Scott chairs, $181,600 of their own".
   The NRSC's own 2026 reports show Ziegler $44,300 (Feb. 5), Lofgren $18,300 (Feb. 17) and $26,000 (Feb. 18), Markov $15,000 (Apr. 28) and $15,000 through WinRed (Aug. 20). That is $118,600, and the card's own body line says $118,600.
   Sources: filings/C00027466/1955499.fec, 1977833.fec, 2014360.fec.
   Fix: "$181,600" -> "$118,600".

2. BLOCKING. Card 1, Nvidia's side: "Warren $790.50 (five people, 57 gifts: $54 on her campaign's reports, $655.50 through ActBlue ...)".
   The two parts printed sum to $709.50. Her campaign's reports (1994840, 2048590) give $54.00 in 9 gifts, and ActBlue's earmarks give $655.50 in 48 (1909062 and 2038132 re-read from the archive; the rest from the measurement table). Card 7 prints $709.50, so cards 1 and 7 disagree.
   Fix: on card 1, "$790.50" -> "$709.50". Card 7 is correct.

No POLISH items.

## Confirmed highlights (all recomputed by script from the filings)
- Victory Fund Q3 (2026545): 9 Anthropic lines, $75,000. 7 came through WinRed and 2 were direct. Five are dated July 13.
- The fund's itemized total is $335,494.52 in 53 gifts. The nine's share is 22.4%, and 38 other people gave the rest.
- The fund's only transfer was 2 lines to the NRSC on Aug. 28: $107,015 + $34,425 = $141,440. The fund held $236,724.57 on Sept. 30.
- The NRSC's August report has 13 memo lines naming 9 other people and none of the nine. The memo amounts are gross attributions ($166,400 against $141,440 transferred).
- Gifts reaching the NRSC through other joint committees: 17 memo lines from 5 of the nine through 9 committees, $292,486.63. Another 14 Anthropic lines name other people (12 memo, 2 direct).
- Nvidia: Scott $82.95 (WinRed 2026143, 2038450, read directly). NRSC $226.82 (one person, 4 gifts). NVPAC Form 1 dated Aug. 27, 2026, and its Q3 report shows no gifts.
- Lake 2020-2024: Warren $6,560 and Scott $50 from people listing Nvidia; $0 from people listing Anthropic.
- Rank: #19 of 100 serving senators (El-Sayed, a candidate, excluded). 62 senators received some and 38 none.
- Lobbying counts on card 5 recounted from the LDA JSON: Anthropic 8/5/5/2/1 with the own/firm splits, Nvidia 6/8/0/1/0, Nvidia S.3519 5. The Nvidia set is 24 latest-version reports.
- Bill status: cosponsor dates, House committee votes (42-2, 42-0, 36-8), H.R. 2683 passed 369-22 on Jan. 12, and no Senate action beyond referral.
- Every quotation is verbatim against its saved letter, transcript (with the ellipsis), Axios rendering or post. Post counts are 2/79 and 5/178. 8-K dates are Nov. 11 and Nov. 22.
- Figure marks on card 2 sit within 1 day of their dates. Gift dots: 9 over July 13 to Aug. 10.
- No street addresses appear on the cards. Dec. 1 is never called a hearing. Dec. 3 is an open session.
- Scan for uncounted Anthropic lines: Scott's 22 reports, Warren's 22, AnthroPAC's 7 and the in-force ActBlue/WinRed earmarks to their committees hold no Anthropic line beyond the 9 counted.

## Not fully checked
- ActBlue earmarks to Warren: 2 of the 12 in-force ActBlue reports were re-read from the raw archive (1909062, 2038132), and both match the measurement table. The rest rely on the measurement's per-line table and its raw extracts, which I scanned for Anthropic hits.
- H.R. 7688 (DPA Modernization Act), named in Anthropic's reports: I did not check whether a Senate version exists in Banking. Nothing saved shows one.
- FEC reports filed after Oct. 22, 2026 are not on disk.

ready to post: no (2 blocking)
audit: complete
