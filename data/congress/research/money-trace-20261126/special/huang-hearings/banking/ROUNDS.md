# ROUNDS: Banking pair hearing cards

## Round 1 (2026-11-30T04:13Z; Nov. 29 evening America/Chicago)
- Set out: an 8-card set for Scott (chair) and Warren (ranking member), Senate Banking, Huang hearing Dec. 3, 2026; tables; checks with controls; PNGs to Downloads.
- Changed: new folder special/huang-hearings/banking/ (tools/build_tables.py 4cc140ed, tools/build_cards.py d0e2164a, tools/checks.py 887b1cb3, tools/card_style.css copied); pages/ (24 saved files + SOURCES.tsv, 56 rows with sha256); tables/ (15); story.tsv; cards_dropped.tsv; build/banking-1..8.
- Failed and why: (a) Warren negative first matched "ANTHROP" as a substring and found 6 lines (Philanthropy...) in her filings: defect; fixed to a whole-word match, and checks.py keeps the substring count as a control. (b) Senate count asserted 100 but rankings.tsv has 101 S rows (candidate elsayed): defect; candidates left out. (c) card 4 at 3,522 px: two-row control table folded into a note. (d) checks false positives: committee id digits, the $200 itemisation threshold, a quoted defined term, "<line" matching "<li": fixed in checks.py.
- Tried and dropped: lake.fec_itcont_2026 for the Warren control (stale at April 2026 ingest; control fails).
- Result: checks: 56, FAIL 0. Heights 2,010–3,195 px.
- Next round must check first: new FEC reports (fund Oct.–Dec. 2026; NRSC memo lines) and rerun build_tables.py; whether a Dec. 10 Lutnick notice exists; the audit (audit/SUBAGENT_PROMPT.txt, not launched).
- Resumed after an expired login (coordinator, 2026-11-30): found SOURCES.tsv, story.tsv, cards_dropped.tsv, DATA.md, PREP.md, ROUNDS.md already on disk; added audit/SUBAGENT_PROMPT.txt (not launched); one wording fix on card 5 (dropped "links in the sources table"); rebuilt, recaptured, checks: 56, FAIL 0; PNGs delivered to /home/kevin/Downloads/huang-hearing-banking-cards-v1/.

## Round 2 (2026-11-30T04:33Z): audit v1 applied (52 findings: 39 confirmed, 12 wording, 1 wrong)
- Set out: fix all 13 non-confirmed findings in a v2; keep v1 (build-v1/, tools-v1/, tables-v1/, story-v1.tsv); deliver to /home/kevin/Downloads/huang-hearing-banking-cards-v2/.
- Changed: tools/build_tables.py 68a78c28, tools/build_cards.py 64256431, tools/checks.py b99eefd2; new tables scott_all_reports_check, nrsc_jfc_attrib, anthropic_reports_either, blade_original; audit/dispositions.tsv (13 rows); story.tsv v2; SOURCES.tsv 79 rows (NRSC filing and Scott's 21 other reports referenced in place).
- The wrong finding (BK1-31, cause: rule not applied, a defect): v1 counted reports by the Senate number only; the project's companion rule counts a report naming the House version. S. 4456 went 2 -> 8, S. 4281 4 -> 5, S. 3150 1 -> 2; 6 -> 10 distinct reports.
- Wording findings: card 2 headline (gifts bracket) rewritten on the letter -> hearing -> bill thread, four sponsors of both parties named; card 3 headline no longer implies the money reached the NRSC, and the NRSC's own memo lines (none of the nine) are stated; Scott quoted, not "owes"; Punchbowl dropped; Axios verbatim only; ellipses on cut quotations; machine-transcript label; names and employer as filed; periods printed; Scott 22-report test tabled.
- The coordinator's message cited some ids one off (BK1-25, 36, 41, 42, 45); dispositions use the finding ids in findings.tsv (26, 35, 39, 38, 44), matched by content.
- Result: checks: 71, FAIL 0, three runs on the final bytes; every v2 check has a control (most against the v1 build). Heights 2,235–3,240 px. All 8 PNGs looked at whole.
- Next round must check first: audit-v2/SUBAGENT_PROMPT.txt (short re-read of changed elements, not launched); new FEC reports (fund Oct.–Dec.; NRSC September+ memo lines).

## Round 3 (2026-11-30T04:46Z): audit v2 applied (22 rows: 19 confirmed, 1 not supported, 2 wording) and the session's NRSC ruling
- Set out: v3; keep v2 (build-v2/, tools-v2/, tables-v2/, story-v2.tsv); deliver /home/kevin/Downloads/huang-hearing-banking-cards-v3/.
- Changed: tools/build_tables.py 0664060e (NRSC direct gifts, AnthroPAC sending date, agreement table; pair_summary gains the party-committee columns), tools/build_cards.py b1ae9eca (new card 4; stable card keys), tools/checks.py f7b9ee3f (cards addressed by key; 12 new checks with controls); pages/axios-amodei-banking-rendered.txt (sha256 ba760f9e...); SOURCES.tsv 110 rows; audit-v2/dispositions.tsv (5 rows).
- BK2-13 (not supported; cause: a paraphrase taken for source text, a defect): the Axios lines with Warren's own words were already saved in the project; copied and quoted, unsupported sentence removed.
- Session ruling: the NRSC lines would have pushed card 3 to 4,083 px (limit 3,300), so they are their own card 4, "Separate from the $75,000". Applying the same test to every 2026 NRSC report found two more of the nine giving it directly (Ziegler, Lofgren), so the card shows all three ($118,600) and AnthroPAC ($15,000, dated Aug. 6 by its own report per R199; NRSC receipt Aug. 26 beside it). The project tables agree line for line in both directions.
- Result: checks: 83, FAIL 0, three runs. Heights 1,971–3,240 px; 9 cards.
- Next round must check first: a short re-read of card 4 and the card 7 Axios line; whether the session wants the 31 other Anthropic-named NRSC lines (memo lines from other joint committees) counted anywhere.

## Round 4 (v4, 2026-11-30 UTC): audit v3 applied
- Set out to: apply audit v3 (BK3-13, 14, 16, 18, 21, 26, 27; 23 other findings confirmed) and the session's ruling on BK3-13; keep v3 (build-v3/, tools-v3/, tables-v3/, story-v3.tsv).
- Changed: tools/build_tables.py 842bebdd (nrsc_nine_via_other_jfc.tsv; nrsc_direct.tsv gains how_filed; 6 new facts), tools/build_cards.py dbc75a0e (card 4 wording, NRSC explainer, computed memo-line line; card 3 sources; card 7 Axios; card 9 NRSC method item; footer v4), tools/checks.py bbeb2d78 (7 new checks with controls on the v3 build; footer check moved to v4); audit-v3/dispositions.tsv (7 rows).
- Card 4 computed line: 17 memo lines, five of the nine (Ehrlich 7, Lofgren 7, Edwards-Appell 1, Lin 1, Ziegler 1), 9 parent committees, $292,486.63 as filed, none from the Tim Scott Victory Fund; 14 other Anthropic-named lines are other people's (31 = 17 + 14).
- Name rule: first name plus surname; a hyphenated surname as filed matches either part (the NRSC files Appell as EDWARDS-APPELL, the fund as APPELL with middle EDWARDS).
- Footer basis (BK3-26): "Independently audited; v4." is carried because the v4 changes are wording plus one computed line that audit v3's own search established (its BK3-13 note lists the same 17 lines and five people); the check recomputes them from the filings. A fresh audit is owed if any later change goes beyond that.
- Failed and cause: the new "no straight on any card" check first failed its control because of a doubled regex escape inside a heredoc (defect); fixed. Card 9 still said "Straight to the NRSC" (caught by reading the PNG); renamed "To the NRSC (card 4)".
- Result: checks: 90, FAIL 0, three runs. Heights 2,256 / 3,240 / 2,844 / 2,382 / 2,664 / 2,979 / 2,592 / 2,199 / 2,547 px.
- Next round must check first: whether each memo-line parent is a registered joint committee (taken from the "JFC ATTRIB" memo text, not checked against registrations).
