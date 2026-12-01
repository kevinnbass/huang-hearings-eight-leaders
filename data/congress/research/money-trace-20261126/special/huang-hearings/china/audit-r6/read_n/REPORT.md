# China set (Moolenaar, Khanna): independent number-and-quotation read, round 6 (read_n)

Pages read: audit-r6/copy_n/china-1.html to china-10.html (text, SVG text and data- attributes). Every figure was re-derived from the primary
records: the two campaigns' FEC reports in force (Khanna 1886959, 1901934, 1920491, 1940216, 1964721, 1978561, 2016366 [amends 1995069],
2025567, 2036910; Moolenaar 1920520, 1993939, 2039153 and the rest), all 48-hour notices, Moolenaar Victory Fund and TULIP PAC reports, every
ActBlue report version in force for Jan. 2025 to Oct. 14, 2026 (12 files, lines naming C00503185) and every WinRed version in force (6 files,
lines naming Moolenaar's committees), the FEC bulk file of Nov. 22, 2026, the lake (2019-24), the LDA raw JSON for Anthropic's and Nvidia's
LD-2s, the LD-203 raw reports, bill status XMLs, the hearing transcript, the letters, releases and posts_all.tsv.

## Counts by verdict (findings.tsv, 98 rows)
confirmed 89 · wrong 4 · wording 2 · cannot check 3 · not supported 0

## Non-confirmed findings, most serious first

1. BLOCKING, card 2, totals row: Khanna column prints **$58,500**; the column's own cells and the filings sum to **$55,800** (cards 1 and 3
   print $55,800). Fix: "16 people | $31,750 | $55,800".

2. BLOCKING, card 10, lobbyists paragraph: "lobbyists and firm PACs at Nvidia's firms gave **$65,130**". The v2 rows (by_member.tsv
   nvidia_total_usd summed over the eight; counted rows of gifts.tsv) give **$63,150** on the committees-included basis; $37,150 (own reports)
   and $6,625 (named) are right. No basis yields $65,130. Fix: "$63,150 ($37,150 in the lobbyists' own reports alone)".

3. BLOCKING, card 3 (body) and card 10 (money paragraph): the either-filing disclosure is incomplete. Card 3 says "Two gifts list Nvidia on one
   filing only" (Pritchard $500 of Sept. 11, 2024; Qadri $250 of July 16, 2026); card 10 says "two here, both Nvidia's". There is a third,
   counted in the $22,760: **Cynthia Countouris, $20, April 22, 2025** — Khanna's Q2 2025 report (file 1901934, line 347, tran 13020811):
   employer "Nvidia", occupation "Tech", memo "Earmarked Contribution: See Below"; ActBlue's report for Jan.-June 2025 (file 1909062,
   SA11AI_708108520, same date and amount, aggregate $270): employer "NOT EMPLOYED". The two 2025-26 cases total $270, which matches the
   other set's figure. My scan of all 74 Nvidia-side gifts against ActBlue found no other difference (Qadri's $250: Khanna's report Nvidia,
   ActBlue amended M8 file 2034267 SEELOZ — card is right). On Anthropic's side no gift differs (ActBlue lines for Hubinger, Leike, Saunders,
   Ziegler and WinRed lines for Ziegler, Burns, Huang all give Anthropic), so the rule is applied the same way to both companies; only the
   count and list are wrong. Fix card 3: "Three gifts list Nvidia on one filing only and count (card 10): $500 of Sept. 11, 2024 (ActBlue:
   UCI & Nvidia; Khanna's report: UC Irvine), Cynthia Countouris's $20 of April 22, 2025 (Khanna's report: Nvidia; ActBlue: not employed) and
   Qadri's $250 of July 16, 2026 (Khanna's report: Nvidia; ActBlue: Seeloz)." Fix card 10: "three here, all Nvidia's".

4. BLOCKING (minor, wording), card 3: "$1,191 in 30 gifts from 12 more people that only ActBlue ... itemises". $1,191 and 30 are right, but
   11 of the 30 gifts ($305: McCaffrey $130 in 8, Alvarez $150 in 2, Hagog $25 in 1) are from three of the 9 people on the campaign's reports;
   the 12 new people gave $886 in 19. As written the sentence assigns all $1,191 to the 12. Fix: "$1,191 in 30 gifts that only ActBlue, which
   passed them on, itemises (19 of them from 12 people not on his reports)".

5. POLISH, card 10: "it is counted, and his next report, due Dec. 3, 2026, may change it" — "his" reads as Jandali's. Fix: "Khanna's next report".

## Could not check
- Bill roles dated after June 18, 2026 on card 6's lists (H.R. 4640, 9323, 9546, 9985, 10044, 10538, 11048, H.Res. 1471, Moolenaar on H.R. 3562):
  the lake's cosponsor table ends June 18, 2026 and no status file for them is saved in pages/. Senate twins of those bills were not checked
  against Anthropic's reports (House numbers were: none appears).
- "Khanna has none [joint fundraising committee] in the record" (card 10) and "4 lines on the committees' reports that match a lobbyist's name
  only" (card 10): no row-level primary located in what I read.
- ActBlue counterparts of 2019-24 committee lines for Nvidia givers beyond those in the lake (e.g., Vaidya's earmarked $100 of Feb. 25, 2022),
  so further 2019-24 either-filing differences cannot be excluded; the 2025-26 window was checked in full.
- The claim that the shared code reproduces every Anthropic figure (card 10, method): code not re-run; the figures themselves were re-derived.

Everything else holds: totals, people, gifts, dates and ranks (#51, #11 of 433), the Kate Jensen reattribution and Jandali memo, every Nvidia
figure on cards 1-4 (22 people, 74 gifts, $18,069 / $1,191 / $3,500, median $25 with 42 of 74 at or below, Qadri $6,250 in 6, Jahshan $5,000,
22 of 22 in California, 12 of 13 Anthropic givers), 2019-24 ($8,250, 7 people), NVPAC, trade PACs, lobbyist figures for the pair on every basis
column ($2,875 / $2,625 named / $0; unchanged with LD-203s alone; in-doubt $0), all LD-2 counts on cards 5-6 (Anthropic 8/5/5/0, 2, 1; Nvidia
6/11/0/5, 1, 0; 10 reports), bill roles and dates, every quotation and its cuts, the post counts, the timeline marks (all 43 within 3 days of
their dates; gift marks sum to $31,750 and $55,800), and the Dec. 1 line on card 10 against both saved letters. Dec. 1 is never called a
hearing; no street address appears.

ready to post: no (5 blocking)
audit: complete
