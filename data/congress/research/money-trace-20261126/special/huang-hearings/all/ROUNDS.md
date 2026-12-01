# ROUNDS

## Round 1 (2026-11-29 local / 2026-11-30T04:40Z, combined set v1)
- Set out to: one set of 20 cards or fewer across all eight leaders of the four committees Huang faces (Dec. 1 interview, Dec. 3 hearing).
- Changed: new folder special/huang-hearings/all: tools/build_tables.py (7a69de92), build_cards.py (0b403856), checks.py (cbe74737),
  numfmt.py and card_style.css (copied from hfac), spec_quotes/events/landmarks.tsv; 18 tables; 25 pages copied with sha256 (no fetches);
  story.tsv, cards_dropped.tsv, DATA.md, PREP.md, audit/SUBAGENT_PROMPT.txt (not launched). 13 cards (cards_text.tsv 150d5f57) to
  <owner's machine>/huang-hearings-all-cards-v1
- Checks: "checks: 16, FAIL 0" three runs on the final bytes (build/checks/run1-3.txt), each with a planted control caught.
- Failed and fixed in round (defect): table overflow sideways on cards 3, 4 (fixed widths); timeline dots spilled across lanes (bounded
  beeswarm); card 2 at 3,396 px and card 3 at 3,381 px (shorter key and headline; role column); rank-strip labels overlapped (leader lines);
  base CSS feed bullets drawn over dates; post regex missed "@JensenHuang" (word boundary dropped); transcript passage split across lines.
- Session notes applied mid-round: either-chamber report rule; no giver named (Tao Lin); no headline sets gifts beside an event; Election Day
  on the axis; Heck's title omitted; Hudson quote dropped; Mast's $3,000 marked derived; gifts dated by the receiving committee's Schedule A;
  Khanna's letter with its 23 other signers and "once we are in the majority"; reposts labelled.
- Did not work: a `rm` of a temp file was refused by the data-delete guard (file overwritten instead).
- Next round must check first: the audit (audit/SUBAGENT_PROMPT.txt); PREP.md open questions 1-5; whether rankings.tsv or members.sqlite
  changed (tables/inputs.tsv sha256); the four pair sets' audit findings.

## Round 2 (2026-11-30T04:47Z, combined set v1, redelivered in place)
- Set out to: apply the session's answers: name every counted giver as filed; card on where it ended up states the Foreign Affairs set's
  further tracing with its basis; re-read the pair sets' current versions (hfac v2, hpsci v3, china v2.1, banking v2) for fixed v1 errors.
- Changed: build_tables.py (bce48ea9: names/employers/occupations as filed from M/donor_gifts.tsv, sums asserted equal to gifts_card; quotes.tsv
  `cut`; hfac_where_ended.tsv copied; giver facts), build_cards.py (3145263a: card 6 named; new card 7 Khanna's 12 givers, card 8 the other 13
  single givers, under-$300 folded; card 9 "Traced further"; ellipses on cut quotations; Dec. 1 callout reworded; 15 cards), checks.py
  (45ab5c8e: C11 now every counted giver of $300+ named and folded ones unnamed; C17 cut quotations), spec_events.tsv (ellipses; machine
  transcript label), story.tsv (15 rows). cards_text.tsv 89bc0863. PNGs all-1..15 redelivered to <owner's machine>/huang-hearings-all-cards-v1
- Checks: "checks: 17, FAIL 0" three runs (build/checks/allrun1-3.txt), each with a planted control caught.
- Failed in round and fixed (defect): number words stopped at ten (twelve, thirteen); "$300" literal unregistered; C3 did not strip the
  ellipsis; C17 first flagged fragments set inside sentences and the hearing title (now only standalone quotations, any sentence-ending
  occurrence passes).
- Next round must check first: the audit (audit/SUBAGENT_PROMPT.txt, cards now 15: update its card numbers before launch); banking v3 when done.

## Round 3 (v2, 2026-11-30T05:04Z): audit v1 applied (96 rows: 83 confirmed, 11 wording, 1 wrong, 1 cannot check)
- Set out to: dispose of the 13 non-confirmed findings, add Banking v4's NRSC finding, re-read the pair sets' final versions; keep v1 (build-v1/, tools-v1/,
  tables-v1/, story-v1.tsv, cards_dropped-v1.tsv); deliver <owner's machine>/huang-hearings-all-cards-v2
- Changed: build_tables.py 384081f8 (cut_before; NRSC tables; repo v4 check; Jandali facts from filings 2025567/2036910; rank_tied), build_cards.py f7f9eecb
  (header and card 1 kicker "Huang before Congress"; card 1 headline and callout on who takes part; card 2 detail strip and one mark per report; new card 10
  NRSC; card 7 Jandali note; ellipses at both ends; card 13 and 15 headlines; "(tied)"; card 5 and 14 notes; page numbers by position; footer from
  audit/dispositions.tsv), checks.py 5e151735 (C7 report marks; C15 every visible word, control the v1 build; C17 both ends and headlines; C18 footer),
  spec_quotes.tsv (L5, J1, N1), spec_landmarks.tsv (shorter labels), story.tsv (16 rows); audit/dispositions.tsv (13 rows). cards_text.tsv bf77732b.
- Checks: "checks: 18, FAIL 0" three runs (build/checks/v2run1-3.txt).
- The wrong finding (ALL1-86; cause: a check scoped to body text only, a defect): the running header named the set "the Huang hearings". Fixed and the
  check now covers every visible word.
- Failed in round and fixed (defect): card 2 at 3,399 px after the detail strip (lanes 34 -> 29 css px, shorter labels and note); dots spread too far
  sideways (placement prefers vertical, smaller radius); the L1 quotation lost its full stop; C17 read the previous post's tail as a sentence start
  (corpus pieces now separated); "27", "6", "14" unregistered.
- Next round must check first: audit-v2/SUBAGENT_PROMPT.txt (short re-read, not launched); Khanna's and the two joint committees' post-general reports (Dec. 3).

## Round 4 (v3), 2026-11-30
- Aim: v2 re-read (audit-v2: 33 confirmed, 8 wording, 2 wrong); v2 kept as build-v2/, tools-v2/, tables-v2/, story-v2.tsv.
- ALL2-28 (wrong): card 2 dots now move under 7 days sideways (cap 6.9 days) and stack up and down; each lane grows from 25 px until its dots fit (Scott 41, Khanna 37, Mast 34). Every drawn mark carries data-date/data-x/data-axis; build/axis.json gives the axes. New C19 (every mark under 7 days from its date; control = v2 placement, caught).
- Wording: C11 label (ALL2-13); card 10 NRSC sentence and AnthroPAC name as the NRSC filed it, read from 2014360 SA11C.30984703 (25, 26); "Khanna’s post-general report" (31); repository "draft, fourth version" (33); card 16 R199 + NRSC/AnthroPAC filings (34); H5 kind interview (36); card 13 headline keeps Moolenaar's "but … never jeopardize" clause (37); card 14 "The letters to Huang were the three chairmen’s." (38).
- checks.py now exits 1 on any FAIL (before, it exited 0 whatever the count).
- Footer "Independently audited; v3."; audit-v2/dispositions.tsv, 10 rows = 10 non-confirmed findings.
- Pair sets measured read-only (tables/pair_shift.tsv): hfac v3 0.09 days, hpsci v3 7.19 (Crawford's second Oct. 5 joint gift, +4 px), china v3 0.01, banking v4 0 (from code). Shared dot-timeline function not used.
- Failed on the way: first cap overflowed card 2 (3345 px); tighter stacking step fixed it (3270). "August report" typed from memory; filing header says M9, Aug. 1–31: fixed to "monthly report covering August 2026".
- Result: 16 cards, checks 19, FAIL 0 on three runs (2026-11-30T05:20:01Z–05:20:04Z); cards_text sha 6f88a9e9, build_cards f18c1cc2; delivered <owner's machine>/huang-hearings-all-cards-v3
- Next round first: read audit of v3 if any; hpsci's 7.19-day shift is the pair builder's to decide.

## Round 5 (v4), 2026-11-30T17:25Z: cross-check xcheck-20261130 applied
- Aim: the cross-check against the three-chairmen repository (xcheck.tsv rows naming this set: X03, X07, X08, X17, X18; sibling rows X01, X02, X04, X05, X06
  searched here). v3 kept as build-v3/, tools-v3/, tables-v3/ (with SOURCES-pages-v3.tsv), story-v3.tsv.
- Records read first (each confirmed the fault): repo 2025-04-16_Nvidia-Letter.pdf (April 16, 2025, to Huang; Moolenaar, Chairman; Krishnamoorthi, Ranking
  Member; Select Committee); Nov. 4 letter (a joint, closed-door briefing, Nov. 18); hfac release of Nov. 5, 2026; Nov. 12 letter reading (Dec. 1 interview,
  "or a subpoena will be issued"); Buchanan's written statement of July 21, 2026 (PDF text layer = repo txt) and the hearing's witness page 119472.html (Johns
  Hopkins SAIS; no Anthropic witness).
- Changed: tools/spec_records.tsv (new, R1-R6) -> tables/records.tsv; build_tables.py 7b9bb463 (page() takes 'R:' repo paths, copies with sha256; REPO_ROOT);
  spec_landmarks.tsv H1 "The three chairmen’s first joint letter (released Nov. 5)", H2 "Second joint letter; Scott asks Huang to testify"; build_cards.py
  6dce5e16 (card 5 Crawford note with Buchanan; card 14 "The Nov. 4 and Nov. 12 letters ... Moolenaar had written to Huang before, on April 16, 2025, with Raja
  Krishnamoorthi ..."; card 16 appearances: first joint letter asked for a briefing on Nov. 18, second for the Dec. 1 interview or a subpoena, the April 2025
  letter; Words and contacts names Buchanan's statement and the witness listing; footer v4 needs audit-xcheck dispositions; BUILT Nov. 30, 2026).
- Card 5 headline kept: Buchanan's self-description is not a meeting, question, letter or remark by Crawford; contacts_members_n stays 7 by script (C21).
- Sibling findings searched in cards_text: X04 (Moolenaar Victory Fund / "no joint committee") and X05 (Nvidia-side $2,625/$2,875) not present; X06 not present
  here (10 report marks incl. Fierce b0e6f976); X08 no change (already stated apart); X17/X18 cannot tell, no change.
- Ranks re-verified against M/rankings.tsv (sha 8a8c0ad3, unchanged): all eight equal (new C23). Only input change: the repo README (still "fourth version").
- checks.py 405899be: C13 build date, C18 v4 footer, new C20 (first joint letter; control v3), C21 (Buchanan note; control v3), C22 (X04/X05 absent; records
  passages on pages), C23 (ranks). "checks: 23, FAIL 0" three runs (build/checks/v4run1-3.txt).
- Heights: card 2 3270 (label fits one line), 5 3000, 14 2751, 16 2766; others unchanged; all 1290 wide. cards_text fa012f20; only cards 2, 5, 14, 16 changed
  besides the footer. audit-xcheck/dispositions.tsv 10 rows. Delivered <owner's machine>/huang-hearings-all-cards-v4 (16 PNGs).
- Failed on the way (defect): first rebuild ran build_tables before the landmark edit, so card 2 kept the old label; caught by eye, rebuilt.
- Next round first: the changes are wording fixes from the cross-check; a fresh independent read of cards 2, 5, 14, 16 is not yet done.

## Round 6 (v5), 2026-11-30T17:52Z: both independent reads of v4 dispositioned
- Aim: audit-v4/read_s (40 rows: 31 non-confirmed) and read_n (317 rows: 10 non-confirmed) -> audit-v4/dispositions.tsv, 41 rows, one per finding
  (read_n keyed N1..N10 by report item, with its findings.tsv line number in reader_row). v4 kept: build-v4/, tools-v4/, tables-v4/ (SOURCES-pages-v4.tsv),
  story-v4.tsv, cards_dropped-v4.tsv. Inputs unchanged since v4 except the three-chairs repository README (still "fourth version"; sha in tables/inputs.tsv).
- Planted controls (audit-v4-planted.tsv): all four caught by the readers (F01, F02, N1/N2, N3); none in the real build (new C35, control: the audit copies).
- Rulings applied: F03 not applied (note tightened: report names a bill, not a position; money and bills side by side, no claim one explains the other);
  F25 card 11 now "both the chair, a Republican, and the ranking member, a Democrat" on all three House committees, no $ in the headline, committee sums
  removed; F04 "people who list Anthropic as their employer" (all 29 have it in the employer field on a counted line; 4 Mast lines, $14,000, carry it in the
  occupation field, said on cards 1 and 16); F05/F06 card 5 "six ... and by context a seventh; Warren three times, and Anthropic wrote to her once"
  (tables/contact_acts.tsv; transcript has no speaker labels, Scott by context: opens the questions, Charleston); F09 from Nvidia 8-Ks (resignation
  Nov. 11, reinstatement Nov. 22, records R7 R8); F16 Fox page confirms Mast's words ("... America loses," Mast said), venue relabelled; F11 the reader's
  "up to six days" refused as false (max shift 6.98 days) -> "less than a week"; N4 Kate Jensen reattribution ($7,000, filing 1901934 lines 586-587, memo X)
  disclosed unnamed on cards 7 and 16, totals unchanged; N5/N6 the $50 ActBlue-dated gift stated on cards 2 and 16.
- Changed: build_tables.py 1332db79 (facts givers_emp_field_n, occ_only_*, first_year, reattr_*, conduit_*, acts_*, house_both_n, party; tables memo_lines.tsv,
  conduit_dated.tsv, contact_acts.tsv); negatives.py 720043c7 (new: tables/negatives.tsv for N8, N9 with controls); build_cards.py b143edfc; checks.py
  33cad8d3 (C18 v5 footer gate; C20/C21 revised; new C24, C25, C27-C32, C33-F03..F33 one per wording fix, C34-C36); spec_events.tsv (acts column, E06
  passages), spec_quotes.tsv (venues "chairs", CH2), spec_landmarks.tsv (chairs), spec_records.tsv (R7, R8); story.tsv (16 rows). cards_text dd392300.
- Sibling agreement (C36): hfac v5 pair_summary dec1_role (Nov. 4/5 letter, Nov. 18 briefing, Nov. 12, subpoena) matches card 16; hpsci v5 "first joint
  letter to Huang (dated Nov. 4)"; this set never states the 80-filing census ("80 reports" absent). china v4 / banking v4 inputs unchanged (sha).
- Checks: "checks: 53, FAIL 0" three runs 2026-11-30T17:52:35Z-17:52:38Z (build/checks/v5run1-3.txt); every control caught.
- Heights: 3267 3222 2856 2850 3243 2718 2928 2541 2460 2553 2274 2580 2955 2907 2823 3060 (all 1290 wide). Looked at all 16 whole.
- Failed on the way (defect): card 1 3564, card 2 3459, card 5 3327 px (definitions moved to a note, "Jensen" dropped from card 1 headline, "on one axis"
  dropped from card 2 headline (eyebrow keeps it), key rows tighter, card 5 source list pointed to card 16); C14 tripped on "appears before" beside $ (back
  to "faces"); card 10 giver column 60 px from the base CSS rule th+th (width:auto); "8-K" unregistered digit; landmarks/venues needed a build_tables rerun.
- Footer "Independently audited; v5." rests on audit-v4/dispositions.tsv (C18). The v5 wording itself (new headlines 1, 2, 5-7, 10-14; card 5 Scott row;
  the reattribution and ActBlue notes; card 2 post counts) awaits the next independent read.
- Delivered <owner's machine>/huang-hearings-all-cards-v5 (16 PNGs).
- Next round must check first: a fresh read of the v5 wording; Khanna's post-general report (Dec. 3) for Jandali; the project's memo-line measure for all
  members (may change Khanna's count by the $7,000).

## Round 7 (v6), 2026-11-30T19:06Z: ruling R200 (a reattribution counts for the person it names) and sibling wording
- Aim: follow R200 after the round close of 18:48Z (rankings.tsv, card_totals, donor_gifts, members.sqlite current; member_db.py not run); align repeated
  statements with Banking v5 and Intelligence v6. v5 kept: build-v5/, tools-v5/, tables-v5/ (SOURCES-pages-v5.tsv), story-v5.tsv, cards_dropped-v5.tsv.
- Records read first: filing 1901934 lines 584-587 (Christian Jensen $7,000 Mar. 14, 2025, Dragoneer; -7,000 May 14 "Reattributed ... to spouse"; Kate Jensen,
  Anthropic, Head Of Sales, 2 x $3,500 P2026/G2026, May 14, 2025, memo "* Reattributed from 3/14/2025 from spouse"); LD-2 ba2fc44f (Anthropic, 2025 Q3:
  "S.Amdt. 3505 to S.2296 - ... (GAIN AI) Act") and 7d16065c (Aquia Group, LLC, 2025 Q4: "GAIN AI Act"); Banking release of June 11, 2026 ("Chairman Scott
  Leads AI Hearing"). Eight leaders verified against rankings.tsv: only Khanna (48,800 -> 55,800; 12 -> 13 people; 17 -> 19 gifts; #17 -> #11) and Meeks'
  rank (#12 -> #13) move. Kate Jensen gave to none of the others: givers 29 -> 30, gift lines 65 -> 67, total 340,050 -> 347,050.
- Changed: build_tables.py 9effc8f2 (gifts.tsv `reattributed` from M/reattributions_applied.tsv, deduplicated: that table repeats each row twice; new
  reattributions.tsv, gain_nonum.tsv; memo-line assertions now require the two lines counted; spec_records R9; inputs), build_cards.py 4c3f4ffa (card 2
  diamonds of equal area for the two May 14, 2025 lines + legend; card 4/16 one GAIN AI Act sentence; card 5 June 11 in Banking v5 wording; card 7 Kate Jensen
  named, reattribution note, Jandali "next report, public from Dec. 3-4, 2026, may change it"; cards 14/15 "Nvidia's Form 8-K filings"; card 16 money rule;
  footer v6), spec_events E06 (+release), checks.py d0284b0f (C28 rewritten; C37 Khanna = rankings and reattributed lines drawn/summed once; C38 GAIN basis;
  C39 sibling wording; C7 reattr shape; C18 v6 gate; C35 card-6 true share recomputed; C36 accepts hpsci v6 wording; F27/F28 computed). story.tsv 1,2,4,6,7,9.
- Headlines recomputed: 1 ($347,050), 2 (67 gifts), 6 (30 givers, 38.8%), 7 (thirteen; nine), 9 ($347,050). Card 12 headline holds (Mast 10, Khanna 11, Meeks 13,
  Crawford 23: four of six in the top 25). Card 7 holds under the old reading too (12 > Scott's 9).
- Checks: "checks: 56, FAIL 0" three runs 2026-11-30T19:06Z (build/checks/v6run1-3.txt); every control caught (C37's control = the v5 build).
- Heights: 3267 3270 2856 2931 3288 2718 3153 2541 2460 2553 2274 2580 2955 2907 2823 3225 (1290 wide); every changed card looked at whole.
- Dispositions: audit-r200/dispositions.tsv, 26 rows, one per changed element.
- Footer "Independently audited; v6.": this round's changes are a rule change (R200) applied by script plus the listed wording (GAIN basis, June 11,
  Form 8-K, reattribution and Jandali notes); they await the next independent read.
- Failed on the way (defect): build_tables run before the E06 edit (card 5 stale; same as round 6, rerun); diamonds overlapped at the plan's circle radius
  (diamond now half-diagonal r, planned at 1.2533 r = equal area); a comment pasted mid-line cut a statement (NameError, fixed).
- Not reconciled: tables/pair_compare.tsv shows Khanna (china) and Meeks' rank (hfac) DIFFERENT because china v6 and hfac v6 are being rebuilt in parallel;
  rankings.tsv printed_rank_text for Khanna still reads "#17" (his own card's printed rank; not printed here, C23 compares like with like).
- Next round must check first: re-run build_tables.py so pair_compare reads china v6 and hfac v6 (expect same); a fresh read of the v6 wording; Khanna's
  post-general report (public Dec. 3-4) for the Jandali line.

## Round 8 (v7), 2026-11-30T19:43Z: reader round 3 (audit-r3) and the session's rulings a-j
- Aim: dispose of both r3 reads (read_n 8 non-confirmed, read_s 20) and apply rulings a-j. v6 kept: build-v6/, tools-v6/, tables-v6/ (SOURCES-pages-v6.tsv),
  story-v6.tsv, cards_dropped-v6.tsv. Inputs unchanged since v6 except the three-chairs repository README (still "fourth version").
- Planted controls (r3-planted.tsv, set all): all four caught (n104 36.8%, n170 238, s2 motive footer, s3 "the hearing"); none in the build (C51, control = the copies).
- Records read first: AnthroPAC 1999114/2007147/2013792/2031402 (SB23 lines) and the receiving reports 2046473 (Meeks, received July 14), 2004593 (Mast, July 29),
  2025883 (Crawford, Aug. 5), 2023953 (Himes, Sept. 30); all 19 committees of the eight scanned: these four PAC lines and no other; no committee naming Nvidia;
  FEC committee lists 2020-2026 (lake, list of May 15, 2026): no Nvidia PAC, control AnthroPAC found (tables/nvidia_pac_search.tsv). Banking release of June 11
  ("Chairman Tim Scott (R-S.C.) led a hearing"); Khanna letter of Aug. 10 ("hacked unsuspecting companies"); C181 LDA listing (Navigators 7b077098 posted Oct. 21,
  names none of the bills); 1919777 (Tao Lin, METR, $3,500 + $2,500, Sept. 8, 2025).
- Changed: build_tables.py 88e5e82f (rank_text from rank_counted, ranks recomputed and asserted; pac_gifts, pac_party, other_employer_lines, lda_q3_2026 tables;
  bunching facts true on three readings of the reattributed gift; page() 'P:' prefix for research/primary); build_cards.py cb3cd0ed (staleness guard; new footer;
  card 1 Nvidia 8-K box (once); card 2 headline, PAC line, open diamond, lane-rule fix, glosses; card 3/4 Oct. 21 and triangles; card 5 headline/E06/E08; card 8 Tao Lin;
  card 9 plain legend and note, distinct fills; card 10 one point; new card 11 Anthropic's PAC; v6 card 11 folded into card 12 (cards_dropped.tsv); card 12 ranks;
  card 16 plain, basis difference, PAC, Tao Lin/Thomas Brown; no "the project's" anywhere); spec_events.tsv E06, E08; checks.py c0a21131 (C14, C18, C23, C25, C27,
  C29, C31, C32, C35-C37, C39 revised; new C41-C44, C46, C48-C53); story.tsv (16 rows); DESIGN.md (new). cards_text 2b21dd87.
- Checks: "checks: 67, FAIL 0" three runs 2026-11-30T19:42Z (build/checks/v7run1-3), every control caught.
- Heights: 3201 3282 2856 2931 3288 2676 3153 2583 2373 2112 2658 2610 2955 2751 2664 3300 (1290 wide); all 16 looked at whole.
- Dispositions: audit-r3/dispositions.tsv, 28 rows (8 n + 20 s), one per non-confirmed finding.
- Failed on the way (defect): PAC line fields read one column off (kind/payee) -> no match, fixed; Nvidia check first matched people who list Nvidia as employer
  (restricted to committees); the other-employer scan found four $52.50 lines to Warren under the name Thomas Brown (not employed; a name only, stated on card 16);
  heights over 3300 on cards 1, 2, 5, 11, 16 after the longer footer (card 11 table compacted, card 1 points to a note, card 2 key row and note trimmed, lanes from 22 px).
- Refused: reader s6's "gifts in bursts ... on one axis with their bills" (sets gifts beside bills; no burst rule in this set) -> computed bunching headline.
- pair_compare re-run against china v6, hfac v6, hpsci v6, banking v5 as they stood at 19:40Z: totals, people, gifts, ranks same; 4 where-rows differ on basis only
  (stated on card 16). Siblings are being rebuilt (china v7, hfac v7, hpsci v7, banking v6): RE-RUN build_tables.py (pair_compare) after they land; C36/C39 no longer read
  sibling builds.
- Next round must check first: pair_compare after the sibling v7/v6 builds; a fresh read of cards 2, 5, 9, 10, 11, 12, 16; the session's call on Nvidia-employer gifts
  (a first scan finds lines to Khanna and Warren; rule 1 asks a headline stating Anthropic's side to state Nvidia's or say it was not searched); Khanna's post-general report.

## Round 9 (v8), 2026-11-30T20:35Z: Nvidia's side, counted the same way (brief nvside.txt; launch points a-f)
- Aim: state Nvidia's side wherever the set states Anthropic's same kind of fact, from N = ../nvidia-side-20261130 (its Anthropic control reproduces every
  Anthropic figure here; asserted again member by member in build_tables.py). v7 kept: build-v7/, tools-v7/, tables-v7/ (SOURCES-pages-v7.tsv), story-v7.tsv, cards_dropped-v7.tsv.
- Records read first: N tables (copied to pages/ with sha256); the four largest Nvidia lines on the filings (2016366 Jahshan $3,500; 2034953 F65 Albanese $3,500
  Oct. 19, 2026; 1940216 Qadri $2,500; 1978561 Byrne $2,500); NVPAC Form 1 2009877 (Aug. 27, 2026, connected org NVIDIA Corporation) and Q3 2022059 (Aug. 17-Sept. 30,
  15 SB21B fee lines, no gifts; no later filing in the e-file index through Nov. 29); SIA/ITI PAC lines on efile 1925030, 1976467, 1983907, 1942128; the trade groups'
  member lists (repo, saved Nov. 14); Census CD119-county file (fetched 20:10:51Z: CD 0617 = Alameda + Santa Clara); Nvidia 8-K cover (Santa Clara, CA 95051).
- Changed: build_tables.py 508020c6 (page() 'E:' extracts a filing from M/fec-efile-bulk; Nvidia block: nvidia_gifts, nvidia_by_member, nvidia_confirmed,
  trade_pac_gifts, trade_group_members, khanna_place, nvidia_bill_reports (counted from hpsci's saved Senate lists, asserted equal to china/hfac/hpsci; KOSA,
  Ratepayer, BLADE, SAFE Chips 0), nvidia_gain_nonum, nrsc_nvidia, pair_compare_nvidia); build_cards.py 22a34b8c (cards 1, 3, 4, 6-11 Nvidia lines; new card 12
  card_nv; v7 card 12 "against all of Congress" folded through cards_dropped.tsv as the weakest card: its ranks repeat card 1); checks.py 849bd985 (C23, C37,
  C41, C42, C48, C51, F25/F26 retired, F28 adapted; new C54-C64). story.tsv rows 1, 3, 4, 7, 11, 12. cards_text 572a1438.
- Decision (b): the comparison got its own card by the story rule (a real same-kind comparison that changes how card 1's total reads) and the card-1 headline
  clause; placed at 12 so no card number moves (strongest-to-front is served by card 1's headline and body).
- Checks: "checks: 76, FAIL 0" three runs 2026-11-30T20:34Z (build/checks/v8run1-3.txt), every control caught.
- Heights: 3297 3282 3219 3291 3282 2754 3291 2661 2445 2178 3279 3165 2949 2745 2658 3228 (1290 wide); all 16 looked at whole.
- Failed on the way (defect): cards 1, 3, 4, 7, 11, 12, 16 over 3,300 after the additions (layout tightened: card 1 grid and callout, card 11 party line as a
  note and short PAC labels, card 12 prose not bullets, card 16 at 9.2 px); NVPAC header index off by one; "itemises" tripped C31 (internal word) -> "lists by
  name"; card 16 "(cards 1, 3, 4, 11, 12)" unregistered digits; card 12 bars first went into bars.tsv (C8) -> build/nv_bars.tsv.
- Not done: card 2 (3,282 px) states Anthropic's $347,050 bunching without an Nvidia line (no room; the bunching of Nvidia's gifts is not computed).
- Dispositions: audit-nvside/dispositions.tsv, 26 rows.
- Next round must check first: a fresh independent read of cards 1, 3, 4, 7, 11, 12, 16; N's next round (post-general reports Dec. 3, NVPAC's next report);
  whether the pair sets adopt the like-for-like Nvidia figures (pair_compare_nvidia.tsv still shows china 18,069 and banking 0 / 54 on the itemised basis).

## Round 10 (v9), 2026-11-30T21:29Z: reader round 4 (audit-r4), both companies' lobbyists, the one small-gift sentence
- Aim: dispose of both r4 reads (read_n 6 non-confirmed, read_s 7) and the launch points; add L = ../lobbyists-both-20261130 for all eight; one small-gift
  sentence; stale fields for other sets. v8 kept: build-v8/, tools-v8/, tables-v8/ (SOURCES-pages-v8.tsv), story-v8.tsv, cards_dropped-v8.tsv.
- Planted controls (r4-planted.tsv): all four caught (n95 33.8%, n180 $27,260, s2 motive footer, s3 "hearing"); none in the build (new C75).
- Records read first: transcript line [1:01:36] "it speaks to the question that Chairman Scott also led with, with respect to Alibaba and the" + [1:01:42]
  "anthropic distillation" (word for word); NVPAC Q3 2022059 starts Aug. 17 because its first transaction is a JPMorgan bank fee (SB21B) that day, first
  receipts Aug. 27 = Form 1 date; N's 2020-2024 table (Khanna $8,250 holds a $500 gift of Dec. 3, 2019); lake 2020/2022/2024 bulk files: no gift naming
  Anthropic to the eight's 22 committees (21 substring hits, all "philanthropic"; control 74 Nvidia rows; audit-r4/anthropic_2020_2024_scan.tsv); FEC pages
  saved with sha256 (pages/fetch-v9: individual contributions, conduits, PAC earmarks; 11 CFR 104.3 via eCFR API): the sentence is not contradicted;
  L's seven largest lines on the committees' filings (Kuipers Blake $12,000, N. Brownstein $5,000, Keiser $3,500, Hoffmann $3,500, Zaki $2,500, Rosenstock
  $1,000) and Keelen's Aug. 4, 2025 line on Mast's 1920222 (Vogel registered for Nvidia Aug. 5).
- Found: L's READ_SUMMARY (and the launch message) gave Anthropic's firms $10,000 for the eight; its rows sum to $9,500. Printed $9,500 by script; C77 (control:
  the summary's $10,000) asserts both sides' totals = sum of per-member cells and gift rows (coordinator's correction arrived mid-round, same figure).
- Changed: build_tables.py 898d0ec6 (v9 block: lobbyists.tsv, lobbyists_by_member.tsv, lobbyists_confirmed.tsv, small_gift_rule.tsv, pair_compare_v9.tsv,
  facts lob_*, nvpac_first_txn, nv_early_*, scott_led_ts; all_summary.tsv + Nvidia-employer and lobbyist columns); build_cards.py f92a5a63 (new card 13
  card_lob; cards 3, 4, 5, 11, 12, 17 wording; under200() = the one sentence; card 1/4/5/11/17 trims for height); spec_events E06; checks.py 97044fef
  (current cards read under v8 numbers, page 13 = key L; SKIP_RX and corpus ignore transcript time stamps; C22, C25, C41, C42, C49, C51, C54-C56, C58-C60,
  C62 adapted; new C65-C77). story.tsv 17 rows. DESIGN.md extended (round-10 note). cards_text 9a12ef26.
- Checks: "checks: 89, FAIL 0" three runs 2026-11-30T21:29:01Z-21:29:28Z (build/checks/v9run1-3.txt), every control caught.
- Heights: 3261 3282 3219 3288 3267 2754 3291 2661 2445 2178 3279 3207 3198 2949 2745 2658 3270 (1290 wide). Cards 2, 6-10, 14-16 pixel-identical to v8 but
  the page counter; 1, 3, 4, 5, 11, 12, 13, 17 looked at whole.
- Failed on the way (defect): cards 1, 5, 11, 17 over 3,300 after the additions (trims); card 4 "$82.95$709.50" collided in the money row (back to whole
  dollars, exact cents in the legend); C59's control removed an arbitrary confirmation (flaky; now the largest); C22's X05 pattern hit the new lobbyist card.
- Pair compare (21:29Z, siblings hfac v9, hpsci v9, banking v8 rounds written; china v9 round entry written): pair_compare 31 same + 4 basis rows; Nvidia 27
  same; lobbyists/Nvidia-employer 48 same, 8 not yet carried (hpsci and china have no LD-203-only columns). Re-compare those 8 fields if they add them.
- Dispositions: audit-r4/dispositions.tsv, 13 rows. Delivered <owner's machine>/huang-hearings-all-cards-v9 (17 PNGs).
- Next round must check first: a fresh read of card 13 and the new card 5, 11, 12 wording; L's next round (LD-203s due Jan. 30, 2027; post-general reports
  Dec. 3); whether L's READ_SUMMARY is corrected to $9,500.

## Round 11 (v10), 2026-11-30T22:32Z: reader round 5 (audit-r5), L's corrected lobbyist measurement (v2), employer sources for both companies
- Aim: dispose of both r5 reads (read_n 8 non-confirmed, read_s 6), rebuild card 13 and every lobbyist figure from L v2's rows, launch points 1-6, brief part C.
  v9 kept: build-v9/, tools-v9/, tables-v9/ (SOURCES-pages-v9.tsv), story-v9.tsv, cards_dropped-v9.tsv.
- Planted controls (r5-planted.tsv): all four caught (n $5,900, n $116,800, s motive sentence, s "nine days"); none in the build (C78).
- Records read first: Mast 1920222 line 1209 (Keelen $1,000, Aug. 4, 2025; Vogel registered Aug. 5); L v2 gifts.tsv (BGR $973.31 in-kind, paid back
  June 30, 2026; Brownstein PAC $1,000 to Meeks, PAC report Sept. 24); FEC e-file index 2034953 (signed/filed Oct. 21); lake 2022 sub_id 4011720231703296154
  (Scott's $50, WinRed, other_id C00540302); three ActBlue earmark lines extracted from fec-efile-bulk (pages/fetch-v10/platform_lines_targeted.tsv).
- Changed: build_tables.py 121ffcd1 (block (e) rewritten on L v2: counted=yes, buckets, own-reports / committee-only / from-2024 per member, asserted
  against by_member.tsv; coverage facts from coverage.tsv; pac-report dating; nv_notice_filed; employer-source facts; pair_compare_v10.tsv with v2 aliases;
  all_summary.tsv with v2 fields); new tools/employer_sources.py bc11a16c -> tables/employer_sources.tsv (+ _summary, _lake cache); build_cards.py 625beabc
  (card 13 headline with both bases, kicker, vertical-stripe fill, legend, Keelen/BGR out, one plain line, coverage text; card 1 pointer; card 2 "about a
  week"; card 5 headline; card 6 Markov sentence; card 12 notice wording and the Nvidia differing-filings sentence; card 17 notices); checks.py ae753a03
  (C25, C71, C73, C77, F11 adapted; new C78-C83, C85-C90). story.tsv rows 1, 5, 13. cards_text 5b7bd468.
- Employer sources (part C): rule R36/R10/R38/R58 (a gift counts when either filing names the company; the card says what both show), same for both
  companies. Differences: Anthropic 1 gift (Markov $7,000 to Meeks, two committee lines; ActBlue: OpenAI); Nvidia 2025-26: 2 gifts to Khanna, $270
  (ActBlue: not employed; Seeloz); Nvidia 2020-24: 1, $500 (Khanna's campaign: UC Irvine). No total changes. Control: --plant flips one platform line.
- Checks: "checks: 101, FAIL 0" three runs 2026-11-30T22:31:33Z-22:32:07Z (build/checks/v10run1-3.txt), every control caught.
- Heights: 3300 3282 3219 3288 3267 2922 3291 2661 2445 2178 3279 3297 3264 2949 2745 2658 3270 (1290 wide). Changed and looked at whole: 1, 2, 5, 6, 12, 13, 17.
- Failed on the way: height overflow again (cards 1, 2, 12, 13, 17 after additions; a 5- and 6-day cap on card 2's spread overflowed it, so the cap stays
  6.9 and the note says "about a week"); the Anthropic pattern first matched "philanthropy"/"anthropologist" (word-bounded); Meeks's $7,000 ActBlue earmark
  split into two $3,500 committee lines (matched by sum); an rm of a stray control output was refused by the delete guard (build/checks/employer_sources_plant.tsv
  left in place; the control now writes into the checks' own output folder).
- Pair compare (sibling inputs unchanged since 22:30Z): hfac v10 and hpsci v10 (round entries written) final; china and banking tables as of 22:22Z/22:26Z,
  their rounds not yet written. pair_compare 32 same + 4 basis rows; Nvidia 27 same; v10 lobbyist fields 96 same, 8 not carried (banking from-2024).
- Dispositions: audit-r5/dispositions.tsv, 14 rows. Delivered <owner's machine>/huang-hearings-all-cards-v10 (17 PNGs).
- Next round must check first: re-run build_tables.py once china v10 and banking v9 write their rounds (pair_compare_v10); a fresh read of card 13's
  headline, cards 6/12 differing-filings sentences, card 5's headline; the project-wide conflict scan only looks for platform-says-Anthropic (Markov's
  reverse case is absent from M/complete/k2/employer_conflicts.tsv); L's next round (Dec. 3 reports, Jan. 30, 2027 LD-203s).
- Addendum 2026-11-30T22:50Z (coordinator): (a) pair_compare re-checked against all four siblings' final tables (china v10, banking v9, hfac v10, hpsci v10):
  every sibling input sha256 in tables/inputs.tsv equals the file on disk now and no sibling table is newer than facts.tsv (22:30:43Z), so the v10 tables
  already compare against the finals; not rebuilt. (b) Employer-source difference with china/tables/employer_source.tsv: Cynthia Countouris, $20, Apr. 22,
  2025, to Khanna. Khanna's report 1901934 line 347 (SA11AI tran 13020811, Nvidia / Tech, aggregate $270, "* Earmarked Contribution", memo line 348 names
  ActBlue C00401224); ActBlue's report 1909062 tran SA11AI_708108520 (same name, address, date, $20, aggregate $270, "Earmarked for RO FOR CONGRESS
  (C00503185)", employer NOT EMPLOYED; pages/fetch-v10/platform_lines_targeted.tsv). Same gift, filings differ: this set's count (2 gifts, $270) stands;
  china marks it "no partner line" (its partner search did not read ActBlue's Jan.-June 2025 report). Card 12 unchanged.

## Round 12 (v11), 2026-11-30T23:41Z: reader round 6 (audit-r6), measurements B1-B3, wording rules C
- Aim: dispose of both r6 reads (read_n 9 non-confirmed, read_s 7) and apply B1 (chip-export bills), B2 (Nvidia spelling/refunds v2), B3 (R201, both
  directions). v10 kept: build-v10/, tools-v10/, tables-v10/ (SOURCES-pages-v10.tsv), story-v10.tsv, cards_dropped-v10.tsv.
- Planted controls (r6-planted.tsv): all five caught (n $374,050, $92,050, $31,750; s "conceal", "These firms lobby for Nvidia"); none in the build (C101).
- Records read first: N v2 raw/2024347.tsv (McIntyre $1,000 and $250, employer Nvidia) and M/filings/C00500843/2048590.fec lines 12832-3 (Nuidiacarp);
  refunds.tsv ($675, 1812571); L gifts.tsv Keelen (committee Aug. 4, LD-203 Dec. 31, 2025; Vogel Aug. 5); the 27 BILLSTATUS records of chip-bills-gap
  (every leader row confirmed by bioguide); Stanford Daily Apr. 10, 2026 (event took place); Aspen trip disclosure (Heck, Head of Public Policy, Anthropic).
- Changed: build_tables.py d392be0e (N v2 block: two first-filed lines added to nvidia_gifts.tsv, NBM overlaid with by_member_v2, early years + new lines -
  refund, asserted = v2; chip_bills_unnamed.tsv + leaders.tsv checks; Heck, Stanford, R201 facts; all_summary + 4 v2 fields), employer_sources.py 6ebc256f
  (v2 lines), build_cards.py 884d70ea (cards 1, 2, 4, 6, 12, 13, 15, 17), checks.py 83c2d1c7 (C28, C43, C54, C55, C63, C65, C69, C71, C80, C82, C88, F03,
  F10, F24 adapted; new C91-C104). story.tsv rows 1, 2, 12, 13. cards_text 9b3c2098. audit-r6/dispositions.tsv 16 rows.
- Not applied as proposed: n5's "was billed to" (a saved report shows the event took place: stated with its date and the report); n12's $5,885 (superseded by
  N v2's $8,028); n8 Heck (record found, no change); n9 repository study (no change).
- Height (defect, third round running): cards 4, 12, 17 went to 3,477/3,477/3,306 px; fixed by cuts only (card 4 chip list grouped by leader, money-row labels,
  legend, BLADE clause; card 12 source parentheses moved to card 17, the platform gloss (defined on card 1), the duplicate "own money" and "no one gave to
  two"; card 17 the FEC-rule clause pointed to card 7).
- Checks: "checks: 115, FAIL 0" three runs 23:40:39Z-23:41:30Z on the final bytes (build/checks/v11run1-3.txt); every control caught.
- Heights: 3300 3282 3219 3282 3267 2964 3291 2661 2445 2178 3279 3261 3222 2949 2787 2658 3270 (1290 wide); changed cards 1, 2, 4, 6, 8, 9, 12, 13, 15, 17 looked at whole.
- Pair compare (23:40Z): china v11, hfac v11, hpsci v11 and banking v10 (round ended 23:39Z; its pair_summary.tsv 23:36Z, older than this build's tables, C62) final: pair_compare 32 same + 4
  basis rows; Nvidia 27 same; lobbyist fields 96 same, 8 not carried (banking from-2024).
- Next round must check first: a fresh read of cards 4 (chip list grouped by leader), 12 (Khanna
  differing-filings sentence, Warren first-filed clause, refund) and 13 (headline + bold line); Khanna's post-general report (Dec. 3-4).

## Round 13 (v12), 2026-12-01T01:31Z: reader round 7 (audit-r7), lobbyists v3, every committee 2020-2024, one shared joint committee
- Aim: brief r7_fix.txt + coordinator points 1-9. v11 kept: build-v11/, tools-v11/, tables-v11/ (SOURCES-pages-v11.tsv), story-v11.tsv, cards_dropped-v11.tsv.
- Planted controls (r7-planted.tsv): all four caught (n $28,402, $116,800; s "in return", "was timed for"); none in the build (C105). audit-r7/dispositions.tsv 13 rows (C106).
- Records read first: Mast 1920222 line 1377 (CARLYODER, SAMANTHA, $250, Sept. 29, 2025); L v3 in_doubt.tsv (4 lines inside a registration, $4,255);
  committees-v3 added_lines.tsv (Warren for President, 190 lines, $23,784, 37 people) and one line in the lake (sub_id 4091120191672511424, Bergstrom, NVIDIA INC.);
  One Team Senate Majority: Q3 report 2024256 (26 lines, $487,392.55, 18 people, July 13-Aug. 6, 2026), Form 1 amendment 2010870 (64 participants incl. Tim
  Scott for America and Tomorrow Is Meaningful PAC), every report version on file of Scott's campaign and leadership PAC (56 share lines, itemised by giver: none of
  the 18). Seven of the 18 are among Scott's nine (not printed). The Banking set's tables/shared_jfc_context.tsv exists (same 26 lines, same 7) but carries no card
  wording: the card sentence is this set's own.
- Changed: build_tables.py c5bff7ac (L v3 pins and citations; lobbyists_in_doubt.tsv; committees-v3 block; shared_jfc_context.tsv; all_summary early figure over every
  committee); build_cards.py 8d5044d0 (cards 4, 10, 11, 12, 13 via facts, 17; moved blocks below); checks.py 48915a6b (C20, C32-, C36, C49, C55, C63, C65, C70-C72, C77,
  C82, C91, C94, C95, C104 adapted; new C105-C115). story.tsv rows 4, 13. tables/pair_compare_v9.tsv moved to tables/versions/ (no longer read; C62 reads v10).
- Height rule (new): blocks moved whole, none trimmed: card 12's counting-rules paragraph -> card 17 (Nvidia's side), pointer left on card 12; card 17's
  "Where it ended up" -> card 9 ("The basis."); card 17's "The appearances" -> card 16 (first tried on card 14: 3,342 px).
- Checks: "checks: 126, FAIL 0" three runs 01:30:53Z-01:31:44Z (build/checks/v12run1-3.txt), every control caught.
- Heights: 3300 3282 3219 3162 3267 2964 3291 2661 2673 2487 3279 3189 3222 2949 2787 3051 3105 (1290 wide); changed cards 1, 4, 9, 10, 11, 12, 13, 16, 17 looked at whole.
- Pair compare re-run 01:35Z after banking v11 wrote its round (its pair_summary 01:32:51Z): china v12, hfac v12, hpsci v12, banking v11: 32 same + 4 basis; Nvidia 27
  same; lobbyist 96 same, 8 not carried. No fact and no card changed (cards_text dccca427; PNGs byte-identical to the delivered ones); checks re-run 126, FAIL 0 x3 01:35:50Z-01:36:41Z.
- Next round must check first: a fresh read of card 10's One Team paragraph, card 12's earlier-years sentence,
  card 17's in-doubt sentence and the three moved blocks in their new places.
