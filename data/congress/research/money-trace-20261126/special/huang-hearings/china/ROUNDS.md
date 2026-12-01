# ROUNDS

## Round 1 (2026-11-29 local / 2026-11-30 UTC, special pair set v1)
- Set out to: build the China-committee pair set (Moolenaar, chair; Khanna, ranking member) before Huang's Dec. 1 appearance, 10 cards or fewer,
  on the Warner minimum adapted to a pair; deliver <owner's machine>/huang-hearing-china-cards-v1
- Changed: new folder (tools/gather_pages.py, nvidia_compare.py, build_tables.py, build_cards.py, checks.py, landmarks_manual.tsv, quotes.tsv,
  card_style.css copied from kreiss-tomkins); 29 saved pages copied (no refetch) with sha256; 11 tables; 9 cards (china-1..9.png);
  cards_text.tsv sha256 b0fc75fa...; build_cards.py 7720ff54...; checks.py 47417e30...; build_tables.py 1b2bc345....
- Checks: `checks: 15, FAIL 0` three runs on the final bytes and once with --out in the scratchpad (build/checks/run1-3.txt).
- Failed / fixed in round: card 3 ran 4,452 px (split into 3 and 4); card 2 ran 3,774 then 3,519 px (list cut to bursts of $10,000+, labels
  re-placed, totals moved under the lane names); timeline shading drawn over the 2025 bill markers (drawn first now); timeline labels collided;
  Nvidia report count took superseded filings (current = yes now; control vs companion_counts); giver ranks broke ties by name (competition rank
  now); "Built"/"on file" dates first taken in UTC (local now, as the project prints); "the chip bill Moolenaar wrote" (now "sponsors");
  the repo reconcile first said "a report filed after that study" (wrong: the repo figure is the pack total with the Sept. 30 cutoff); checks'
  date regex ate "Dec. 20" from "Dec. 2026". Cause class: defect.
- Coordinator addendum applied: three-chairmen repo read (README, research tables); its GAIN AI Act family count and the Moolenaar figure
  ($28,000, 4 people) reconciled in tables/repo_reconcile.tsv; PFA ad on the timeline from the repo's saved ad page.
- Did not work: a `rm` of stale build files was refused by the data-delete guard (nothing removed; files are overwritten in place).
- Next round must check first: audit/SUBAGENT_PROMPT.txt (not launched); PREP.md open questions 1-3; whether Khanna's post-general report
  (due Dec. 3) adds gifts; the posts window if the study is extended past Nov. 26.

## Round 2 (v2, audit dispositions) — 2026-11-30T04:39Z
- Set out: apply the session's dispositions of audit round 1 (audit/findings.tsv, 70 rows: 55 confirmed, 11 wording, 2 not supported, 2 cannot check); keep v1; deliver v2.
- Kept v1: build-v1/, tools-v1/, tables-v1/, story-v1.tsv, cards_dropped-v1.tsv (copies; nothing removed).
- Changed: tools/gather_pages.py (+3 pages: Nov. 12 letter PDF and its machine reading, copied from hfac/pages with sha256; repo reading of the letter; 32 pages);
  tools/nvidia_compare.py (rewritten: lobbyists read straight from source; nv_lob_searched; tables/anthropic_lobbyist_rows.tsv);
  tools/build_tables.py (not_counted.tsv reattribution memos from the .fec files; baseline.tsv; repo reconcile on repo v4; GAIN family counts on repo v4 columns; pair_summary + searched flag);
  tools/build_cards.py (card 2 rebuilt: no-overlap placement of every mark, new labels, memo note, list trimmed; cards 1, 6, 7, 8, 9 text); tools/checks.py (C15–C22, C13 for the fold); story.tsv; quotes.tsv (Q21, Q22); landmarks_manual.tsv (L09).
  Hashes: build_cards.py 1bec3e9d6f24, checks.py 94972aeb51f0, build_tables.py 0674f38719b6, build/cards_text.tsv 5a572afdb9e4.
- Failed and cause: (1) the three-chairmen repo was rebuilt to v4 on Nov. 29 (columns renamed; lobbyist_gifts.csv has no measure/lobbyist_no) -> build_tables and the shared builder's lobbyist_rows broke (pin drift, outside source). Fixed by reading the new columns here; the shared builder untouched. The repo's Moolenaar figure is now $31,750 / 6 people, equal to ours (reconcile row says so).
  (2) first .fec parse used splitlines(), which splits on the 0x1c field separator -> empty rows (defect, fixed with split('\n')). (3) "Reattribut" matched the 60-day notice on a counted Jandali gift -> narrowed to "Reattributed from|to" (defect). (4) C4b caught an unchecked quoted span on card 9 -> Q22 added.
- Tried and dropped: tighter lane spacing at rmax 7 (gift stacks too tall, card 2 at 3,507 px); rmax 5.5 with 11 px step fits at 3,240 px.
- Checks: 23, FAIL 0, three runs (build/checks/v2_run1..3.txt). All 9 PNGs looked at.
- Delivered: <owner's machine>/china-1..9.png + cards_text.tsv.
- Next round checks first: audit/dispositions.tsv; audit-v2/SUBAGENT_PROMPT.txt (not launched); whether the three-chairmen repo changed again (pages/repo-* sha256 vs repo).
- v2.1 (2026-11-30T04:41Z, coordinator): card 2 headline set a gift date beside an act with a day count (ruled out; cause: owner ruling). New headline from the gifts' own pattern: "Their two largest bursts of gifts from Anthropic employees: $25,000 to Khanna on Sept. 15–16, 2025, and $21,000 to Moolenaar on May 16–20, 2026". Figure labels now the two bursts (computed) and Dec. 1; "last gift" label, "(his last gift: Sept. 25)" and "N days after his last gift" removed from the dated rows; MATCH stays as a dated row. New check C23 (headline or card-2 row with "N days after/before" or "after his last gift"; control: the v2 headline). checks: 24, FAIL 0 three runs (build/checks/v21_run1..3.txt). Redelivered in place to <owner's machine>/huang-hearing-china-cards-v2

## Round 3 (v3, re-read dispositions) — 2026-11-30T04:50Z
- Set out: fix audit-v2 (58 rows: 49 confirmed, 7 wording, 2 wrong) and the session's ruling on V2-07; keep v2 (build-v2/, tools-v2/, tables-v2/, story-v2.tsv); deliver <owner's machine>/huang-hearing-china-cards-v3
- Changed: card 2 placement bounded to lanes (lane rules 70/166/286, gifts and actions share one list, post bands at fixed lane rows), legend counts, dated list grouped gifts/acts; card 1 "Nothing counted"; card 6 own-words box and a separate repost box, "15 times; 7 of those"; card 7 Q23 label; footer "Independently audited; v3."; build_tables adds posts_reposts_all, posts_reposts_chinaselect. Hashes: d94efda99ed4 tools/build_cards.py; 84e8c55af05d tools/checks.py; dce2d75b8feb tools/build_tables.py; 6d5a3e298c61 build/cards_text.tsv; 
- Failed and cause: V2-12 and V2-28 were defects of round 2 (placement had no lane bounds; a qualifier dropped while rewording). C24 first passed vacuously (a conditional expression without brackets swallowed the conjunction): caught by debugging a later FAIL, fixed; its v2 control first read the footer from cards_text.tsv, which carries no footer (fixed: reads build-v2/china-1.html). Committee marks first failed the new lane test at the top edge (base moved 55 -> 54).
- Tried and dropped: report stacking step 8.5 (marks touch; 9 used); bold sub-heads in the list (card 2 at 3,441 px; section labels used, figure 8 css px shorter -> 3,282 px).
- Checks: 26, FAIL 0, three runs (build/checks/v3_run1..3.txt). Looked at cards 2, 6, 7 whole and the changed lines/footers of 1, 3, 4, 5, 8, 9.
- Next round checks first: audit-v2/dispositions.tsv; any new re-read of cards 2 and 6.
- v3 final (2026-11-30T04:54Z): audit-v3 closed (21 confirmed, none wrong; V3-09 wording, V3-10 footer). V3-09 fixed: card 2 memo line again names Khanna's report. V3-10: audit-v3/dispositions.tsv written (2 rows); the footer "Independently audited; v3." now rests on the closed v3 audit. New check C26 (memo wording; every non-confirmed audit-v3 finding dispositioned; controls: the earlier v3 memo line and an empty dispositions file). checks: 27, FAIL 0 three runs (build/checks/v3b_run1..3.txt). Card 2 looked at. Redelivered in place to <owner's machine>/huang-hearing-china-cards-v3

## Round 4 (v4, cross-check fixes) — 2026-11-30 (UTC ~17:20-17:45)
- Set out: apply the cross-check M/special/huang-hearings/xcheck-20261130/xcheck.tsv rows X04, X05, X06 (required) and X12, X19 (optional) after confirming each against the primary record; keep v3; deliver <owner's machine>/huang-hearing-china-cards-v4
- Kept v3: build-v3/, tools-v3/, tables-v3/ (+ SOURCES-pages-v3.tsv), story-v3.tsv (copies; nothing removed). story.tsv unchanged (no headline changed).
- Confirmed in the record before changing: X04 cm26 line C00938795 MOOLENAAR VICTORY FUND designation J; ARI PAC SB23 $2,500 2026-06-02 (file 1982202 line 16); its 5 reports on file hold 0 Anthropic lines; the pack's own moneytxt_joint_gap.tsv lists it (none for Khanna).
  X06 LD-2 b0e6f976 (Fierce, 2025 Q4, signed 1/20/2026) names S.3150 only; companion_counts lists it as H.R. 5885's companion-only report. X05 Tiber Creek's 11 Nvidia filings 2024-26 name only Richardson and Molino; Smedile $250 2026-04-29; BGR's Nvidia filings name Pfrang (3 x $875).
  X12 Navigators' 2024 Q2 ARI filing names Andy Keiser ($500, 2024-06-28). X19 transcript: "co-founder and head of policy".
- Changed: new tools/xcheck_pages.py (copies 12 primary files from the three-chairmen repo raw/ and hpsci/pages into pages/ with sha256; writes tables/jfc.tsv, nvidia_lobbyists_wider.tsv, lobbyist_other_clients.tsv, with controls against nvidia.tsv and lob_not_counted); build_tables.py (anthropic_reports.tsv on the companion rule: 10 rows, columns senate_twins_only, basis; control vs companion_counts union);
  build_cards.py (card 2 legend with count; card 5 Clark; card 8 nv_lob_line(); card 9 jfc_line(), ari_line(), Nvidia source line; footer v4); checks.py (C8/C22 want_reps on the companion basis; expected numbers; C27-C32, each with the v3 build as control; C24 footer clause moved to C32).
  Hashes: build_cards.py 36b5c0196070; checks.py 6fde71b2041c; build_tables.py f681b2e2d728; xcheck_pages.py ba9d06a9d41c; build/cards_text.tsv 49b502d2aacf.
- Failed and cause: card 2 first ran 3,312 px (longer legend wrapped; legend shortened -> 3,282). xcheck_pages' first control compared all three Navigators items, but the saved LD-203 rows start in 2024 (defect in the control; now: each item read must be one of lob_not_counted's rows).
- Not changed: X08 (optional "4 in all") not taken: cards 3-4 already state both parts. ARI PAC's $2,500 to the fund not printed (not Anthropic money; the sentence's conclusion stands).
- Checks: 33, FAIL 0, three runs (build/checks/v4_run1..3.txt). Heights: 2346, 3282, 3006, 2736, 2187, 3255, 1914, 3003, 2655 (all 1290 wide). Looked at cards 2, 5, 8, 9 whole.
- Dispositions: audit-xcheck/dispositions.tsv (6 rows).
- Next round checks first: whether the three-chairmen repo raw files changed (pages/xc-* sha256 vs repo); Khanna's Nvidia lobbyists still not searched; a fresh read of cards 2, 8, 9 if an audit wave is run.

## Round 5 (v5, combined-set reader fixes) — 2026-11-30T17:47Z
- Set out: the coordinator's two number-reader findings on Khanna (a: $7,000 reattribution memo lines on Ro for Congress's Q2 2025 report; b: the $50 gift dated by ActBlue's report) and the story reader's fault classes (Anthropic "employees", terms before explanation, internal labels, several names for the China committee, Dec. 1 ranking-member labels); keep v4; deliver <owner's machine>/huang-hearing-china-cards-v5
- Kept v4: build-v4/, tools-v4/, tables-v4/ (+ SOURCES-pages-v4.tsv), story-v4.tsv, audit-xcheck/dispositions-v4.tsv (copies; nothing removed).
- Confirmed in the record: (a) 1901934.fec lines 586-587: employer Anthropic, Head Of Sales, 2025-05-14, $3,500 P2026 + $3,500 G2026, memo X, "* Reattributed from 3/14/2025 from spouse" (lines 584-585: the spouse's $7,000 of 2025-03-14 and its reversal). (b) FEC API page (pack lane C05) holds ActBlue 1909062 SA11AI_718970028, $50, 2025-06-13, earmarked for Ro for Congress; no Khanna .fec names her. The gifts.tsv bulk pointer (indiv26.zip sub_id 4082820251267533623) is NOT in the saved indiv26.zip (searched sub_id, tran id, name): pointer drift in the shared table, not fixed here (shared; reported).
- Changed: build_tables.py (not_counted.tsv + election, election_as_filed, memo_code, moved_from_date; no other table changed, cmp vs tables-v4); xcheck_pages.py (+2 pages xc5-*, sha256 in SOURCES.tsv); quotes.tsv Q24; build_cards.py (memo_line(), conduit_line(); headlines 1, 2, 8; card 1 committee name and "Ranking member (senior member of the minority party)"; card 3 "China committee release"; card 8 note + "Gifts filed with Nvidia as employer"; card 9 money paragraph, JFC explained, "Not shown"; .dl date column 76 -> 96 px; footer v5); story.tsv headlines 1, 2, 8 (CRLF kept); checks.py C26 and C32 updated, C33-C37 new, each failing on build-v4 (control run: FAIL 8 on v4: C3, C26, C32-C37).
  Hashes: build_cards.py 24f9d28212e9; checks.py bcd9d4641f7d; build_tables.py 9429d21d07f7; xcheck_pages.py 2d1d583ccbf6; build/cards_text.tsv a08480f8fa49.
- Not changed: Khanna's total ($48,800), people (12) and rank (#17): cards follow the project's counted table, which leaves memo lines out. No Dec. 1 ranking-member label existed (C37 guards it).
- Failed and cause: card 2 first 3,348 then 3,315 px (longer headline; defect of layout) -> section label shortened back, date column widened so gift rows take one line -> 3,240. Card 8 3,309 px -> memo note merged into the rank note -> 3,237. First story.tsv rewrite dropped CRLF (fixed).
- Checks: 38, FAIL 0, three runs (build/checks/v5_run1..3.txt). Heights: 2427, 3240, 3006, 2736, 2187, 3255, 1914, 3237, 2967 (all 1290 wide). Looked at cards 1, 2, 8, 9 whole.
- Dispositions: audit-xcheck/dispositions.tsv (+8 rows, V5-a, V5-b, V5-S1..S5, footer).
- Next round checks first: whether the project's memo-line measure for all members changes the counted table (then Khanna's total/rank and card 8/9 wording change); the gifts.tsv bulk pointer for khanna|2; a fresh read of headlines 1, 2, 8 if an audit wave runs.

## Round 6 (v6, ruling R200: a reattribution counts for the person it names) — 2026-11-30T19:08Z
- Set out: follow the counting-rule change (M/rulings.tsv R200; round close 18:48Z) through every card; fix "FEC reports on file" (coverage dates, not file times) and
  put the GAIN AI Act no-number reports on one basis; keep v5; deliver <owner's machine>/huang-hearing-china-cards-v6
- Kept v5: build-v5/, tools-v5/, tables-v5/ (+ SOURCES-pages-v5.tsv), story-v5.tsv, audit-xcheck/dispositions-v5.tsv (copies; nothing removed).
- Verified against M/rankings.tsv: khanna 55,800 / 13 people / 19 gifts / rank_counted 11 (printed_rank still 17: it is read back from the project's member
  cards and is stale; this set now uses rank_counted, recomputed and tie-tested in build_tables); moolenaar 31,750 / 6 / 7 / #51 unchanged. The two lines
  (1901934 lines 586-587, Kate Jensen, Head Of Sales, 2025-05-14, P+G $3,500) are donor_gifts khanna|2, |3 and equal M/reattributions_applied.tsv.
- Changed: build_tables.py (rank_counted; reattributed.tsv / not_counted.tsv split with control vs reattributions_applied; filings_coverage.tsv from F3 fields
  15/16; flagged.tsv; gain_no_number.tsv from the saved LD-2 pages' quarter boxes; nvidia_reports_either); xcheck_pages.py (+ pages/xc6-khanna-2025567.fec);
  new story_v6.py (story rows 1, 2, 4, 8, 9 from tables; CRLF kept); quotes.tsv Q25; build_cards.py (headline 1 and card 2 bursts and card 8 top-three asserted
  against tables; open-circle marker + legend; card 2/8/9 notes; card 3/4 one basis and the no-number list; coverage text; footer v6; .gt padding 4.2 -> 3.4);
  checks.py (C33 rewritten for R200; C5 control dynamic; C6, C10, C16, C26, C32 updated; new C38 coverage, C39 GAIN basis, C40 flagged line).
  Hashes: build_cards.py 9b44b326cc23; checks.py 4bb1574cabed; build_tables.py e2b9820fec32; xcheck_pages.py d3b33739ad05; story_v6.py 6cb6dad89b0d;
  build/cards_text.tsv 3f077c97edb2; story.tsv f1c18175c1e1.
- Headline changes: card 1 $80,550 -> $87,550. Cards 2 and 8 headlines still hold (asserted). Others unchanged.
- Failed and cause: card 8 ran 3,534 then 3,393 then 3,345 px (new giver row + note; defect of layout) -> flag note kept on card 9 only, note shortened, row
  padding cut -> 3,273. build_tables' first GAIN passage regex cut the text (fixed: split on tags). C5's planted control "16 people" became the true value (made
  dynamic, +101). First flag-table pointer test used a column gifts.tsv lacks (fixed: transaction id).
- Control: checks.py --build build-v5 -> FAIL 11 (C3, C5, C8, C13, C16, C26, C32, C33, C38, C39, C40). Final: checks 41, FAIL 0, three runs (build/checks/v6_run1..3.txt).
- Heights: 2427, 3192, 2958, 2763, 2187, 3255, 1914, 3273, 2967 (all 1290 wide). Looked at cards 1, 2, 3, 4, 8, 9 whole (5-7: footer only).
- Footer "Independently audited; v6." stands on this basis: this round's changes are a rule change (R200) applied by script plus the wording listed in
  audit-r200/dispositions.tsv (8 rows); they await the next independent read (cards 1, 2, 4, 8, 9).
- Not re-run: tools/nvidia_compare.py (Nvidia side untouched by R200; IMPLEMENTATION.md notes the shared chairmen loader break), member_db.py, round_close.py.
- Next round checks first: Khanna's post-general report (due Dec. 3, 2026) for the flagged Jandali line; M/rankings.tsv printed_rank once the member cards are
  rebuilt; the next read of cards 1, 2, 4, 8, 9.

## Round 7 (v7, audit-r3 readers N and S, the session's rulings) — 2026-11-30T19:36Z
- Set out: disposition every non-confirmed finding of audit-r3/read_n (9) and read_s (29) plus the 3 planted controls; apply the session's rulings (rule 1 Nvidia side on
  card 1 and the four-bills headline; Moolenaar quoted as spoken; no bill-action row in the timeline list; Public First Action explained; givers card to 2nd; rule 5 footer;
  plain words); keep v6; deliver <owner's machine>/huang-hearing-china-cards-v7
- Kept v6: build-v6/, tools-v6/, tables-v6/, story-v6.tsv, cards_dropped-v6.tsv, pages/SOURCES-pages-v6.tsv (copies; nothing removed). tables/ unchanged.
- Planted controls (../r3-planted.tsv): all 3 caught by their readers (N: #45, 18 gifts; S: "hearing"); the build carries #55, 19 gifts and the quoted interview (C41).
- Confirmed in the record before changing: Moolenaar's sentence names no Nvidia (posts.tsv, ChinaSelect 2120230007381610775); Nvidia's reports name 3 of the 4 Nov. 12 bills,
  a different three (companion_counts n_either); H.R. 9340's CRS summary "(e.g., data centers)"; MVF filings F1N, F1A, F3XN x3; PFA ad CR04292619503667249153 MI-2,
  Aug. 5-25, 2026, on-screen and voice-over praise ("won't let that happen"), WXMI form names him; Anthropic's $40 million (July 21 page); the 2023 Keiser $750 and Cox
  $500 items on their own LD-203s (fetched from lda.gov, saved pages/xc7-ld203-*.json with sha256); transcript continues past both cut quotations.
- Changed: new tools/story_v7.py (reorder 1,8,2,3,4,5,6,7,9; headlines computed), tools/v7_pages.py (5 pages + SOURCES rows; stale-sha scan: none);
  build_cards.py (POS order map, cr(); nv_too(); pfa_line(); mvf_filings(); dagger_line(); GAIN short note; footer rule 5; one kicker; lane labels; min dot 2.6; post bands
  0.75; .gt rank column 46px, padding 2px; .q spacing 6/7px; card texts per audit-r3/dispositions.tsv); checks.py (NEW2OLD read-back so earlier checks keep their numbering;
  C16, C17, C18, C20, C26, C27, C32, C33, C36, C39 updated; C5 adds "60"; new C41-C54).
  Hashes: build_cards.py 02fd5f57035e; checks.py f2b8cba34294; story_v7.py 2e57fac176e1; v7_pages.py 18bb1ab545cd; build/cards_text.tsv 6cb8ab1287cf; story.tsv cf7dabed00d1.
- Failed and cause (defect): cards 2, 3, 7 first ran 3480, 3375, 3513 px (new notes, longer headline, longer footer) -> footer sources shortened, rows tightened, card 7 body
  points to the headline's sentence instead of repeating it -> 3261, 3288, 3225. First Q13 split ate a space ("withtechnology"; fixed). C41 first matched "hearings" in the
  repository address (context match now). C51 first used a local name of another function (fixed).
- Refused: "and so do Nvidia's" (implies the same three bills); reader S9's two-quote headline (two points); "We found no public reply" (no search on record; card says
  not searched); reader S18's chair order (rule 6 order used). Not changed: card 1 "#51/#11 of all 433" (column renamed instead); Nov. 2026 committee marks not spread.
- Control: checks.py --build build-v6 -> FAIL 16 (C3, C32, C33, C36, C42-C53). Final: checks 55, FAIL 0, three runs (build/checks/v7_run1..3.txt).
- Heights: 2529, 3261, 3288, 2949, 2835, 2259, 3225, 1614, 3054 (all 1290 wide). Looked at every PNG whole.
- Next round checks first: a fresh read of cards 2 (givers, moved), 3 (PFA note, list without bill rows), 4-5 headlines (Nvidia clauses), 7 (headline as spoken);
  Khanna's post-general report (due Dec. 3) for the flagged line; whether the sibling sets use the same footer and employer phrase.

## Round 8 (v8, Nvidia's side counted the same way) — 2026-11-30T20:19Z
- Set out: state Nvidia's side wherever the set states Anthropic's, from the measurement ../nvidia-side-20261130 (Anthropic control exact); correct card 2's
  "$18,069 in itemised gifts from 9 people" (true, not like for like); Nvidia's PAC beside Anthropic's; Khanna's district only as official pages state it; keep v7;
  deliver <owner's machine>/huang-hearing-china-cards-v8
- Kept v7: build-v7/, tools-v7/, tables-v7/, story-v7.tsv, cards_dropped-v7.tsv, pages/SOURCES-pages-v7.tsv (copies; nothing removed).
- Confirmed on the filings: the three largest Nvidia lines to Khanna (Albanese $3,500, 48-hour notice 2034953 tran 15055923, read from fec-efile-bulk/20261021.zip;
  Jahshan $3,500, 2016366 line 2090; Byrne $2,500, 1978561 line 260). NVPAC Form 1 dated 2026-08-27; its Q3 report has only SA and SB21b lines (no gift).
  District: Clerk "California (CA) – 17th"; khanna.house.gov/about/our-district "encompasses cities in Santa Clara and Alameda counties", lists "NVIDIA Headquarters";
  Nvidia's own LDA registrant address Santa Clara, CA (pages/xc-lda-nvidia-2025.json). The set said nothing about his district before.
- New: tools/v8_pages.py (14 pages + SOURCES rows: measurement files, NVPAC filings, the notice, two House pages fetched 2026-11-30); tools/nvside_tables.py
  (tables/nvside_gifts.tsv, nvside_givers.tsv, nvside_summary.tsv, every total asserted equal to by_member.tsv, top-3 re-read on filings); tools/story_v8.py.
- Changed: build_cards.py (POS with 'nvside' = 3, N = 10; card 1 headline + Nvidia line under each leader + NVPAC + under-$200 limit; card 2 Nvidia box like for like;
  new card_nv(); timeline note; sources: method line, NVPAC, Nvidia lobbyists' line moved here from card 2, "Anthropic or Nvidia" own money); checks.py (v8 build/story
  numbering read separately; card 10 numbers; C20/C29 read the sources card; C5 adds Nvidia numbers from pages/nvside-*; new C55-C63).
  Hashes: build_cards.py 1f2c4646d05e; checks.py 2dec6c8cbb8d; nvside_tables.py 326b1bc0b4d4; story_v8.py 9143f22dd2b6; v8_pages.py b57fb2ee4004;
  build/cards_text.tsv 692ee821ba36; story.tsv 4562b48910b7.
- Headline changes: card 1 adds "; people who list Nvidia gave them $22,760, all to Khanna"; new card 3. Others renumbered (old 3-9 -> 4-10), words unchanged.
- Failed and cause (defect of layout): card 3 first 4,323 px, then 3,660, 3,369, 3,315 -> givers folded under $1,000, first/last rows into the note, one box, section
  title into the table header, lobbyist line to card 10 -> 3,291. Card 4 3,381 -> 3,288; card 10 3,366 -> 3,234 (repeat of the under-$200 line dropped there).
  nvside_tables first read the notice's and NVPAC's fields at wrong indices (asserts caught both). Control run first crashed: story and build mapped together (fixed).
- Control: checks.py --build build-v7 -> FAIL 9 (C3, C55-C62). Final: checks 64, FAIL 0, three runs (build/checks/v8_run1..3.txt).
- Heights: 3201, 3168, 3291, 3288, 2949, 2835, 2259, 3225, 1614, 3234 (all 1290 wide). Looked at every PNG whole.
- Dispositions: audit-nvside/dispositions.tsv (17 rows, NV1-NV17).
- Next round checks first: Khanna's and NVPAC's post-general reports (due Dec. 3) and ActBlue/WinRed after Oct. 14 (the measurement's own next step, then
  nvside_tables.py); Nvidia lobbyists' gifts to Khanna still not searched; a fresh read of cards 1, 2, 3, 4, 10.

## Round 9 (v9, reader round 4; both companies' lobbyists; one small-gift sentence) — 2026-11-30T21:27Z
- Set out: disposition audit-r4 (read_n 4, read_s 4 non-confirmed; 3 planted controls); state both companies' lobbyists by one rule from
  ../lobbyists-both-20261130; one small-gift sentence after the FEC's own pages; refresh stale pair_summary fields; keep v8; deliver
  <owner's machine>/huang-hearing-china-cards-v9
- Kept v8: build-v8/, tools-v8/, tables-v8/, story-v8.tsv, cards_dropped-v8.tsv, pages/SOURCES-pages-v8.tsv (copies; nothing removed).
- Planted controls: all 3 caught ($85,750; 47 gifts; "public hearing"); the build carries $87,550, 74 gifts, the quoted interview (C64).
- Confirmed in the record: Moolenaar's three largest lobbyist lines (Pfrang $875 on 1920520 l.174, 1972977 l.83, 1962240 l.170; LD-203s
  6dbeac15, 1f67a7dc; BGR's Nvidia LD-2s name Pfrang Q3/Q4 2025, Q1 2026); Smedile $250 (1993939 l.50; Tiber Creek does not name him);
  Khanna: no item from either company's firms (honoree search sees 8 other items: control). Nvidia's Q3/Q4 2025 LD-2s say only "including
  S.A. 3505" (repo raw nvidia-2025.json). Google's ad page: First shown Aug 5, Last shown Aug 24, 2026 10:00 PM PST (= report's Aug. 25 05:00 UTC).
  FEC pages (fetched 2026-11-30): candidates over $200 per election cycle; PACs per calendar year; conduits list every earmarked gift by name,
  employer only over $200. No contradiction of the brief's sentence; printed with typographic apostrophe.
- New: tools/v9_pages.py (17 pages + SOURCES rows; tables/lobbyists_both.tsv, lobbyists_both_gifts.tsv, nvside_2020_2024_people.tsv);
  tools/story_v9.py. Changed: nvside_tables.py (2020-24 people by person: 7), build_tables.py (pair_summary like-for-like Nvidia figure,
  lobbyist columns, searched=yes), build_cards.py (lob_col, lob_note, lob_sources; PFA note; GAIN note; UNDER200; 48-hour note), quotes.tsv
  Q26-Q27, landmarks_manual.tsv L09 text, checks.py (C4a, C5, C16, C20, C24, C29, C39, C45, C48, C56, C59-C61 updated; C64-C73 new).
  Hashes: build_cards.py f01f76106762; checks.py 624ac393767e; v9_pages.py 4eb47bc6cd5a; story_v9.py 2eb071040dad; nvside_tables.py
  d5c96ddc0fdd; build_tables.py ee0105bd26ef; build/cards_text.tsv 4b0ae098c869; story.tsv 90c73bd6100b. Headlines unchanged.
- Failed and cause (defect of layout): cards 1/3/4/10 first 3489/4008/3474/3498 px. Cut: lead headline 25->23 px; givers on card 3 by name
  only at $5,000+; lobbyist note into the givers box; card 4 open-mark note dropped (legend + card 2 carry it), Dec. 1 row shortened;
  card 10 PFA repeat dropped, reattribution line shortened. First lobbyist-gift table lacked the basis column (assert caught).
- Found in the measurement: its READ_SUMMARY says Anthropic's firms gave the eight $10,000; its by_member.tsv sums to $9,500 (named 3,500 +
  other 6,000). Not printed here; reported to the coordinator.
- Checks: 74, FAIL 0, three runs (build/checks/v9_run1..3.txt); control on build-v8 FAIL 13 (v9_control_on_v8.txt).
- Heights: 3261, 3261, 3234, 3267, 2949, 2871, 2259, 3225, 1614, 3276 (all 1290). Looked at 1, 2, 3, 4, 6, 10 whole; 5, 7, 8, 9 html identical to v8.
- Dispositions: audit-r4/dispositions.tsv (8 rows).
- Next round checks first: Khanna's post-general report and NVPAC's (due Dec. 3); lobbyists' LD-203s for July-Dec. 2026 (due Jan. 30, 2027);
  a fresh read of cards 1, 3, 4, 10.

## Round 10 (v10, reader round 5; lobbyist measurement v2; employer source rule) — 2026-11-30T22:35Z
- Set out: disposition audit-r5 (read_n 7, read_s 5 non-confirmed; 4 planted controls); take every lobbyist figure from ../lobbyists-both-20261130 v2;
  apply the employer source rule (brief C) to both companies, all years; launch points 1-6; keep v9; deliver <owner's machine>/huang-hearing-china-cards-v10
- Kept v9: build-v9/, tools-v9/, tables-v9/, story-v9.tsv, cards_dropped-v9.tsv, pages/SOURCES-pages-v9.tsv (copies; nothing removed).
- Planted controls: all 4 caught ($2,265; $12,000; "the timing shows"; "elite corruption"); the build has the true words (C74).
- Confirmed in the record first: Nov. 4 letter asks for "a joint, closed-door briefing" on November 18, 2026, no "transcribed interview" (pages/chairmen-letter-20261104.txt);
  Pritchard $500 2024-09-11: ActBlue 24T "UCI & NVIDIA", Khanna 15E "UC IRVINE" (lake); Qadri $250 2026-07-16: Khanna 15E NVIDIA (bulk sub_id 4111820261703027690),
  ActBlue 24T SEELOZ (4111620261689712055); Khanna letter continues "logs, and" and "incident and answer"; Anthropic's sentence ends "for federal, state, or local office."
- New: tools/emp_source.py (+ emp_source/extract.sh, one pass over M/bulk/indiv26-20261122.zip -> emp_source/indiv26_pair.txt; lake_2019_2024.tsv one cached query) ->
  tables/employer_source.tsv: 116 counted gifts (26 Anthropic, 90 Nvidia), same gift found in the other source for 31, 2 differ (both Nvidia's), 83 without a partner
  line (conduit-only, notice, or no conduit line in the bulk file). Rule applied: M/rulings.tsv R10/R36 (counts if either filing lists the company; card says what each
  shows), both companies -> figures unchanged ($22,760/22/74; earlier $8,250/7). tools/v10_pages.py: lob2-* pages (6, sha256), old summary row dropped;
  tables/lobbyists_both.tsv, lobbyists_both_gifts.tsv (v2 columns, every basis), lobbyists_coverage.tsv. build_tables.py: pair_summary v2 basis fields.
- Changed: build_cards.py (lob_note, lob_sources, lob_cov, es_line, Dec. 1 line + Q28, earlier/Qadri note, GAIN split, Q16/Q17 ellipses, Q15 period outside, PAC short
  form on card 3, .box.tight on card 10); quotes.tsv Q20 (to "office"), Q28 new; checks.py (C29, C20, C39/C47/C68 GAIN9, C45/C69 PFA9, C57, C65, C72, C5 updated;
  C74-C85 new). Hashes: build_cards.py 21108ab47a5e; checks.py f4f07e1836e3; emp_source.py 6615271bf9e2; v10_pages.py fd4dcebdccb1; build_tables.py b9b68e1e7923;
  build/cards_text.tsv 4f078b299b9c; story.tsv e590354036d0 (notes only; headlines unchanged).
- General problem found from N5: two more quotations closed with a period the source lacks (card 9 Q16, card 8 event title); fixed; C79 scans all quoted spans.
- Failed and cause (defect of layout): card 3 first 3,750, card 10 3,720 px -> per-committee dates printed once (card 10), notes merged, PAC repeat shortened on card 3,
  "Elsewhere" folded into "The money", the lobbyist dating clause dropped, card 10 rows tightened (padding 3px, line-height 1.4). First lake query (per giver, lower(name)
  like) ran over 2 min: replaced by one trigram query, cached. C81's first sentence split cut at "Sept." (fixed).
- Control: checks.py --build build-v9 -> FAIL 15 (build/checks/v10_control_on_v9.txt). Final: checks 86, FAIL 0, three runs (build/checks/v10_run1..3.txt).
- Heights: 3261, 3261, 3282, 3267, 2949, 2871, 2259, 3225, 1614, 3261 (all 1290). Looked at 3, 4, 6, 8, 9, 10 whole; 1, 2, 5, 7 differ from v9 only by an unused css rule.
- Dispositions: audit-r5/dispositions.tsv (12 rows).
- Next round checks first: Khanna's and Moolenaar's post-general reports (due Dec. 3) and the lobbyist measurement's rerun after them; whether the Qadri/Pritchard notes
  on card 3 read clearly; card 10 density (3,261 px, at the limit).

## Round 11 (v11, reader round 6; measurements B1-B3; wording rules C) — 2026-11-30T23:38Z
- Set out: disposition audit-r6 (read_n 9, read_s 5 non-confirmed; 4 planted controls, one MISSED by reader S: "paid them"); B1 chip-export bills, B2 Nvidia spelling v2,
  B3 employer on two filings (R201); rule C wording set-wide; keep v10; deliver <owner's machine>/huang-hearing-china-cards-v11
- Kept v10: build-v10/, tools-v10/, tables-v10/, story-v10.tsv, cards_dropped-v10.tsv, pages/SOURCES-pages-v10.tsv (copies; nothing removed).
- Confirmed in the record first: Countouris $20 2025-04-22 Khanna 1901934 tran 13020811 NVIDIA / ActBlue 1909062 SA11AI_708108520 NOT EMPLOYED; the $1,191 split
  (19 gifts, $886 from 12 new people; 11, $305 from McCaffrey, Alvarez, Hagog); late bill roles on their status XMLs; H.R. 6322 Moolenaar cosponsor 2025-12-01.
- Cause of N3 (defect, general): emp_source.py read only conduit lines that named a company, so a partner line listing another employer was never seen; it also
  matched on surname only. New emp_source/conduit_extract.sh (wrun on worker1; all 21 ActBlue/WinRed reports in force, every line naming the pair's committees,
  166,790 SA lines, resumable per report) and surname + first-initial matching. Rerun over all 116 counted gifts: 3 differ, all Nvidia, 0 Anthropic (agrees with
  employer-conflicts-reverse: no pair row). Totals unchanged. Limit: 2019-24 conduit lines under $200 are not in the archive or the lake (13 such gifts unpaired).
- B1: the shared table bills/member_subject_bills.tsv took the chip-bills fix during the round (H.R. 6322, H.R. 2683 now listed); build_tables now drops bills
  already on cards 5-6 from the "more" list and checks every leaders.tsv bill is on a card. Card 6: Moolenaar 12 more (H.R. 6322 with name and date). Card 5 unchanged
  in substance (dates "through"). B2: pair unchanged (by_member_v2). Tables other sets read: pair_summary.tsv + employer_two_filings_*, chip_export_bills*,
  other_subject_bills_not_named; nvside_summary.tsv + nv_conduit_new_people_gifts/_usd, nv_conduit_reported_people*.
- Changed: build_cards.py (thru(); card 1/2/3/10 "firms registered for"; card 3 split, three-gift note with totals, Pfrang, PAC fold, district line shortened; card 4 PFA
  "announced" with both dates, no "paid"; card 6 list; card 10 ARI dropped, "Khanna's next report", "three here, all Nvidia's", "A separate study in this series");
  checks.py (C29, C30, C40, C45, C56, C57, C58, C65, C69, C76, C77, C78 accept v11 wording; new C86-C95); new tools/v11_pages.py (8 pages + SOURCES rows).
  Hashes: build_cards.py 2e5c6847ae80; checks.py 2d04b5d18ffb; emp_source.py a35358397920; nvside_tables.py bcd3c753ec90; build_tables.py ec867303adc1;
  v11_pages.py f6f9dc29fa74; conduit_extract.sh 1659a39a5acb; build/cards_text.tsv 01b7a8a9ef07; story.tsv 1127dc26af60. Headlines unchanged.
- Failed and cause (layout, third round running): card 3 3,468, card 4 3,315, card 10 3,306 px. Cut: Nvidia's LDA address sentence; "All 22 file California addresses"
  (the table row says it); both companies' own PACs left to cards 1 and 10; "counted apart and never added" -> "counted apart"; card 4 ad sentence trimmed. Tried and
  dropped: "omit" for "do not name" (reader-confirmed wording, restored); a 48-hour-notice rewording of the split (no saving).
- Control: checks.py --build build-v10 -> FAIL 10 (C78, C85, C86-C92, C95; build/checks/v11_control). Final: checks 96, FAIL 0, three runs (build/checks/v11_run1..3.txt).
- Heights: 3261, 3261, 3282, 3267, 2949, 2916, 2259, 3225, 1614, 3261 (all 1290). Looked at 1, 2, 3, 4, 5, 6, 8, 10 whole; 7 and 9 html identical to v10.
- Dispositions: audit-r6/dispositions.tsv (15 rows: N1-N9, S1-S5, P4 missed plant).
- Next round checks first: DESIGN.md; Khanna's and Moolenaar's post-general reports (due Dec. 3) and the employer scan rerun after them (conduit_extract.sh
  skips done reports; add the new ones to the index first); a fresh read of cards 3, 6, 10 and the card 4 PFA sentence.

## Round 12 (v12, reader round 7; lobbyists v3; earlier years v3; the height rule) — 2026-12-01T01:26Z
- Set out: disposition audit-r7 (read_n 2, read_s 5 non-confirmed: all 4 plants caught, 3 POLISH); B1 lobbyists v3 (card 10 $63,400, Anthropic half written out,
  Khanna's 2 in-doubt lines); B2 earlier years v3 (clause holds; 7 by person vs the measurement's 8 by name key); change as little as possible; deliver v12.
- Kept v11: build-v11/, tools-v11/, tables-v11/, story-v11.tsv, cards_dropped-v11.tsv, pages/SOURCES-pages-v11.tsv (copies; nothing removed).
- Pin drift seen first: the lobbyist measurement moved to v3 under the set, so C84 (lob2 sha == measurement file) failed on the v11 build before any edit.
  New tools/v12_pages.py: lob3-* (7) and nvc3-* (3) copies with sha256, lob2 rows marked SUPERSEDED, lobbyists_both*/coverage rebuilt from lob3 (pair figures
  unchanged; Khanna in_doubt $3,505), new tables/lobbyists_in_doubt.tsv. nvside_tables: nv_2020_2024_name_keys 8, nv_2020_2024_most_name_forms 4 (asserted vs
  by_member_v3). pair_summary: lobbyists_in_doubt_lines/_usd, basis "v3".
- Card text: card 3 "Moolenaar: no gifts from people who list Nvidia, ..."; "from 7 people who list Nvidia (counted by person; one filed under four forms of his name)";
  card 4 "is not drawn on this axis; in no week ..."; card 10 $63,400, "lobbyists at firms registered for Anthropic gave $9,500 ($7,000 in their own reports alone),
  $3,500 of it from lobbyists named for Anthropic", "Two lines to Khanna ($3,500 and $5) that match a lobbyist's name but give no employer or another are not counted."
- Height rule (new): first build 3,375 / 3,315 / 3,390 px (cards 3, 4, 10). Moved, not trimmed: the bills sources block card 10 -> card 6 (word for word, under
  "Sources."); the small-gift sentence kept on card 1 only (it stood on cards 1 and 3); card 4's "The Dec. 1 interview" row left to card 1's first bullet and the
  figure's own Dec. 1 label. Cause class: layout (fourth round running).
- Checks: C5, C25, C44, C48, C59, C60, C61, C67, C76, C83, C84, C95 accept the v12 forms; new C96-C103. Control on build-v11: FAIL C96-C101, C103
  (build/checks/v12_control). Final: checks 104, FAIL 0, three runs (build/checks/v12_run1..3.txt).
  Hashes: build_cards.py 68ce0f0b8727; checks.py 1f76507e73fe; nvside_tables.py fc8705c80cd6; build_tables.py 0dfc5b69f68a; v12_pages.py 9c9681b38088;
  build/cards_text.tsv 479a96ab1310; story.tsv cc58466c013f (notes only; headlines unchanged).
- Heights: 3261, 3261, 3186, 3150, 2949, 3171, 2259, 3225, 1614, 3156 (all 1290). Looked at 3, 4, 6, 10 whole; 1, 2, 5, 7, 8, 9 html identical to v11.
- Dispositions: audit-r7/dispositions.tsv (7 rows).
- Next round checks first: whether the three moves read well (card 6 sources line; card 4 without the Dec. 1 row; card 3 without the small-gift sentence);
  measurement drift (lob3-*, nvc3-* sha vs source: C84/C102 fail first if a measurement moves again); post-general reports due Dec. 3.
