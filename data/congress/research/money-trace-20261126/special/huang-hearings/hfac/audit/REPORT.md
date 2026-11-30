# Audit of hearing set v1 (Mast and Meeks, House Foreign Affairs): independent read

Auditor: inline subagent, 2026-11-30 (UTC). Cards: ../build/cards_text.tsv sha256 d66908e388fb513fb858c74947c264ab207188cfb360657450c8b88361a80d1c (matches the brief);
inputs re-hashed: members.sqlite 728beb34..., rankings.tsv 8a8c0ad3..., jfc_member_shares.tsv 513a654b... (all equal tables/inputs.tsv); all 31 pages in
pages/SOURCES.tsv re-hashed, 0 mismatches.

## Method
- Every gift re-read from its raw FEC line (filings/<committee>/<file>.fec by filing_tran): 21 lines, $57,000 + $53,000. Joint-committee shares re-read from
  the recipients' memo lines; AnthroPAC from its own SB23 lines and the recipients' SA11C lines. Ranks recomputed from rankings.tsv (433 non-candidate House rows).
- Bill sponsors, cosponsor dates and committee votes from BILLSTATUS xml. Anthropic's lobbying counts recounted from the 33 saved LDA filings
  (bills/pages/lda-anthropic-2026-p1/p2.json); 2025 checked in the lake (lake.lda_filings ends 2026-01-20; control: the same query finds Nvidia reports).
- Every quotation searched word for word in the saved page or post and its paragraph read. The Nov. 12 letter was rendered from the PDF and read by eye.
- Givers' gifts to the other leaders from members.sqlite donor_member/donor_gifts; posts recounted with an independent regex over posts_all.tsv (stance not read).
- Control: audit/control_planted_cards_text.tsv has $59,000 for $57,000 on card 1; the auditor's number check reports FAIL 2 on it and FAIL 0 on the real file.

## Result
96 rows in findings.tsv: confirmed 79, wording 14, cannot check 2, wrong 1, not supported 0.

Wrong (1)
- A089 card 8: "The published three-chairmen repository gives Mast $43,000 from 5 people". The repository's v4 (commit 56d2478, Nov. 29 22:20 -0600, pushed)
  now gives $57,000 from 7 people and records the change as a correction (data/money/RECONCILE.tsv). The saved copy pages/repo-employee_gifts.csv is the
  superseded version. Rewrite as an earlier version, or drop; PREP question 3 is moot.

Headlines (the three the session asked about)
- A001 card 1, "the committee questioning Jensen Huang on Dec. 1": holds for Meeks on his own office's words (interview "with the House Foreign Affairs
  Committee's Ranking Member and Chairman"), but "the committee" reads as the committee sitting (a hearing) and as HFAC alone. It is a closed-door
  transcribed interview requested by three chairmen; Meeks did not sign the letters. The kicker "The Huang hearings" (A002) compounds it. Wording.
- A020 card 2, "the 13 days around the May 4 gathering his committee set with tech firms": the numbers hold, but the headline presupposes the gathering
  happened (the record shows an invitation and a staffer's plan; no attendance, not even that it took place), and the window is all gifts after the first.
  The figure's "as invited" and its note are right; the headline should carry them. Wording.
- A072 card 6, "209 days before the first Anthropic employee gave": 209 is right, but without "to either man" the headline is false under the plain
  reading (these same givers gave to Himes, Crawford and Khanna in Aug.-Sept. 2025), and "met ... N days before ... gave" frames a sequence from a CEO's
  informational roundtable to employees' personal gifts that the record does not link. Wording.

Other wording findings
- A034/A053/A012 card 3 and card 1: "the day Anthropic's PAC gave him $2,500" uses the PAC's own report date (June 29); the card's rule "A gift is dated as
  the committee recorded it" would give July 14 (Meeks's committee's receipt). Same basis issue for Mast (PAC July 7; received July 29).
- A013 card 1: the Nov. 12 letter's words are exact against the image, but "or a subpoena will be issued" ends the sentence on written confirmation by
  Nov. 13, not the interview request itself.
- A076 card 6: Mast's Hudson words come from inside a hypothetical he then rejects ("..., so we won that.' We didn't win."); the card ends the quote with
  a period where the source has a comma.
- A079 card 6: Anthropic's own page says both $20 million gifts "cannot be used to influence the election of any candidate"; the card sets the gifts beside
  an ad aimed at Mast's district without that line.
- A008/A051 cards 1, 3, 8: the NRCC $3,000 is the gift less the shares his committees report, not a memo line; card 8 implies memo lines.
- A086 card 7: "Employer Anthropic, as filed" is not literal for Ziegler's and Johnston's lines to Mast (fields swapped).
- A090 card 8: may now say the Nov. 12 words were checked against the scan's image.

Cannot check (2)
- A060 card 4 Nvidia report counts: 2026 Nvidia filings are not saved within reach and the lake ends 2026-01-20; the 2025 portion agrees with the lake
  except one uuid (e76ce48d) the lake lacks. Anthropic's counts were recomputed and are confirmed.
- A087 card 7 Senate Banking "Dec. 3": no saved page in this folder gives the date.

No motive is stated on any card; each carries the motive, vote and lobbying lines; private individuals appear only by name and occupation as filed;
identity is carried by shape, legend and text labels, not colour alone.

audit: complete
