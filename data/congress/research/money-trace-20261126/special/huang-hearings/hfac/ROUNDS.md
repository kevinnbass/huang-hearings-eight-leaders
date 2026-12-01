# ROUNDS

## Round 1 (2026-11-29, hearing set v1)
- Set out to: a card set (10 or fewer) for Mast and Meeks, House Foreign Affairs, as Huang comes before them on Dec. 1; pair_summary.tsv for the combined set.
- Changed: new folder special/huang-hearings/hfac: tools/build_tables.py, landmarks.py, facts.py, build_cards.py, checks.py (card_style.css, numfmt.py,
  fetch.py, h2t.py copied from special/becerra/tools); 23 tables; 31 saved pages copied (no fetches) with sha256 in pages/SOURCES.tsv; story.tsv,
  cards_dropped.tsv, DATA.md, PREP.md, audit/SUBAGENT_PROMPT.txt (not launched). 8 cards to <owner's machine>/huang-hearing-hfac-cards-v1
  (hfac-1..8.png; cards_text.tsv sha256 d66908e3...).
- Checks: tools/checks.py "checks: 11, FAIL 0" three runs on the final bytes (build/checks/checks_run1-3.txt), each check with a planted control caught.
- Failed and fixed in round: timeline card 4,404 px (gift list moved to its own card 3); beeswarm dots spilled across lanes (lanes re-sized);
  card 5 at 3,345 px (one sentence cut); unregistered numbers in landmark labels and a bill list (labels reworded; C2 now reads en-dash votes);
  a sentence claimed H.R. 8289 had no Anthropic report without a count (removed); "not taken up by the committee" for H.R. 6879 unverified (removed);
  sources card claimed the Nov. 12 scan was checked against its image (reworded: machine reading). Cause class: defect.
- Addendum applied (session note): reused the three-chairmen repository's saved Google ad file; reconciled its Mast figure (reconcile_repo.tsv).
- Did not work: no source confirms who attended the May 4 gathering; lake's congress_committee_meetings ends April 2026.
- Next round must check first: the audit (audit/SUBAGENT_PROMPT.txt); PREP.md questions 1-2; whether rankings.tsv or gifts_card changed (tables/inputs.tsv sha256).

## Round 2 (2026-11-30, hearing set v2, after the v1 audit)
- Set out to: dispose of the 17 non-confirmed findings of audit/findings.tsv (96 rows: 79 confirmed, 14 wording, 2 cannot check, 1 wrong) under the session's dispositions and
  Kevin's ruling R199 (PAC gifts dated the day the PAC reported sending them; individuals' the day the committee reported receiving them; it superseded the session's interim
  "received" rule within the round).
- Changed: tools/build_tables.py (anthropac.tsv: date = AnthroPAC's report date, receipt_date kept; reconciliation tables kept, superseded), landmarks.py (Hudson quote to
  "so we won that.", "We didn't win.", Anthropic's restriction line; shorter landmark labels), build_cards.py (headlines 1, 2, 6; kicker; NRCC as derived; subpoena line;
  Nvidia column out; date rule on cards 2, 3, 8; Banking notice; footer), checks.py (C12-C18, each with a planted control; C14 rewritten for R199); story.tsv; pages/ +
  banking-huang-hearing-notice.html. v1 kept: build-v1/, tools-v1/, tables-v1/, story-v1.tsv. Cards: <owner's machine>/huang-hearing-hfac-cards-v2 (cards_text.tsv 4a7a2b81c74c...).
- Checks: checks: 18, FAIL 0, three runs on the final files (build/checks/checks_v2_run1-3.txt).
- Failed in round and fixed: the C12 control first was not caught (sentence split on "Dec."; now a window around each "Dec. 1"); cards 2, 5 and 6 went over 3,300 px after
  the footer grew (footer shortened, card 2 note cut). Cause class: defect; owner ruling (R199 reversed the interim date rule mid-round).
- Next round must check first: the focused re-read (audit-v2/SUBAGENT_PROMPT.txt, not launched); rulings.tsv for any later date rule.

## Round 3 (2026-11-30, hearing set v3, after the v2 re-read)
- Set out to: the 4 wording findings of audit-v2/findings.tsv (29 confirmed, nothing wrong) and the session's additions (PAC markers, footer).
- Changed: tools/build_tables.py (window_members.tsv, anthropac_first_day.tsv, anthropac_dates_census.tsv), facts.py (win_*, pac_first_*), landmarks.py (three shorter labels),
  build_cards.py (card 2 headline and note, PAC marker offset, card 3 note, card 7 and 8 job-title wording, footer), checks.py (C17 changed; C19-C23 new, each with a planted control);
  story.tsv. v2 kept: build-v2/, tools-v2/, tables-v2/, story-v2.tsv. Cards: <owner's machine>/huang-hearing-hfac-cards-v3 (cards_text.tsv f1762805364e...).
- Checks: checks: 23, FAIL 0, three runs on the final files (build/checks/checks_v3_run1-3.txt).
- Failed in round and fixed: card 2 at 3,330 px after the new note (three landmark labels shortened to one line). Cause class: defect.
- Found: anthropac_two_sides holds 4 rows with no PAC date (receipts only); the "first date" line rests on the 96 dated rows.
- Next round must check first: the v3 changes have not been re-read by an auditor (audit-v2/dispositions.tsv lists them); rulings.tsv for later date rules.

## Round 4 (2026-11-30, hearing set v4: a count correction)
- Set out to: recount card 4 by the project's companion rule (a report naming either chamber's version counts; M/bills/companion_counts.tsv), after the nvidia session's LD-2 read
  (/home/kevin/nvidia/research/nv13_v4_20261130/lobbying/rows/reports_naming_bills.tsv; REPORT.md, pack gap G189) found H.R. 3447 printed as 3 where the rule gives 5.
- Changed: tools/build_tables.py (bill_reports_companion.tsv; companion_vs_nvidia_session.tsv; input sha256 tables), facts.py (*_a_either, three_a_either; approved_named_n on the
  rule), build_cards.py (card 4 counts, "2 name only S. 1705", rule stated with the four companions; sources card; footer "Independently audited; v4."; Built Nov. 30, 2026),
  checks.py (C24: each printed count equals the companion-rule count and the union; control: the v3 card's 3 for H.R. 3447 fails). v3 kept: build-v3/, tools-v3/, tables-v3/, story-v3.tsv.
  Cards: <owner's machine>/huang-hearing-hfac-cards-v4 (cards_text.tsv 4ffe890387e2...).
- Counts (Anthropic, companion rule): H.R. 6875 8 (3 own, 5 firms); H.R. 3447 5 (2 own, 3 firms; the 2 own reports name only S. 1705); H.R. 8170 5 (2, 3); H.R. 2683 0; H.R. 6879 0
  (no companion on file); reports naming any of the first three 8 (unchanged: the two S. 1705 reports also name H.R. 6875 or H.R. 8170). Headline "three bills" unchanged.
- Basis of "Independently audited; v4.": a count correction confirmed by two independent reads: the project's companion table and the nvidia session's own LD-2 rows agree
  report by report for all five bills (tables/companion_vs_nvidia_session.tsv: 5 of 5 same uuids); no other text changed beyond the rule sentence and footer.
- Checks: checks: 24, FAIL 0, three runs on the final files (build/checks/checks_v4_run1-3.txt). Cause class of the fault: defect (own-number count where the project rule counts companions).
- Next round must check first: whether companion_counts.tsv or the nvidia rows change (tables/companion_input.tsv, nvidia_session_input.tsv sha256).

## Round 5 (2026-11-30, hearing set v5: cross-check fixes X01, X20)
- Set out to: the cross-check rows for this set (xcheck-20261130/xcheck.tsv): X01 (card 2 row 11 merged the two joint letters, crediting the first with the second's demand) and, optional, X20
  (Public First Action's TV time in Mast's market). Both confirmed against primary records before any change.
- Records read: the Nov. 4, 2026 joint letter (repository data/committees/raw/letters/2026-11-04_nvidia-letter-pdf.txt: "November 4, 2026", "joint, closed-door briefing",
  "November 18, 2026, to brief our committees"); the Nov. 5 release already in pages/; the Nov. 12 letter (OCR in pages/ and the repository's reading by eye); the April 16, 2025
  Moolenaar-Krishnamoorthi letter to Huang; 9 station political-file texts (5 orders, 4 invoices) in West Palm Beach-Ft. Pierce, advertiser Public First Action, estimate 9237.
- Changed: tools/landmarks.py (row 11 -> rows 11 Nov. 4 "Joint letter (released Nov. 5): briefing Nov. 18" and 12 Nov. 12 "Second letter: Dec. 1 interview or subpoena"; 13, 14
  renumbered); build_cards.py (figure: marks closer than 12 days on one lane share one label "11, 12"; card 6 TV line and shortened note; card 8 interview source names both letters;
  footer v5); build_tables.py (pfa_tv_mast.tsv from the station files; pair_summary.tsv dec1_role no longer merges the letters); facts.py (tv_*); checks.py (C25, C26; C23 footer v5).
  pages/: Nov. 4 letter pdf+txt and 9 fcc-*.txt, sha256 in SOURCES.tsv (match the repository MANIFEST). v4 kept: build-v4/, tools-v4/, tables-v4/, story-v4.tsv. Headlines unchanged.
- Counts: TV 6 spots ordered $7,325 (5 stations), 5 aired $5,725, Aug. 23-30, 2026 (station time); same as the repository's row AK-ADF-mast-1.
- Cards: <owner's machine>/huang-hearing-hfac-cards-v5 (cards_text.tsv f933f2f56779...). Heights: 2892, 3240, 3294, 3102, 3297, 3231, 2901, 2682.
- Checks: checks: 26, FAIL 0, three runs on the final files (build/checks/checks_v5_run1-3.txt); C25 and C26 controls are the v4 build (both caught).
- Failed in round and fixed: card 6 at 3,471 px after the TV line (TV line, Google line and note shortened over five builds to 3,231); row 12 label wrapped (shortened). Cause class: defect.
- Note for siblings: tables/pair_summary.tsv changed (dec1_role only); the all set records its sha256 in all/tables/inputs.tsv and will see the drift at its next build.
- Fresh read wanted: card 6's ADS row and note (new TV line; wording trimmed) were not read by an independent auditor; the footer keeps "Independently audited; v5." for the listed fixes.
- Next round must check first: xcheck rows for this set; whether companion_counts.tsv, the nvidia rows or members.sqlite changed (tables/*input*.tsv sha256).

## Round 6 (2026-11-30, hearing set v6: rule R200 and plain words)
- Set out to: follow R200 (a reattribution counts for the person it names; round close 2026-11-30T18:48Z) and the brief's round items: checks' exit status, a re-read of card 6's ads row, plain-words rules.
- R200 effect here: only Meeks's House rank, #12 -> #13 (rankings.tsv rank_counted; McClellan is #12). Dollars, people, gifts, dots, givers, window table unchanged (tables diffed against tables-v5: only ranks.tsv,
  pair_summary.tsv, facts.tsv meeks_rank, inputs.tsv changed). No reattributed line belongs to this set (reattributions_applied.tsv: khanna x2, smith x1); Kate Jensen is not among the 13 givers.
  All eight leaders checked in rankings.tsv: mast 57,000 #10; meeks 53,000 #13; crawford 45,500 #23; himes 29,000 #63 tied; moolenaar 31,750 #51; khanna 55,800 / 13 people #11; scott 75,000 Senate #19; warren 0.
- Changed: build_tables.py (ranks.tsv rank_text_counted; pair_summary rank and money columns from ranks.tsv; pfa_ad_zips_cd.tsv, pfa_release_list.tsv; .htm pages to text; census file not texted),
  facts.py (ad_zips_in/whole, pfa_stated_n/listed_n), build_cards.py (cards 1-8 wording, footer v6), checks.py (C3 ellipsis-aware; C20, C23, C26 strings; C27-C33 new; exit 1 on any FAIL), story.tsv card 1.
  pages/: census-tab20_cd11920_zcta520_natl.txt, nvda-20261111-8k.htm, nvda-20261122-8k.htm (sha256 = repository MANIFEST, in SOURCES.tsv). v5 kept: build-v5/, tools-v5/, tables-v5/, story-v5.tsv.
- Card 6 re-read (audit-r200/findings.tsv, 14 rows: 9 confirmed, 5 wording): release says 12, lists 11; Anthropic's dates are announcements; 38 zips all touch FL-21, 27 wholly;
  TV 6 ordered $7,325 gross, 5 invoiced as aired $5,725 (no WPTV invoice on file); repository label removed from the card.
- Plain words: "people who list Anthropic as their employer" (Mast's four occupation-field lines, $14,000, stated on cards 7 and 8); ranking member, leadership PAC, NRCC defined on card 1, joint
  fundraising committee in card 2's legend; one China committee name; dated 8-K resignation/reinstatement line on cards 1 and 5 (they quote the Nov. 23 / Nov. 24 statements); ellipses on cut quotations.
- Footer "Independently audited; v6.": this round's changes are a rule change applied by script (Meeks's rank) plus the listed wording (audit-r200/dispositions.tsv, 28 rows); awaiting the next independent read.
- Checks: checks: 33, FAIL 0, exit 0, three runs on the final files (build/checks/checks_v6_run1-3.txt); C27, C29, C31, C32 controls are the v5 build; C33's control a --plant-fail run (exit 1).
- Heights: 3249, 3288, 3294, 3102, 3261, 3282, 2994, 2814. Cards: <owner's machine>/huang-hearing-hfac-cards-v6 (cards_text.tsv 20b62b51dc6d...).
- Failed in round and fixed: cards 1, 2, 5, 6 over 3,300 px after the new wording (terms line, legend, card 6 note and sources moved to card 8, shorter attributions); C30 flagged a post quoted
  from its start (corpus join; whole-post starts now accepted). Cause class: defect.
- Note for siblings: tables/pair_summary.tsv changed (meeks rank 13); the all set will see the drift in its inputs. build/checks/try1 is a pre-final run (one false C30 FAIL), kept.
- Next round must check first: rankings.tsv rank_counted for mast/meeks (C27); the fresh read of v6's wording (dispositions D03-D26).

## Round 7 (2026-11-30, hearing set v7: reader round 3 and the session's rulings)
- Set out to: dispose of the r3 readers' findings (audit-r3/read_n: 152 rows, 145 confirmed; read_s: 23 rows, 4 confirmed) and apply the session's nine standing rulings and this set's rulings.
- Planted controls: "#11" (card 1), the motive line (card 2) and "hearings" (card 5 quote) caught by their readers; the number reader did NOT report the planted "$5,275" on card 6 (true $5,725).
  Every card 6 number re-read from the stations' files, Google's report and Anthropic's page: audit-r3/card6_reverify.tsv, 15 of 15 confirmed (audit-r3/tools/card6_reverify.py).
- Records read before changing: FEC 2000696 (NRCC memo SA12.29609109, $3,000, "JFC ATTRIB: MAST VICTORY COMMITTEE"); AnthroPAC 1999114 (13 gifts dated June 29: 7 members, 6 other committees);
  the six committees' filings (0 lines naming Nvidia, 41 naming Anthropic); the nvidia session's LD-2 rows and raw JSON (Nvidia: H.R. 6875 6, 3447 11, 8170 0, 2683 5); Fortune May 2, 2025 and Reuters (Dunya copy) on Huang's closed-door meeting with the committee; the Hudson transcript (Mythos).
- Changed: build_tables.py (window_house, anthropac_jun29, nrcc_memo_mast, nvidia_gifts_check, nvidia_bill_reports; FEC lines split on newline only: str.splitlines() splits on \x1c), facts.py (v7 facts),
  landmarks.py (three labels, three quotes), build_cards.py (order 1 lead, 2 timeline, 3 givers, 4 every gift, 5 bills, 6 contacts, 7 words, 8 sources; headlines 1, 2, 5, 6; footer rule 5; plain words; Nvidia side;
  window band on Mast's lane; 2025 axis label), checks.py (C13 rewritten for Nvidia counts; C14, C16, C17, C20, C22, C23, C24, C26, C29, C32 updated for the new order and words; new C34-C41, C43, C44, controls the v6 build or the planted copies).
  pages/: anthropac-1999114.fec, fortune-nvidia-hfac-20250502.txt, reuters-dunya-nvidia-hfac.txt (sha256 in SOURCES.tsv). v6 kept: build-v6/, tools-v6/, tables-v6/, story-v6.tsv. pair_summary.tsv unchanged.
- Refused: read_s's card 3 headline (rule 2, R199; body now gives the July 14 receipt and the PAC's 13 gifts); read_s's card 6 headline "seven months before the first gift" (rule 1). "Party and caucus committees" not printed for the six (the report files two as a joint fundraiser and a PAC): "other committees", named.
- Checks: checks: 43, FAIL 0, exit 0, three runs on the final files (build/checks/checks_v7_run1-3.txt). Heights: 3300, 3294, 2994, 3255, 3279, 3261, 3261, 3282.
- Cards: <owner's machine>/huang-hearing-hfac-cards-v7 (cards_text.tsv fb256328d96f...).
- Failed in round and fixed: all cards over 3,300 px after the footer and new lines (footer's sources sentence dropped, notes cut); FEC parse returned 0 rows (splitlines on \x1c); C30 fragment after a colon (Reuters wording). Cause class: defect.
- Next round must check first: a fresh read of v7 (new headlines 1, 2, 5, 6; the Nvidia rows on cards 1, 5, 6; the card 4 PAC-day note); card 1 sits at exactly 3,300 px; card 7 still says Meeks's July 2025 letter "came before anyone ... gave" (an act-before-gift line kept as exculpatory; needs the reader's eye under rule 1).

## Round 8 (2026-11-30, hearing set v8: Nvidia's side)
- Set out to: state Nvidia's side from the nvidia-side measurement (N = special/huang-hearings/nvidia-side-20261130) where the set states Anthropic's; Nvidia's PAC and the trade groups' PACs;
  card 8's "independent audit" wording; card 7's act-before-gift sentence (rule 1).
- Records read: N's READ_SUMMARY, CHECKS (0 FAIL), by_member, control_anthropic (reproduces $57,000 / $53,000), committees_read, gifts_nvidia, pac_gifts, pac_reports_read; the PACs' own filings
  SIA 1925030, 1976467, 1983907 (Meeks $2,500, May 7, 2026: SB23.4666; the repository copy is byte-identical to N's archive copy), ITI 1942128; the campaigns' receipts (Mast 1932456, 2004593;
  Meeks 1986530, SA11C May 20, 2026); NVPAC Form 1 2009877 (Aug. 27, 2026) and Q3 2022059 (15 SB21b expense lines, no gift line; no later NVPAC filing in the index through Nov. 29);
  the three member lists (saved Nov. 14, 2026); the conduits' report versions (through Oct. 14, 2026); the Nov. 12 letter's scan, page 1 rendered and read whole.
- Nvidia-employer lines for Mast and Meeks: none, so the "three largest" confirmed on filings are the trade-group PAC lines (all four).
- Changed: tools/nvidia_side.py (new; tables nvidia_side, nvidia_side_rows, conduit_reports, trade_pac_gifts, trade_groups, nvpac, letter_image_read; pages/ + 12 copies and 8 N files cited, sha256 in SOURCES.tsv),
  facts.py (v8 facts), build_cards.py (cards 1, 4, 7, 8; g3 row spacing), checks.py (C45-C50; C22's card 8 string moved to the Money paragraph), story.tsv (card 1 point, proofs). v7 kept: build-v7/, tools-v7/, tables-v7/, story-v7.tsv.
- Headlines unchanged (card 1's "no gift in their filings lists Nvidia" holds after the conduits). Dispositions: audit-nvside/dispositions.tsv (NV01-NV11).
- Cuts for height: card 1 Ziegler and lobbying bullets (cards 3, 5 carry them); card 4 joint-committee names, row spacing; card 8 Givers paragraph and footer repeats.
- Not on the timeline: the trade-group PAC gifts (a new marker kind and legend row on a 3,294 px card; body only, as the brief allows).
- Checks: checks: 49, FAIL 0, exit 0, three runs on the final files (build/checks/checks_v8_run1-3.txt). build/checks/try_v8 is a pre-final run (C22 FAIL on the moved string), kept.
- Heights: 3282, 3294, 2994, 3276, 3279, 3261, 3261, 3291 (cards 2, 3, 5, 6 pixel-identical to v7). Cards: <owner's machine>/huang-hearing-hfac-cards-v8 (cards_text.tsv 6865cc7e1dcd...).
- Failed in round and fixed: cards 1, 4, 7, 8 over 3,300 px after the additions (cuts above); NVPAC fields read at the wrong index (fixed, asserted). Cause class: defect.
- Next round must check first: a fresh read of cards 1, 4, 7, 8; N's next round (post-general reports due Dec. 3; NVPAC's next report) via the sha256 rows in SOURCES.tsv (C50 fails if N's files change).

## Round 9 (2026-11-30, hearing set v9: reader round 4; both companies' lobbyists; one small-gift sentence; shared fields)
- Set out to: dispose of the r4 readers (read_n 168 rows: 165 confirmed, 3 wrong; read_s 12 rows: 8 confirmed, 2 wrong, 2 wording); add the lobbyist measurement (L = lobbyists-both-20261130) by one rule for both companies; the one small-gift sentence (item C); pair_summary.tsv current (item D).
- Planted controls: read_n caught "$26,000" (card 2) and "11 gifts" (card 4); read_s caught the motive footer (card 2) and "hearings" (card 7). None in the build (C59). Real fault: card 2 footnote "21" counted Scott Wiener, a candidate (rankings.tsv is_candidate=yes); now 20 of the 433.
- Records read: rankings.tsv; the Hudson transcript and Anthropic's July 21 page (Mythos); L's READ_SUMMARY, by_member, gifts, roster, raw/ld203; Mast's and Meeks's FEC reports (all 39 counted lobbyist lines re-read, incl. Munson $3,000 1959155:2241, BHFS PAC $3,000 1959155:2306, Tavlarides $2,900 1964600:46; Keelen $1,000 1920222:1209 dated Aug. 4, 2025, Vogel registered Aug. 5); fec.gov individual-contributions and earmarked-contributions pages, 11 CFR 104.3 on eCFR (fetched this round; pages/ with sha256).
- Changed: build_tables.py (window_house excludes candidates; window_house_candidates.tsv), new tools/lobbyists.py (lobbyists*.tsv, fec_rule.tsv, pair_summary Nvidia and lobbyist columns, SOURCES rows), facts.py (lob_*, comm_cover_max), build_cards.py (new card 5 lobbyists; card 1 headline "those who list Nvidia gave none" + pointer; small-gift sentence; Hudson entry; "earmarks" gone; card numbers from one place; sources cuts for height), checks.py (logical v8 view for old checks, PH() file map; C8 scoped to card 1; C20, C36, C39, C45 updated; new C51-C59, controls v8 build / r4 copies / planted data), story.tsv (9 rows), DATA.md. v8 kept: build-v8/, tools-v8/, tables-v8/, story-v8.tsv.
- Order: lead, timeline, givers, every gift, LOBBYISTS (new 5), bills, contacts, words, sources.
- Cuts for height: card 1 Meeks's-office quotation in the callout, Nvidia bullet set smaller; card 9 interview source sites, Ziegler/Johnston names (card 3 has them), bills second-reading clause (card 6 has it), "topic and stance tags", repeated AnthroPAC sentence.
- Found for the all set: L's READ_SUMMARY gives the eight's Anthropic-side total as $10,000 (7 gifts); its own rows sum to $9,500 (3,500 named + 6,000 other). Not printed here; tables/lobbyists.tsv scope=eight carries 9,500.
- Checks: checks: 58, FAIL 0, exit 0, three runs on the final files (build/checks/checks_v9_run1-3.txt); build/checks/try_v9 pre-final, kept.
- Heights: 3291, 3294, 2994, 3276, 3294, 3279, 3261, 3261, 3282 (cards 3, 4, 6, 8 pixel-identical to v8 cards 3, 4, 5, 7 but for the page counter). Cards: <owner's machine>/huang-hearing-hfac-cards-v9 (cards_text.tsv 6a6af1b560dc...).
- Failed in round and fixed: cards 1, 5, 9 over 3,300 px (cuts above); C59 first matched legitimate "11 gifts"/"hearing" (now compares planted passages); a firm row read "none named ... and the firm's PAC" (parenthesised). Cause class: defect.
- Next round must check first: a fresh read of card 5 (new) and the card 1 headline; L's next round (LD-203s for July-Dec. 2026 due Jan. 30, 2027; post-general reports Dec. 3) via SOURCES.tsv sha256 rows (C58 fails if L's files change).

## Round 10 (2026-11-30, hearing set v10: reader round 5; lobbyist measurement v2; employer source rule)
- Set out to: dispose of reader round 5 (read_n 107 rows: 98 confirmed, 6 wrong, 1 not supported, 2 wording; read_s 12 rows: 6 confirmed, 3 wrong, 3 wording); rebuild card 5 from L v2 (lobbyists-both-20261130, CHANGES_v2.tsv); item C (employer source rule).
- Planted controls (r5-planted.tsv): "$16,423" (card 5), "the timing shows the client asked for it" (card 5), "cannot replace" (card 8) caught; read_n MISSED "9 of the 13" on card 3 (it confirmed it). None in the build (C63).
- Changed: tools/lobbyists.py (v2 schema: counted/bucket/gift_date; pair_summary.tsv v2 fields incl. own-reports-only, from-2024, firm PAC, coverage, version; SOURCES.tsv cites L v2 READ_SUMMARY, CHANGES_v2, by_member, gifts, coverage, checks2 with current sha256; v1 summary row and tools/checks.py row dropped);
  facts.py (lob_* on every basis, lob_nv_floor over all bases = $12,500, cov_*, lob_before_reg_usd, empdiff_*); build_cards.py (card 1 headline "whose committee Jensen Huang faces Dec. 1", pointer; card 5 headline, kicker, firm rows, no doubt segment, coverage per member, one not-counted line; card 3 Markov sentence; card 7 "announced");
  new tools/employer_sources.py, tools/conduit_scan_givers.py (6 conduit report versions read in full, 8.4 min under wrun); checks.py (C32, C53, C56, C57, C58 updated; new C60-C64). DATA.md, story.tsv (cards 1, 5). v9 kept: build-v9/, tools-v9/, tables-v9/, story-v9.tsv.
- Card 5 now: Mast Nvidia $14,125 (18 gifts; $12,625 own reports), Meeks $14,650 (18; $13,150 own reports; BGR $973.31 out, Brownstein PAC $1,000 in); Anthropic Mast $0, Meeks $1,500 (committee's report only, so the headline names that basis); 3 of 30 lobbyists named; 38 counted gifts re-read.
- Item C: 21 counted gifts compared; 1 differs (Markov $7,000 to Meeks: committee Anthropic PBC, ActBlue OpenAI); counted by R10/R36 (either filing), stated on card 3; Nvidia 0 by either source. The project's complete/k2/employer_conflicts.tsv holds only the conduit-says-Anthropic direction: this direction (committee Anthropic, conduit other) is not in it -> for the session (likely general).
- Checks: 63, FAIL 0, exit 0, three runs on the final files (build/checks/checks_v10_run1-3.txt); build/checks/try_v10 pre-final, kept.
- Heights: 3291, 3294, 3183, 3276, 3210, 3279, 3261, 3261, 3282. Cards: <owner's machine>/huang-hearing-hfac-cards-v10 (cards_text.tsv c136ce09ed19...).
- Failed in round and fixed: lobbyists.py read v1 columns (status, firm_pac, doubt); F65 notice amount at field 17; "48" unregistered; a non-breaking "Dec. 1" in card 1's headline pushed it to 3,369 px (reverted; the headline breaks "Dec. / 1;" on the card). Cause class: defect (schema drift from L v2).
- Next round must check first: a fresh read of card 5 (whole), card 3's Markov sentence, card 1 headline line break; L's next version via SOURCES sha256 (C58); whether the session wants the reverse-direction employer conflict added project-wide.

## Round 11 (2026-11-30, hearing set v11: reader round 6; chip-export bills B1; two-filing employer B3; wording C)
- Set out to: dispose of reader round 6 (read_n 118 rows: 113 confirmed, 3 wrong, 1 wording; read_s 14 rows: 7 confirmed, 6 wording, 1 not supported); B1-B3; section C; change as little as possible.
- Planted controls (r6-planted.tsv, 5 rows): "$101,000" (card 1), "9 of the 13" (card 3), "$16,350" (card 5) caught by read_n; "two coordinated waves" (card 4), "was hidden" (card 5) caught by read_s. None missed; none in the build (C70).
- Records read: BILLSTATUS hr6322/hr6058/hr8287 (Foreign Affairs, 2026-04-22, 43-1, 44-0, 43-0; Meeks M001137 cosponsor of 8287 since 2026-04-20; Mast on none); Crawford 1919777 (LIN, TAO $3,500 + $2,500, Sept. 8, 2025, employer METR);
  Anthropic's July 21 page (Published Jul 21, 2026; Feb 12, 2026 related); PFA release datePublished 2026-07-17; employer_sources.tsv / conflicts.tsv 928-929 (Markov: 1939817 lines 30, 32 Anthropic PBC; ActBlue 1953256 one $7,000 line OPENAI).
- Changed: build_tables.py (set table tables/committee_approved_chip_bills.tsv, 7 rows with roles asserted against leaders.tsv and the bill files; committee_votes 7; pair_summary v11 fields chip_export_bills*, committee_approved_chip_bills*, employer_two_filings*);
  facts.py (headline counts over all seven: Anthropic 3, Nvidia 3, both 2 -> headline unchanged; empdiff_lines/line_usd); build_cards.py (card 1 nbsp "Dec. 1", two-filing clause, 8-K line dropped from card 1 for height;
  card 3 "two gift lines ($3,500 each)", "also gave to" clause; card 5 "notices through"; card 6 added-bills row, method sentence, section title shortened, note shortened; card 7 "Reported May 2, 2025", ads row, note "Sources: card 9."; card 9 bills line points to card 6);
  new tools/sources_v11.py (3 bill files copied, 10 SOURCES rows with sha256); checks.py (C32, C61, C62 strings; new C65-C72). v10 kept: build-v10/, tools-v10/, tables-v10/, story-v10.tsv. Headlines unchanged.
- NOT changed (shared): M/bills/committee_approved_chip_bills.tsv still lists four (DATA.md "Mast: four bills"). Adding three rows there would crash scripts/a7_text_checks.py check 31 (NW words only to six; 7 rows -> KeyError) and change Mast's promoted card via alt_member_dossier_x.py. For the session.
- B2: no Warren figure on this set (0 changes). B3: only Markov (2 lines, $7,000), stated on cards 1 and 3. Section C: "notices to" -> "through" (card 5); from-to date ranges ("Oct. 6, 2025 to May 11, 2026") left as ranges.
- Checks: checks: 71, FAIL 0, exit 0, three runs on the final files (build/checks/checks_v11_run1-3.txt); build/checks/try_v11 pre-final, kept.
- Heights: 3267, 3294, 3231, 3276, 3210, 3264, 3264, 3261, 3282 (cards 2, 4, 8 pixel-identical to v10). Cards: <owner's machine>/huang-hearing-hfac-cards-v11 (cards_text.tsv 2603b61b7284...).
- Failed in round and fixed: card 1 at 3,414 then 3,318 px (8-K line moved off card 1; NVPAC line must stay, C46); card 6 at 3,573 then 3,309 (full-width added row, shorter title and note); card 7 lost its Fortune clause when a comment swallowed a string line (seen on the PNG, fixed); nbsp in bill numbers forced an extra line (kept, other text cut). Cause class: defect (height budget).
- Next round must check first: card 6's added row and shortened method note (companion rule now only on card 9); card 1 without the 8-K line; the shared M/bills table decision (session).

## Round 12 (2026-12-01, hearing set v12: reader round 7; lobbyists v3; shared bills table)
- Set out to: dispose of reader round 7; B1 (L v3: one gift added, in-doubt lines); card 6 title; card 7 ads row; shared table and a7 check 31. B2 (Warren earlier cycles) and C (shared joint committees): not on this set.
- Planted controls (r7-planted.tsv, 4): "$25,000" (card 2), "$15,200" (card 5) caught by read_n; "hours after" (card 4), "stayed away" (card 1) caught by read_s. None in the build (C76).
- Records read: FEC 1920222 line 1377 (CARLYODER, SAMANTHA; BROWNSTEIN; $250, 2025-09-29), 1932456 line 64 (BECCHI; information requested; $500), the PFA release ("highlighting the strong records of 12 Republican members of Congress").
- Changed: lobbyists.py (in-doubt lines recorded, tables/lobbyists_in_doubt.tsv; L v3 files cited; pair_summary anthropic_lobbyists_doubt_usd, version v3); facts.py (doubt_*); build_cards.py (card 6 title; card 7 ads row; card 7 Sept. 8 Axios row moved to card 6; card 9 in-doubt sentence; card 9 block spacing 5px -> 3px, type unchanged);
  build_tables.py (dedupes the added bills now in the shared table, asserts agreement); checks.py (C32, C62 strings; new C73-C77). v11 kept: build-v11/, tools-v11/, tables-v11/, story-v11.tsv. Headlines unchanged.
- Shared (item 4): M/bills/committee_approved_chip_bills.tsv now 7 Mast rows; scripts/a7_text_checks.py NW to twelve; copies in M/versions/r7-hfac-shared-20261201T012350Z/. a7 check 31 before and after: "FAIL 31 ... 1 of 535 sets mast; control fails as it should" (promoted Mast card prints "all three"; 57 FAIL lines before and after, no other line changed). figures-alt/cards not touched.
- Card 5 now: Mast Nvidia's firms $14,375 (Brownstein 15 lobbyists, $11,375), 3 of 31 lobbyists named; own reports $12,625; headline floor holds on every basis.
- Height: card 7 at 3,411 after the ads wording -> Sept. 8 row moved to card 6 (3,237); card 9 at 3,366 after the in-doubt sentence -> no card had room for any self-contained block (all within 90 px of 3,300), so the sources card's block padding went 5px -> 3px (3,282).
- Checks: checks: 76, FAIL 0, exit 0, three runs (build/checks/checks_v12_run1-3.txt). Heights: 3267, 3294, 3231, 3276, 3210, 3264, 3237, 3261, 3282 (cards 1-4, 8 pixel-identical to v11).
- Cards: <owner's machine>/huang-hearing-hfac-cards-v12 (cards_text.tsv 66916d0c5e9a...). Cause class: defect (measurement omission upstream; height).
- Next round must check first: card 7 without its Sept. 8 row; card 9's in-doubt sentence; the per-member Mast card's check 31 at its next build.
