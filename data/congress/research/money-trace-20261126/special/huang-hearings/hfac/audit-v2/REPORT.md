# Audit v2: House Foreign Affairs card set (Mast, Meeks), version 2

Auditor: independent re-read (did not build the set or do the v1 audit). Date: 2026-11-29/30.
Read: build/hfac-1..8.png and .html, build/cards_text.tsv (sha256 4a7a2b81c74ca799..., matches the brief), build-v1/cards_text.tsv,
audit/findings.tsv and audit/dispositions.tsv (17 rows), tables/, pages/ (with SOURCES.tsv), the FEC filings under money-trace filings/,
members.sqlite (read only), rulings.tsv R199 (the latest ruling; none later).

Method: every sentence that differs between v1 and v2 was diffed and read against its source; each of the 17 dispositions was judged
against the v2 cards; dates were judged under R199 (PAC gifts dated by the PAC's own sending report, individuals' by the receiving
committee's report); a fresh fairness read of all 8 headlines; a whole-card look at each PNG. The Nov. 12 letter was re-rendered and its
quoted passages read by eye. Checks of distinctiveness used members.sqlite (gifts_card, anthropac_two_sides).

## Counts (findings.tsv, 33 rows)
- confirmed 29
- wording 4
- wrong 0, not supported 0, cannot check 0

Dispositions: 16 of 17 hold as stated in v2; A086 holds for the footer but leaves the card 7 column head (V14).

## Not confirmed
- V14 (card 7, card 8; disposition A086): the column head "Giver, occupation as filed" still prints Scott Johnston's
  "MEMBER OF TECHNICAL STAFF", which his filings put in the employer field (occupation "ANTHROPIC"); same for card 8 "Names and occupations as
  filed". Suggest "job title as filed" or mark the swapped lines.
- V24 (card 2 headline): no attendance or motive implied, but "his committee had invited" (past perfect) reads as the invitation preceding the
  gifts; Axios dates only its own report (May 1), and two gifts ($7,000) are dated April 29. Suggest "his committee's invitation, reported by
  Axios on May 1, set a May 4 gathering with tech firms". The concentration itself is distinctive: of 33 members with Anthropic-employee gifts
  dated in those 13 days, Mast's $52,000 is the largest (next $29,000).
- V25 (card 3 headline): holds under R199 and is stated as dates, but June 29, 2026 is AnthroPAC's first reported sending date and it reported
  seven members that day (Barrett, Huizenga, Meeks, Moore, Murray, Obernolte, Yakym); Yakym also has $25,000 of employee gifts dated the same
  day. The headline reads as a coincidence particular to Meeks; one line in the note would close it.
- V26 (card 3): "A record shows dates, not a motive." prints twice (box and footer).

## Questions the brief named
- Card 1 headline and box: hold (letter image; Meeks's office's own words; subpoena clause now tied to the Nov. 13 confirmation as in the letter).
- R199 dates: AnthroPAC SB23 June 29 (Meeks) and July 7 (Mast), receipts July 14 and July 29: confirmed in the filings. Card 3's headline holds.
- Card 2 headline: dates as dates and the gathering as invited (V06, V24).
- Card 6: March 11, 2025 as a date; "to either man" true (Mast Oct. 6, Meeks Oct. 10, 2025); Hudson quote exact and in context; Anthropic's
  restriction line exact.
- NRCC $3,000 wording, the Banking notice (Thursday, Dec. 3, 2026; witness Huang; sha256 matches) and the dropped Nvidia counts: confirmed.
- "hearing" is never used of Dec. 1 (7 uses found, all of other events or Meeks's call; control: the search sees them).
- "After" framing: none remains. 98.97% of the $7.51 million in Anthropic-employee gifts is dated after June 25, 2025; no card presents a
  before/after sequence as distinctive (v1's "209 days before" and "Before the 13 days" are gone). Card 5's "came before any Anthropic employee
  gave to either man" is true and works in the members' favour.
- Changes without a disposition row: "three export-control bills" became "three bills" (card 1) and the footer source line was shortened;
  both are wording only and true (V20, V21). No number or quotation changed without a disposition.

PNGs: all eight legible, none over 3,300 px (max 3,297, card 5); card 2's two PAC markers merge into one block between their labels (V33).

audit: complete
