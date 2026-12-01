# hpsci, audit-r6, number reader (read_n)

Pages read: audit-r6/copy_n/hpsci-1..7.html (text, svg text, data- attributes). Checked against the committees' own FEC filings
(fec-efile-bulk: all 113 filings of Crawford for Congress, Crawford Victory Committee, Rural America Counts PAC, Himes for
Congress, BEEPAC, read line by line), AnthroPAC's 8 reports, NVPAC's two filings, BHFS PAC's M2 report, the saved LD-203
reports, the LDA API listings for Anthropic and Nvidia (every report, latest version), the 80 saved Anthropic LD filings,
bill status XML (set pages and the 119th-Congress bulk zips), saved releases, letters (incl. the Nov. 12 letter image),
transcripts and posts_all.tsv.

## Counts by verdict (94 elements)
confirmed 90 · wrong 1 · not supported 2 · wording 1 · cannot check 0 (partial limits below)

## Non-confirmed findings, most serious first

1. BLOCKING, card 1, headline total. Card prints **$75,400**; the filings give **$74,500** (Crawford $45,500 + Himes $29,000,
   11 lines). Cards 2 and 5 print $74,500. Fix: "$74,500".

2. BLOCKING, card 4, headline "all four chip-export bills Crawford cosponsors" and table label "Crawford's chip-export bills:
   the three Heck named, and the GAIN AI Act". Crawford also cosponsors **H.R. 6322, the Stop Stealing our Chips Act** (sponsor
   Kean; Crawford cosponsor April 21, 2026; a BIS whistleblower program for export-control violations), which no lobbying
   report for Anthropic or Nvidia names (by number or title). So "all four" reads as "all of his chip-export bills" and is
   false; Anthropic's reports name four of his five. Fix: headline "Anthropic's lobbying reports name four chip-export bills
   Crawford cosponsors ..."; label "Four of Crawford's chip-export bills: ..."; add "H.R. 6322 (Stop Stealing our Chips Act,
   April 21, 2026)" to the list of his bills no report names. General: H.R. 6322 has no row in bills/member_subject_bills.tsv
   for any member (Crawford, Gottheimer, Krishnamoorthi, Matsui, Harder, Rivet and others hold it in member_bill_roles.tsv), so
   the chip-export classifier missed it everywhere; check every set.

3. BLOCKING, card 4, headline "12 reports in all". By the card's own counting rule (bill or Senate companion by number) the
   count is **10** (4 by Anthropic, 6 by its firms), the figure the table prints two lines below. The 12 adds two reports the
   card itself marks "not counted" (one names S.Amdt. 3505 to S. 2296, an NDAA amendment, not H.R. 5885), and the same headline
   counts Nvidia by number. Fix: "10 reports in all"; keep "(12 with them)" in the note.

## Checked and sound (highlights)
- Card 3's reworded headline holds: the Nov. 12 release names the four bills word for word; Heck's Nov. 22 post names three
  (embed dates it Nov. 22, 2026); reports filed for Anthropic first named AI OVERWATCH April 19, 2026 (Aquia) and Chip Security
  and MATCH July 20, 2026, so all three since July 20; Nvidia's named Chip Security from July 18, 2025 and AI OVERWATCH and
  H.R. 2683 from April 20, 2026; none for Anthropic names H.R. 2683; none for Nvidia names MATCH.
- Card 5: every gift dot, AnthroPAC square (PAC report dates July 7 and Sept. 25), lobbyist mark (BHFS PAC by its own report,
  Jan. 29), act, report marker (10) and November-panel mark sits at its date within one day; running totals end at the
  printed totals. AnthroPAC day counts (8 / 7 members, Rogers twice; 46 / 43 members + 3 committees) recounted from the .fec.
- Lobbyist figures hold on every basis (LD-203 alone, with committee reports, from 2024 where stated); exclusions before
  registration (Rosenstock Feb. 2025, BHFS PAC 2023) and the voided BHFS PAC gift (Sept. 2025) are correct.
- No line naming Anthropic in the five committees' filings is left uncounted or undisclosed (AnthroPAC lines, METR lines and
  the Bills redesignation memo lines are all disclosed); no Nvidia employer line in any of the 113 filings.
- All quotations word for word, cuts marked. Dec. 1 always an interview; no street address printed.

## What I could not check (limits)
- ActBlue and WinRed reports for 2026 (74 GB) were not re-scanned for Nvidia-employer earmarks; 2025 conduit lines in the
  lake (fec_itcont_2026) show none (control: Bills/Anthropic found). The committees' own itemised earmark lines show none.
- Totals of the 10 other committee members on card 1 checked against rankings.tsv only, not re-derived from filings.
- Platform-vs-committee employer differences: none found for the 2025 gift visible in both; 2026 platform lines not checked.

ready to post: no (3 blocking)
audit: complete
