# hfac, reader N, round audit-r6 (number and quotation read)

Pages read: audit-r6/copy_n/hfac-1.html to hfac-9.html (text, svg text, data- attributes). Every figure re-derived from the primary records: the FEC e-files of the six committees (Mast for Congress, Mast Victory Committee, Valor PAC, Friends for Gregory Meeks, Meeks Victory, Build America PAC) read whole from the bulk e-file archive, including every 48-hour notice; all 18 ActBlue and WinRed reports from Jan. 2025 to Oct. 14, 2026, scanned in full for lines earmarked to those six (results in read_n/conduit/); AnthroPAC's, NVPAC's, SIA PAC's, ITI PAC's, TechNet PAC's, BHFS-E PAC's and the NRCC's own reports; the 16 committees of the other six leaders (name scan for card 3); LDA filings in lobbyists-both raw/ (LD-2 lists of lobbyists and bills, RR registrations, LD-203s); bill status XML; saved pages for every quotation.

## Counts by verdict
- confirmed: 113
- wrong: 3 (all BLOCKING)
- wording: 1 (POLISH)
- not supported: 0
- cannot check: 0 rows (limits below)

## Non-confirmed findings, most serious first

1. BLOCKING, card 1 headline. Printed: "gave $101,000 to the committees of the two House Foreign Affairs leaders". The record: Mast $57,000 + Meeks $53,000 = $110,000 (both panels on the same card print those two figures). Fix: "$110,000".

2. BLOCKING, card 3 headline. Printed: "9 of the 13 givers also gave to leaders of the other committees Huang faces". The record: 8 of 13. Listed from the filings: Ziegler (Crawford, Moolenaar, Khanna, Scott), Lofgren (Crawford, Moolenaar, Khanna, Scott), Tao Lin (Moolenaar, Khanna, Scott), Bills (Himes, Khanna), Lucy (Himes), Bricken (Moolenaar), Johnston (Scott), Markov (Scott) = 8. No gift found under the names of Gupta, Nordby, Lee, Denison or Jones in any report of the 16 committees of Crawford, Himes, Moolenaar, Khanna, Tim Scott or Warren. The card's own table has 8 filled rows and 5 dashes. Fix: "8 of the 13 givers ...".

3. BLOCKING, card 5, Meeks row "BGR Government Affairs · for Nvidia, 13 lobbyists (none named for Nvidia); Dec. 2025–June 2026". Printed: $16,350. The record: $13,650 (17 lines from 13 people on Meeks's reports 1939817, 1964600, 1986530, 1994519: Turner $500 + $1,000, Seiden $1,000 + $500, Bailey $1,000, Tavlarides $2,900, Farmer $500, Brown $500, Strupp $500, Mantz $1,000 + $500 + $500, Andres $1,000, Mitchell $250, Terry $500, Lewin $1,000, Brim $500). $13,650 plus the Brownstein PAC's $1,000 gives the card's own box figure of $14,650, and the figure's bar carries data-usd 13650; the printed $16,350 cannot be reconciled with the box. Fix: "$13,650".

4. POLISH, card 3, Tao Lin row, "Also gave to". The footnote says a person is "one name as filed, matched by name across the committees' filings". By that rule LIN, TAO (the same city as filed) also gave Crawford $6,000 on Sept. 8, 2025 (Crawford for Congress file 1919777, $3,500 + $2,500), but on that filing the employer is METR. The row leaves Crawford out, so the table in fact counts only gifts filed with Anthropic, which the footnote does not say. Fix: add "(gifts filed with Anthropic)" to the column note, or add Crawford with "(employer METR on that filing)". The headline count does not change: Lin is already counted.

Everything else checked holds against the primary records: all 21 gifts (dates, names, amounts, the four occupation-field lines), where the money ended up (each share from the recipients' memo lines and the NRCC's own memo), both ranks on the counted basis, the 13-day window (Smith's $29,000 re-read in his own filings), every figure mark (gift dots, PAC squares and all 14 landmarks sit within 0 to 1 day of their dates; the dots sum to $57,000 and $53,000), AnthroPAC's 13 gifts on June 29 and that no earlier gift exists, Nvidia's side (no Nvidia-employer line in any report, notice or conduit line; NVPAC's one report shows no gifts; SIA, ITI and TechNet as printed), every lobbyist row other than item 3 (each counted line re-read on the committees' reports, each PAC gift dated by the PAC's own report, registrations and "named" status read from the LDA filings, the headline over $12,500 on every basis: $14,125 or $12,625 for Mast, $14,650 or $13,150 for Meeks), all bill counts (Nvidia's 11 on H.R. 3447 counts each amended report in place of its original: 13 filings, 11 reports), the votes and dates, the ad figures (38 zip codes, 27 wholly in FL-21, by my own pass over the Census file; 6 spots ordered for $7,325 and 5 invoiced for $5,725), and all 19 quotations word for word (cuts marked).

Markov's two employers (card 3 footnote) were re-derived from both filings: Meeks's campaign lists "Anthropic PBC" / "Technical Staff" (1939817 lines 30 and 32), and ActBlue's report 1953256 (SA11AI_751257465, earmarked for C00430991) lists OPENAI / MEMBER OF TECHNICAL STAFF, $7,000 on Oct. 25, 2025. The rule is applied the same way to both companies; no Nvidia line exists to apply it to. ActBlue and WinRed carry 6 Anthropic lines for these committees, and all 6 are counted gifts.

## What I could not check, or checked only against the project's own tables
- The House-wide comparisons (card 1 ranks; card 2: "20 had such gifts", no one else over $29,000) rest on rankings.tsv and the members.sqlite gifts_card ledger. I recomputed the sort and the window from those tables and re-read Smith's lines at source, but I did not rescan all 433 members' filings.
- Card 6's statement that Nvidia's counts come from "a second, separate reading" is a description of process, which I cannot observe.
- The github.com repository link was not fetched.

ready to post: no (3 blocking)
audit: complete
