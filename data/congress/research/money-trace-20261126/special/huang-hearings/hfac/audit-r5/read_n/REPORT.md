# hfac, round audit-r5: independent number-and-quotation read (reader n)

Cards read: audit-r5/copy_n/hfac-1..9.html (text, svg text, data- attributes). Checked against the committees' own FEC filings
(filings/<id>/*.fec for Mast for Congress, Mast Victory Committee, Valor PAC, Friends for Gregory Meeks, Meeks Victory, Build
America PAC; AnthroPAC; NRCC 2000696), ActBlue and WinRed reports Jan. 2025-Oct. 14, 2026 (18 files, streamed from
fec-efile-bulk), 48-hour notices of the six committees, the LD-203 and LD-1/LD-2 JSON saved under lobbyists-both-20261130/raw,
the bill status XMLs (House and Senate), and the saved pages in hfac/pages. Sums, counts, ranks, windows and figure positions
recomputed by script.

## Counts by verdict (107 rows)
confirmed 98 · wrong 6 · not supported 1 · wording 2 · cannot check 0

## Non-confirmed findings, most serious first

1. BLOCKING, card 5, Meeks Nvidia total printed "$16,423.31". The card's own BGR row and its own bar give $14,623.31
   (segments 13,650 + 973.31). Transposed digits. Fix with item 2 ($13,650 if the BGR item goes).

2. BLOCKING, card 5, Meeks BGR row "and the firm's PAC ($973.31)" (and figure segment meeks-n-firmpac). The $973.31 is on
   BGR Government Affairs' own organization LD-203 (uuid 92ab9d22, contributor "SELF", "pacs": []), dated 2026-03-26. It
   is not from a PAC. It is on none of Meeks's reports. Meeks's campaign instead reports paying BGR PAC $973.00 on June 30,
   2026 for "Catering & Venue Rental" (filings/C00430991/1994519.fec line 172, SB17). That looks like an event cost that was
   repaid. The card's own rule counts lobbyists and firm PACs only. Fix: drop it from the totals. Meeks Nvidia side becomes
   $13,650 (13 lobbyists, 17 gifts), or $13,150 by the lobbyists' own reports. If kept at all, show it as a separate
   disclosed line: "the firm itself reports $973.31 in kind; Meeks's campaign paid BGR PAC $973 for catering and venue on
   June 30, 2026".

3. BLOCKING, card 5 headline "gave Mast and Meeks over $14,000 each". It is false under bases the card itself prints:
   - Mast, by the lobbyists' own reports alone: $13,625.
   - Mast, by their own reports without the gift in doubt: $12,625.
   - Meeks, once item 2 is fixed: $13,650 (all sources) and $13,150 (own reports).
   It holds only for Mast on all sources ($15,125, or $14,125 without the gift in doubt).
   Fix: give the figures ("gave Mast $15,125 and Meeks $13,650 ...", with the narrower bases in the body), or use a floor that
   holds under every basis: "over $12,500 each".

4. BLOCKING (follows from 2), card 5 "By the lobbyists' own reports alone: ... Meeks $14,123.31". Without the firm's own
   $973.31 it is $13,150. The Meeks BGR row total ($14,623.31) becomes $13,650.

5. BLOCKING (mild), card 5 "Date in doubt". The paragraph says Mast's campaign lists Keelen's $1,000 on Aug. 4, 2025 "and
   none from him on the later date". That is true, but the same report lists $1,000 from Jennifer Keelen, same Apollo Beach
   address, employer KEELEN COMM, on Dec. 31, 2025: the exact date of Matthew Keelen's LD-203 item (Mast for Congress
   1932456 line 1738; Aug. 4 line is 1920222 line 1209). As written, the card implies that a named person's report may be
   misdated. The record shows the doubt is about whose name the committee used. Fix: add "; on Dec. 31, 2025 it lists
   $1,000 from Jennifer Keelen at the same address", and call it "gift in doubt". The without-it figures ($14,125; $12,625)
   are correct.

6. POLISH, card 9 "all 39 counted gifts re-read". 39 is right as built (19 + 18 + 2). It becomes 38 if the BGR item is
   dropped.

7. POLISH, card 5. After the card's window, BHFS-E PC PAC (Brownstein, registered for Nvidia) gave Friends for Gregory Meeks
   $1,000 on Oct. 26, 2026 (48-hour notice 2042448). It is outside the stated window (committee reports through Oct. 14),
   so it is not an error. Worth one clause if the headline is rewritten, since it adds Brownstein to Meeks's Nvidia side.

## Everything else checked and confirmed
- Card 1: $110,000. Mast $57,000 (7 people, 10 gifts, Oct. 6, 2025-May 11, 2026, #10). Meeks $53,000 (7, 11, Oct. 10,
  2025-June 29, 2026, #13). Where it ended up ($49,000 / $5,000 / NRCC $3,000; $38,500 / $14,500). AnthroPAC dates (June 29;
  July 7) from AnthroPAC's own SB23 lines. The four occupation-field lines ($14,000). Letter quotes and the 8-K dates.
- Nvidia employer gifts: none in any of the 55 reports of the six committees. None in 18 ActBlue/WinRed reports. Control:
  the conduit scan found the Anthropic earmarks to Meeks. NVPAC: Form 1 Aug. 27, 2026; its Q3 report has only fees.
- Anthropic lines in the six committees' reports: all are counted or are memo transfers or net-zero redesignations. None is
  missing. None in the 48-hour notices.
- Card 2: $52,000 in 13 days. Next House member Adam Smith at $29,000, which is not "over". Footnote "20 had such gifts"
  recounted from members.sqlite gifts_card with rankings.tsv chamber and candidate flags: 20 House non-candidates (Wiener,
  a candidate, excluded). Every dot, PAC square and landmark sits within 1 day of its date. Dots sum to $57,000 and
  $53,000.
- Card 3: all 13 rows. "9 of the 13". "Ziegler 6 of eight".
- Card 4: all rows. AnthroPAC's 13 gifts of June 29 and that date as its first. The NRCC memo. SIA, ITI and TechNet PAC
  figures from the PACs' own Schedule B. Member lists.
- Card 5 (apart from the above): Mast $15,125. Brownstein row (14 lobbyists, 3 named at $1,500, PAC $4,500, $11,125). BGR
  Munson $3,000. Vogel $1,000. Registration dates (Brownstein July 15, 2025; Vogel Aug. 5, 2025; BGR Aug. 14, 2025; Thorn
  Run Dec. 1, 2025; Navigators Feb. 11, 2026). Thorn Run $1,500 to Meeks. Mast $0 on Anthropic's side. "3 of the 31".
  Every counted lobbyist item re-read on its LD-203 or the committee line.
- Card 6: every report count, recounted from the LD-2 texts. Votes and dates. Senate versions. Roles. The Axios quotation.
- Card 7: quotations verbatim, with cuts marked. The Axios trip facts. PFA $40 million. Ad zips (38, 27 wholly), spend
  range and dates. TV spots and dollars from the FCC files.
- Card 8: seven quotations verbatim, with dates and venues. Post counts.
- Card 9: method lines.
- No street address. The Dec. 1 event is never called a hearing.

## What I could not check
- That every one of the 433 ranks rests on complete ledgers. I re-sorted rankings.tsv and recomputed the 13-day window from
  members.sqlite gifts_card, not from every member's filings.
- Senate companion pairing beyond matching short titles in the Senate status files.

ready to post: no (5 blocking)
audit: complete
