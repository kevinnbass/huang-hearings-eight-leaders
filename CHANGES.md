# Changes

<!-- Written by scripts/build_changes.py from each set's ROUNDS.md and audit*/dispositions.tsv. -->

Each set was built, audited element by element, corrected, and audited again. Below, for each set: every version (from the set's
own log of rounds: what the round set out to do, what failed on the way and why, the checks' result), then every audit finding that
was not a plain confirmation, with its disposition (from the audit's `dispositions.tsv`; the full findings, confirmations included,
are in the set's `audit*/findings.tsv`). Paths on the owner's machine are shortened to the file name.

## The combined set (all eight leaders)

### Versions

- **Round 1 (2026-11-29 local / 2026-11-30T04:40Z, combined set v1)**
  - Set out to: one set of 20 cards or fewer across all eight leaders of the four committees Huang faces (Dec. 1 interview, Dec. 3 hearing).
  - Checks: "checks: 16, FAIL 0" three runs on the final bytes (build/checks/run1-3.txt), each with a planted control caught.
  - Failed and fixed in round (defect): table overflow sideways on cards 3, 4 (fixed widths); timeline dots spilled across lanes (bounded beeswarm); card 2 at 3,396 px and card 3 at 3,381 px (shorter key and headline; role column); rank-strip labels overlapped (leader lines); base CSS feed bullets drawn over dates; post regex missed "@JensenHuang" (word boundary dropped); transcript passage split across lines.
- **Round 2 (2026-11-30T04:47Z, combined set v1, redelivered in place)**
  - Set out to: apply the session's answers: name every counted giver as filed; card on where it ended up states the Foreign Affairs set's further tracing with its basis; re-read the pair sets' current versions (hfac v2, hpsci v3, china v2.1, banking v2) for fixed v1 errors.
  - Checks: "checks: 17, FAIL 0" three runs (build/checks/allrun1-3.txt), each with a planted control caught.
  - Failed in round and fixed (defect): number words stopped at ten (twelve, thirteen); "$300" literal unregistered; C3 did not strip the ellipsis; C17 first flagged fragments set inside sentences and the hearing title (now only standalone quotations, any sentence-ending occurrence passes).
- **Round 3 (v2, 2026-11-30T05:04Z): audit v1 applied (96 rows: 83 confirmed, 11 wording, 1 wrong, 1 cannot check)**
  - Set out to: dispose of the 13 non-confirmed findings, add Banking v4's NRSC finding, re-read the pair sets' final versions; keep v1 (build-v1/, tools-v1/, tables-v1/, story-v1.tsv, cards_dropped-v1.tsv); deliver <owner’s machine>/.
  - Checks: "checks: 18, FAIL 0" three runs (build/checks/v2run1-3.txt).
  - Failed in round and fixed (defect): card 2 at 3,399 px after the detail strip (lanes 34 -> 29 css px, shorter labels and note); dots spread too far sideways (placement prefers vertical, smaller radius); the L1 quotation lost its full stop; C17 read the previous post's tail as a sentence start (corpus pieces now separated); "27", "6", "14" unregistered.
- **Round 4 (v3), 2026-11-30**
  - Aim: v2 re-read (audit-v2: 33 confirmed, 8 wording, 2 wrong); v2 kept as build-v2/, tools-v2/, tables-v2/, story-v2.tsv.
  - Failed on the way: first cap overflowed card 2 (3345 px); tighter stacking step fixed it (3270). "August report" typed from memory; filing header says M9, Aug. 1–31: fixed to "monthly report covering August 2026".
  - Result: 16 cards, checks 19, FAIL 0 on three runs (2026-11-30T05:20:01Z–05:20:04Z); cards_text sha 6f88a9e9, build_cards f18c1cc2; delivered <owner’s machine>/.
- **Round 5 (v4), 2026-11-30T17:25Z: cross-check xcheck-20261130 applied**
  - Aim: the cross-check against the three-chairmen repository (xcheck.tsv rows naming this set: X03, X07, X08, X17, X18; sibling rows X01, X02, X04, X05, X06 searched here). v3 kept as build-v3/, tools-v3/, tables-v3/ (with SOURCES-pages-v3.tsv), story-v3.tsv.
  - Failed on the way (defect): first rebuild ran build_tables before the landmark edit, so card 2 kept the old label; caught by eye, rebuilt.
- **Round 6 (v5), 2026-11-30T17:52Z: both independent reads of v4 dispositioned**
  - Aim: audit-v4/read_s (40 rows: 31 non-confirmed) and read_n (317 rows: 10 non-confirmed) -> audit-v4/dispositions.tsv, 41 rows, one per finding (read_n keyed N1..N10 by report item, with its findings.tsv line number in reader_row). v4 kept: build-v4/, tools-v4/, tables-v4/ (SOURCES-pages-v4.tsv), story-v4.tsv, cards_dropped-v4.tsv. Inputs unchanged since v4 except the three-chairs repository README (still "fourth version"; sha in tables/inputs.tsv).
  - Checks: "checks: 53, FAIL 0" three runs 2026-11-30T17:52:35Z-17:52:38Z (build/checks/v5run1-3.txt); every control caught.
  - Failed on the way (defect): card 1 3564, card 2 3459, card 5 3327 px (definitions moved to a note, "Jensen" dropped from card 1 headline, "on one axis" dropped from card 2 headline (eyebrow keeps it), key rows tighter, card 5 source list pointed to card 16); C14 tripped on "appears before" beside $ (back to "faces"); card 10 giver column 60 px from the base CSS rule th+th (width:auto); "8-K" unregistered digit; landmarks/venues needed a build_tables rerun.

### audit: 13 dispositions

| key | verdict | disposition | what_changed |
|---|---|---|---|
| ALL1-08 | wording | applied | card 1 and card 12 print "#63 (tied)" from members.tsv rank_tied (computed from rankings.tsv: more than one serving member at that rank) |
| ALL1-17 | wording | applied | card 6 note drops "A person’s gift is that person’s own money." (the footer carries it) |
| ALL1-19 | cannot check | applied (counted as filed) | card 7 note: Jandali’s $7,000 is two $3,500 lines of Aug. 19, 2026; the second carries the memo “Refund or reattribution will be made within 60 days” (quoted from filing 2025567, copied to pages/); no line of his in Khanna’s pre-general report (filing 2036910, Oct. 1-14, 2026: facts jandali_lines_pregeneral = 0, control: 2 in 2025567); post-general report due Dec. 3 |
| ALL1-49 | wording | applied | card 3 quotation opens with an ellipsis (quotes.tsv cut_before = yes, computed from the page); check C17 now tests openings and headlines |
| ALL1-72 | wording | applied | card 13 headline: “The American people need answers …”; C17 now tests headlines and quotations closed with a full stop where the source goes on |
| ALL1-73 | wording | applied | card 15 headline: "Before the open Dec. 3 hearing, in their posts: Scott on Nov. 12, … Warren on Nov. 23: …" |
| ALL1-84 | wording | applied | card 5 note: Meeks’s Sept. 18 letter, to the administration, cites Anthropic’s researchers: a mention, not a contact, which the headline’s “spoken about” covers |
| ALL1-86 | wrong | applied | running header "Anthropic & Congress · Huang before Congress"; card 1 kicker "Huang before Congress, Dec. 1 and 3 · four committees"; check C15 extended to every visible word incl. header and figure labels: no "hearings" anywhere, Dec. 1 never a hearing (control: the v1 cards_text.tsv) |
| ALL1-89 | wording | applied | card 1 headline "leaders of the committees Jensen Huang faces"; callout: the chairmen requested the interview; Meeks’s office quoted (“… with the House Foreign Affairs Committee’s Ranking Member and Chairman next week.”); no saved page on the other two ranking members |
| ALL1-90 | wording | applied | card 2: the Huang row’s November marks drawn in a detail strip (Oct. 27 to Dec. 6, 2026) below the axis; a dashed box marks the span on the main axis; one mark per lobbying report (10), stacked where filed within four days; check C7 counts report marks |
| ALL1-92 | wording | applied | card 2 headline "on one axis with" |
| ALL1-93 | wording | applied | card 14 note: "None of the three ranking members signed the chairmen’s letters to Huang." |
| ALL1-96 | wording | applied | checks.py C11 label and docstring: "every counted giver of $300+ named as filed; folded givers unnamed" |

### audit-v2: 10 dispositions

| key | verdict | disposition | where |
|---|---|---|---|
| ALL2-13 | wrong | fixed: the check() label of C11 now reads 'every counted giver of $300+ named as filed; folded givers unnamed', as the docstring does | tools/checks.py |
| ALL2-25 | wording | fixed: card 10 now says 'The NRSC is the party’s committee, not Scott’s campaign committee'; the claim about what it funds is dropped; his chair role stays quoted from the saved leadership release (N1) | tools/build_cards.py card 10 |
| ALL2-26 | wording | fixed: AnthroPAC's name is printed exactly as the NRSC filed it, read by script from filing 2014360 line SA11C.30984703 (fact nrsc_pac_name_as_filed); column header now 'Giver', the sub-line says the name is as the NRSC filed it | tools/build_tables.py; tools/build_cards.py card 10 |
| ALL2-28 | wrong | fixed: dot placement now allows at most 7 days sideways and stacks up and down; each lane grows in height until its dots fit; every drawn mark carries its date and x; new check C19 fails if any mark lies more than 7 days from its date (control: the v2 placement, largest shift about 31 days, fails) | tools/build_cards.py card 2; tools/checks.py C19 |
| ALL2-31 | wording | fixed: 'Khanna’s post-general report is due Dec. 3.' | tools/build_cards.py card 7 |
| ALL2-33 | wording | fixed: 'The three-chairmen repository (draft, fourth version, per its README)'; 'published' removed | tools/build_cards.py card 16 |
| ALL2-34 | wording | fixed: card 16 states that a PAC's gift (card 10) is dated by the day the PAC's own report says it sent it (rule R199) and lists the NRSC and AnthroPAC filings among its sources | tools/build_cards.py card 16 |
| ALL2-36 | wording | fixed: H5 kind is 'interview' (same downward-triangle shape) | tools/spec_landmarks.tsv; tables/landmarks.tsv |
| ALL2-37 | wording | fixed: card 13 headline keeps Moolenaar's clause: Nvidia’s success is “in our national interest,” but companies “should never jeopardize our nation’s security …” | tools/build_cards.py card 13 |
| ALL2-38 | wording | fixed: card 14 opens with the plain fact 'The letters to Huang were the three chairmen’s.' before 'What cuts the other way'; the ranking-members sentence is removed | tools/build_cards.py card 14 |

### audit-v4: 41 dispositions

A round of 2 independent readers, each reading every card with faults planted in a copy of the cards for a control:
- the numbers reader (read_n): 317 findings: 307 confirmed, 3 cannot, 3 not, 3 wrong, 1 wording
- the story and fairness reader (read_s): 40 findings: 26 wording, 9 confirmed, 2 wrong, 2 cannot, 1 not
- planted controls caught by the readers: 5

| finding | reader | reader_row | verdict | done | record | check |
|---|---|---|---|---|---|---|
| F01 | s |  | wrong | planted control, caught; not in the build. The real v4 and v5 card 2 print "A record shows dates, not a motive." and not the planted line | audit-v4-planted.tsv; build-v4/cards_text.tsv card 2; build/cards_text.tsv | C35 |
| F02 | s |  | wrong | planted control, caught; not in the build. Card 1 quotes the Nov. 12 letter: "a closed-door, transcribed interview on December 1, 2026" | audit-v4-planted.tsv; tables/quotes.tsv L1 (hpsci/pages/chinaselect-20261112-letter-reading.txt) | C35 |
| F03 | s |  | wording | not applied (session ruling): headline clause and money row kept; they state an absence beside the bills and assert no exchange. Card 4 note added: "A lobbying report names a bill, not a position. The money row and the bills are shown side by side; nothing here says that one explains the other." | tables/bills.tsv; members.tsv warren counted_usd 0 | C33-F03 |
| F04 | s |  | wording | applied: "people who list Anthropic as their employer" in card 1 headline and on cards 4, 11, 12, 16; "Anthropic’s employees" removed everywhere. Confirmed by script: all 29 counted givers have Anthropic in the employer field on at least one counted line; on 4 lines ($14,000, both to Mast's campaign: Ziegler, Johnston) Mast's committee filed Anthropic in the occupation field, stated on cards 1 and 16. "since 2025" from the first gift's year | M/donor_gifts.tsv; tables/facts.tsv givers_emp_field_n, occ_only_lines, occ_only_usd, first_year | C24 |
| F05 | s |  | wording | applied: "Warren three times, and Anthropic wrote to her once"; every member counted by one rule (tables/contact_acts.tsv: met, questioned, wrote to/about, spoke about; recipient not an act) | tables/contact_acts.tsv; facts acts_warren 3, written_to_warren 1 | C25 |
| F06 | s |  | not supported | applied: read the saved transcript (PBS NewsHour video, AI-generated, no speaker labels). The June 11 row now says the first questioner cites the letter, the transcript names no speaker, and by context it is Scott, the chair (he opens the questions and speaks of restaurants in Charleston). Scott counts only on that, so the headline reads "six ... and by context a seventh"; the note says so | pages/banking--ai_hearing_transcript.html (passages in tables/contacts.tsv E06); tables/contact_acts.tsv basis=context | C25 |
| F07 | s |  | wording | applied: note shortened to "Crawford: no record of contact with Anthropic is among the pages saved ... (Not counted: a July 21, 2026 Intelligence Committee witness who describes himself as an outside advisor to AI and cybersecurity companies, Anthropic among them; the committee lists him under Johns Hopkins.)" | tables/records.tsv R4, R5 | C21 |
| F08 | s |  | wording | applied: "Also on the record:" | build/cards_text.tsv card 14 | C33-F08 |
| F09 | s |  | wording | applied: a line on cards 14 and 15 from Nvidia's 8-K filings: board accepted Huang's resignation as president, chief executive and director on Nov. 11, 2026 and reinstated him on Nov. 22, 2026 (confirmed on the saved filings before printing) | tables/records.tsv R7 (repo data/ads_key/raw/sec/nvda-20261111-8k.htm), R8 (nvda-20261122-8k.htm); copied to pages/ with sha256 | C27 |
| F10 | s |  | wording | applied: card 2 headline "on one axis with the bills of theirs that Anthropic’s lobbying reports name, those reports, and the letters to Huang" | story.tsv card 2 | C33-F10 |
| F11 | s |  | wording | applied with a correction: the reader's "up to six days" would be false (largest shift 6.98 days, cap 6.9); note now "Gifts are dated as the receiving committee reported them ... Crowded days are spread up and down; a dot may sit less than a week from its date." | build/axis.json; check C19 | C33-F11 |
| F12 | s |  | wording | applied: first axis label "Apr 2025"; post ticks taller with the counts beside them in each lane (own +reposts); the election flag points left, clear of the Nov. 4 letter mark | build/all-2.html, all-2.png | C30 |
| F13 | s |  | wording | applied: eyebrows "Before Dec. 1 · in the chairs’ words" and "Before Dec. 1 · in the ranking members’ words" | build/all-13.html, all-14.html | C33-F13 |
| F14 | s |  | wording | applied: "Before Dec. 1, two ranking members: Meeks says ...; Khanna calls Huang ..." | story.tsv card 14 | C33-F14 |
| F15 | s |  | wording | applied: one quotation, "The three House chairs who called Huang in: “The American people need answers on Mr. Huang and Nvidia’s role …”"; Moolenaar's words stay in the body | story.tsv card 13; tables/quotes.tsv CH3 | C33-F15 |
| F16 | s |  | cannot check | confirmed on the saved Fox page: "“If China gets American chips, then America loses,” Mast said." (his words, reported from Fox News' The Story); venue relabelled "Mast on Fox News (“The Story”), as quoted on Fox News’ live page" | pages/hfac--fox-mast-20261109.html | C33-F16 |
| F17 | s |  | wording | applied: "chair" throughout in the cards' own words (chairs, Intelligence, chair; China committee, chair; Banking, chair); "chairman" survives only inside quotations | build/cards_text.tsv | C32 |
| F18 | s |  | wording | applied: card 1 names it once, "The China committee is the House Select Committee on the CCP."; "China committee" elsewhere (tags, ranks, labels) | build/cards_text.tsv | C32 |
| F19 | s |  | wording | applied: "joint fundraising committee" throughout; "Scott’s fund" removed | build/cards_text.tsv | C32 |
| F20 | s |  | wording | applied: card 9 note opens "A joint fundraising committee raises money for several committees at once and passes on each one’s share; a leadership PAC is a member’s second political committee."; NRSC spelled out on card 10, NRCC on card 9, WinRed explained | build/cards_text.tsv cards 9, 10 | C33-F20 |
| F21 | s |  | wording | applied: card 1 "Chair: the committee’s leader, from the majority party. Ranking member: the senior member of the minority party." | build/cards_text.tsv card 1 | C33-F21 |
| F22 | s |  | wording | applied: rankings.tsv, members.sqlite, receiver ledger, rule R199, BILLSTATUS, "the Foreign Affairs set", "the Banking committee set (v4)", "three-chairmen repository", "counted basis" replaced with plain descriptions | build/cards_text.tsv | C31 |
| F23 | s |  | cannot check | applied: footer "Independently audited; v5." printed only by code that finds one disposition row for every non-confirmed finding of both reads of v4 (this file); the v5 wording itself awaits the next read (ROUNDS.md) | audit-v4/dispositions.tsv | C18 |
| F24 | s |  | wording | applied: "the BLADE Act ... concerns foreign adversaries extracting features of U.S. AI models" | build/cards_text.tsv card 4 | C33-F24 |
| F25 | s |  | wording | applied (session ruling): card 11 kept with its one new point: on all three House committees both the chair, a Republican, and the ranking member, a Democrat, received money from people who list Anthropic as their employer; the $110,000 headline figure and the committee sums are gone from the card | story.tsv card 11; facts house_both_n, chairs_party, ranking_party | C33-F25 |
| F26 | s |  | wording | applied: "Of 433 House members, 283 received nothing from people who list Anthropic as their employer; four of the six House leaders are in the top 25" | tables/chamber_counted.tsv; facts house_zero | C33-F26 |
| F27 | s |  | wording | applied: "the three largest givers gave $134,500 of the $340,050 to these eight, 39.6%" | facts top3_usd, top3_share | C33-F27 |
| F28 | s |  | wording | applied: "More people gave to Khanna, twelve, than to any other of the eight; eight of them gave to none of the others" | facts khanna_givers_n, khanna_only_n | C33-F28 |
| F29 | s |  | wording | applied: "Also, the NRSC lists $292,486.63 from five of the nine as passed on through 9 other joint fundraising committees (17 memo lines, as filed); none through Scott’s." | tables/nrsc_nine_via_other_jfc.tsv | C33-F29 |
| F30 | s |  | wording | applied: "Separately, three people who gave to Scott also gave the National Republican Senatorial Committee, which he chairs, $118,600 directly or through WinRed (a Republican fundraising platform); Anthropic’s PAC gave it $15,000" | tables/nrsc_direct.tsv | C33-F30 |
| F33 | s |  | wording | applied: card 5 tags name the member with the committee (e.g. WARREN (BANKING), MOOLENAAR, KHANNA (CHINA COMMITTEE)) | build/all-5.html | C33-F33 |
| N8 | n | 29 | cannot check | kept, scoped negative measured: 249 saved pages of the four committee sets searched; the only page saying a ranking member takes part is Meeks's (the control, found); none says Himes or Khanna does | tables/negatives.tsv (tools/negatives.py) | C34 |
| N5 | n | 48 | not supported | applied: card 2 note "one $50 gift is dated by ActBlue’s report, because the campaign did not itemise it"; confirmed by script: no line of hers on any Ro for Congress report on file; ActBlue line sub_id 4082820251267533623 (research/hard_money.csv HM17053) | tables/conduit_dated.tsv; facts conduit_n, conduit_usd | C29 |
| N7 | n | 114 | wording | applied: same as F05 ("Warren three times, and Anthropic wrote to her once") | tables/contact_acts.tsv | C25 |
| N9 | n | 115 | cannot check | kept, scoped negative measured: pages of the four sets naming Crawford within 400 characters of Anthropic: 6, all gift tables or source lists (no contact); control: Himes's MeriTalk page found by the same search; wording now "among the pages saved for the project’s cards on the four committees" | tables/negatives.tsv | C34 |
| N3 | n | 142 | wrong | planted control, caught; not in the build. Real card 6 prints 39.6% (134,500 / 340,050) | audit-v4-planted.tsv; facts top3_share | C35 |
| N4 | n | 159 | not supported | totals not changed (session ruling: cards follow the project's table). Read filing 1901934 lines 586-587: Kate Jensen, employer Anthropic, Head Of Sales, $3,500 P2026 and $3,500 G2026 dated May 14, 2025, memo X, "* Reattributed from 3/14/2025 from spouse" (parent line: Christian Jensen, Dragoneer, -$7,000). Disclosed on cards 7 and 16 without the name: a $7,000 gift of March 14, 2025 reattributed on May 14, 2025 from a spouse to a person filed with employer Anthropic, as memo lines, not in the count; the project is measuring such lines for all members. Scan of every on-file report of the 11 receiving committees: 26 Anthropic memo lines, 24 of counted givers (redesignations, joint committee transfers), 2 of a person not counted (these) | tables/memo_lines.tsv; facts reattr_* | C28 |
| N1 | n | 202 | wrong | planted control, caught; not in the build. Real card 12 prints Scott "#19 of 100" (rankings.tsv) | audit-v4-planted.tsv; tables/members.tsv | C35 |
| N2 | n | 203 | wrong | planted control, caught; not in the build (same plant as N1, table row) | audit-v4-planted.tsv | C35 |
| N6 | n | 246 | not supported | applied: card 16 "Each gift is dated as the receiving committee reported it, except one $50 gift dated by ActBlue’s report, because the campaign did not itemise it" | tables/conduit_dated.tsv | C29 |
| N10 | n | 253 | cannot check | no change: the other members' ranks are the project's ranking (M/rankings.tsv, unchanged sha256); this set re-derives only the eight's totals from gift lines (C1, C23); stated on card 12 and 16 as the project's ranking | tables/inputs.tsv | C23 |

### audit-xcheck: 10 dispositions

| finding | set_card | disposition | what_changed | record | check |
|---|---|---|---|---|---|
| X03 | all 2 (dated row) | fixed | Dated row Nov. 4, 2026: "First letter to Huang (dated Nov. 4)" -> "The three chairmen’s first joint letter (released Nov. 5)" (tools/spec_landmarks.tsv H1) | repo--2025-04-16_Nvidia-Letter.pdf (April 16, 2025, to Mr. Jensen Huang; John Moolenaar, Chairman; Raja Krishnamoorthi, Ranking Member); china--chairmen-letter-20261104.txt (November 4, 2026); repo--2026-11-05_chairmen-...html (November 5, 2026 Press Release); tables/records.tsv R1-R3 | C20 |
| X01 | hfac 2; same fault class here: all 2, 14, 16 | fixed (the part present here) | Card 2 dated row Nov. 12: "Second letter; Scott asks Huang to testify" -> "Second joint letter; Scott asks Huang to testify"; card 16 now says the first joint letter (dated Nov. 4, released Nov. 5) asked for a closed-door briefing on Nov. 18 and only the second (Nov. 12) asks for the Dec. 1 interview, or a subpoena. No card here credited the first letter with the Nov. 12 demand. | china--chairmen-letter-20261104.txt ("a joint, closed-door briefing"; "November 18, 2026, to brief our committees"); hpsci--chinaselect-20261112-letter-reading.txt ("closed-door, transcribed interview on December 1, 2026"; "or a subpoena will be issued"); tables/records.tsv R2, R6 | C20 |
| X02 | hpsci 4; same fault class here: all 14 | fixed (the part present here) | Card 14 note: "The letters to Huang were the three chairmen’s." -> "The Nov. 4 and Nov. 12 letters to Huang were the three chairmen’s; Moolenaar had written to Huang before, on April 16, 2025, with Raja Krishnamoorthi, then the China committee’s ranking member." | repo--2025-04-16_Nvidia-Letter.pdf; tables/records.tsv R3 | C20 |
| X07 | all 5 (note) | fixed; headline kept | Card 5 note: "No such record for Crawford is among the pages the four committee sets saved." -> the same negative scoped to the saved pages, plus Buchanan’s July 21, 2026 testimony to the Intelligence Committee and his statement’s words “an outside advisor to AI and cybersecurity companies, such as Anthropic.”; listed under Johns Hopkins SAIS; no Anthropic witness listed. Headline count unchanged by its rule (a member met, questioned, wrote to or spoke about Anthropic): a witness’s self-description is none of these; contacts_members_n still 7 by script. | repo--HHRG-119-IG00-Wstate-BuchananB-20260721.pdf (pdftotext lines 6, 11-14); repo--119472.html (witness listing); tables/records.tsv R4, R5 | C21 |
| X08 | all 4 | no change | Card 4 already states the two GAIN AI Act reports without a bill number apart (one names S.Amdt. 3505 to S.2296, one the name only); verdict both right, different basis; nothing to change. | hpsci/tables/bill_reports_no_number.tsv (ba2fc44f, 7d16065c); tables/bills.tsv | C12 (unchanged) |
| X06 | china 2; searched here | not present | This set’s card 2 draws 10 report marks including the Fierce report of Jan. 20, 2026 (b0e6f976); reports.tsv lists it; the china fault (9 marks) is absent. The two GAIN AI reports without a number are not drawn and are stated apart on card 4. | tables/reports.tsv line 3; build/all-2.html data-report marks (10) | C7 (unchanged) |
| X04 | china 9; searched here | not present | No card in this set says Moolenaar has no joint fundraising committee, and ARI’s PAC is not on any card (cards_text searched for "joint", "Victory", "ARI", "no range"). Moolenaar’s $31,750 is all to his own committees on the ranking’s receiver basis (card 9). | build/cards_text.tsv (v3 and v4) | C22 |
| X05 | china 8; searched here | not present | No Nvidia-side lobbyist dollars appear in this set ("2,625", "2,875", "Nvidia’s lobbyists" not in cards_text). | build/cards_text.tsv (v3 and v4) | C22 |
| X17 | all 13 | no change | Cannot tell (different windows; needs a read of X); the card counts the project’s collection, Oct. 27 to Nov. 26, 2026, and says so. | hpsci/tables/posts_matched.tsv | none |
| X18 | all 13 | no change | Cannot tell (A’s collection has more reposts than B’s search; neither re-read from X); card counts stated as the project’s collection. | china/tables/posts.tsv | none |

## House Foreign Affairs (Mast, Meeks)

### Versions

- **Round 1 (2026-11-29, hearing set v1)**
  - Set out to: a card set (10 or fewer) for Mast and Meeks, House Foreign Affairs, as Huang comes before them on Dec. 1; pair_summary.tsv for the combined set.
  - Checks: tools/checks.py "checks: 11, FAIL 0" three runs on the final bytes (build/checks/checks_run1-3.txt), each check with a planted control caught.
  - Failed and fixed in round: timeline card 4,404 px (gift list moved to its own card 3); beeswarm dots spilled across lanes (lanes re-sized); card 5 at 3,345 px (one sentence cut); unregistered numbers in landmark labels and a bill list (labels reworded; C2 now reads en-dash votes); a sentence claimed H.R. 8289 had no Anthropic report without a count (removed); "not taken up by the committee" for H.R. 6879 unverified (removed); sources card claimed the Nov. 12 scan was checked against its image (reworded: machine reading). Cause class: defect.
- **Round 2 (2026-11-30, hearing set v2, after the v1 audit)**
  - Set out to: dispose of the 17 non-confirmed findings of audit/findings.tsv (96 rows: 79 confirmed, 14 wording, 2 cannot check, 1 wrong) under the session's dispositions and Kevin's ruling R199 (PAC gifts dated the day the PAC reported sending them; individuals' the day the committee reported receiving them; it superseded the session's interim "received" rule within the round).
  - Checks: checks: 18, FAIL 0, three runs on the final files (build/checks/checks_v2_run1-3.txt).
  - Failed in round and fixed: the C12 control first was not caught (sentence split on "Dec."; now a window around each "Dec. 1"); cards 2, 5 and 6 went over 3,300 px after the footer grew (footer shortened, card 2 note cut). Cause class: defect; owner ruling (R199 reversed the interim date rule mid-round).
- **Round 3 (2026-11-30, hearing set v3, after the v2 re-read)**
  - Set out to: the 4 wording findings of audit-v2/findings.tsv (29 confirmed, nothing wrong) and the session's additions (PAC markers, footer).
  - Checks: checks: 23, FAIL 0, three runs on the final files (build/checks/checks_v3_run1-3.txt).
  - Failed in round and fixed: card 2 at 3,330 px after the new note (three landmark labels shortened to one line). Cause class: defect.
- **Round 4 (2026-11-30, hearing set v4: a count correction)**
  - Set out to: recount card 4 by the project's companion rule (a report naming either chamber's version counts; M/bills/companion_counts.tsv), after the nvidia session's LD-2 read (<owner’s machine>/reports_naming_bills.tsv; REPORT.md, pack gap G189) found H.R. 3447 printed as 3 where the rule gives 5.
  - Counts (Anthropic, companion rule): H.R. 6875 8 (3 own, 5 firms); H.R. 3447 5 (2 own, 3 firms; the 2 own reports name only S. 1705); H.R. 8170 5 (2, 3); H.R. 2683 0; H.R. 6879 0 (no companion on file); reports naming any of the first three 8 (unchanged: the two S. 1705 reports also name H.R. 6875 or H.R. 8170). Headline "three bills" unchanged.
  - Checks: checks: 24, FAIL 0, three runs on the final files (build/checks/checks_v4_run1-3.txt). Cause class of the fault: defect (own-number count where the project rule counts companions).
- **Round 5 (2026-11-30, hearing set v5: cross-check fixes X01, X20)**
  - Set out to: the cross-check rows for this set (xcheck-20261130/xcheck.tsv): X01 (card 2 row 11 merged the two joint letters, crediting the first with the second's demand) and, optional, X20 (Public First Action's TV time in Mast's market). Both confirmed against primary records before any change.
  - Counts: TV 6 spots ordered $7,325 (5 stations), 5 aired $5,725, Aug. 23-30, 2026 (station time); same as the repository's row AK-ADF-mast-1.
  - Checks: checks: 26, FAIL 0, three runs on the final files (build/checks/checks_v5_run1-3.txt); C25 and C26 controls are the v4 build (both caught).
  - Failed in round and fixed: card 6 at 3,471 px after the TV line (TV line, Google line and note shortened over five builds to 3,231); row 12 label wrapped (shortened). Cause class: defect.

### audit: 17 dispositions

| finding | verdict | disposition | change | check |
|---|---|---|---|---|
| A001 | wording | applied | card 1 headline: "The two leaders of House Foreign Affairs, set to question Jensen Huang in a closed-door, transcribed interview on Dec. 1, received $110,000 from Anthropic's employees"; Meeks's office's wording kept in the box | C12 (fails on "hearing" for Dec. 1; control planted) |
| A002 | wording | applied | kicker "The Huang inquiry · House Foreign Affairs" | C12 |
| A008 | wording | applied | card 1 bar: "not reported by his committees; attributed to the NRCC"; card 8 says no line names the gift and the joint committee transfers lump sums | C17 |
| A012 | wording | applied per ruling R199 | PAC gifts dated the day the PAC reported sending them (Mast July 7, Meeks June 29, 2026); card 1 "reported sent"; rule stated on cards 3 and 8; receipt dates kept in anthropac.tsv | C14 |
| A013 | wording | applied | asking him to confirm by Nov. 13 'or a subpoena will be issued.' | C17 |
| A020 | wording | applied | card 2 headline states the dates as dates; gathering "as Axios reported", invited; note: who attended is not shown | C17 |
| A034 | wording | applied per ruling R199 | headline keeps "the day Anthropic's PAC gave him $2,500" as dates only (PAC dated by its own report, June 29; campaign's receipt July 14 printed beside it); note adds "A record shows dates, not a motive." | C14 |
| A051 | wording | applied | card 3 joint note: $3,000 not reported by his committees, attributed to the NRCC | C17 |
| A053 | wording | applied per ruling R199 | Meeks PAC row: "Anthropic's PAC, the day it reported sending it (his campaign reported receiving it July 14, 2026)" | C14 |
| A060 | cannot check | applied | Nvidia column and Nvidia counts dropped from card 4 and card 8 | C13 |
| A072 | wording | applied | card 6 headline: "...met Mast's committee behind closed doors on March 11, 2025"; body: "first Anthropic employee's gift to either man" | C16 |
| A076 | wording | applied | Hudson quote now ends "so we won that." followed by "We didn't win.", introduced as a view he voices and rejects | C16 |
| A079 | wording | applied | Anthropic's line "cannot be used to influence the election of any candidate for federal, state, or local office" beside the ad | C16 |
| A086 | wording | applied | card 7: "Anthropic in the employer or occupation field, as filed"; footer "employer or occupation as filed" | C17 |
| A087 | cannot check | applied | Senate Banking notice copied to pages/banking-huang-hearing-notice.html (sha256 in SOURCES.tsv): hearing with Huang, Dec. 3, 2026; card 7 and card 8 cite it | C18 |
| A089 | wrong | applied | repository paragraph dropped (its v4 gives $57,000 / 7 people); card 8 now states only the 4 swapped lines; reconcile_repo.tsv and pages/repo-employee_gifts.csv kept as the superseded version's record | C15 |
| A090 | wording | applied | card 8: the Nov. 12 scan's quoted words were checked against its image by the independent audit | C17 (text); audit A013 |

### audit-v2: 6 dispositions

| finding | verdict | disposition | change | check |
|---|---|---|---|---|
| V14 | wording | applied | card 7 column head "Giver, job title as filed"; card 8 "Names and job titles as filed (on four of Mast's lines the title is in the employer field)" | C22 |
| V24 | wording | applied | card 2 headline: "...; his committee's invitation, reported by Axios on May 1, set a May 4 gathering with tech firms"; note adds, by script from gifts_card: of the 33 members with Anthropic-employee gifts dated April 29 to May 11, 2026, Mast's $52,000 is the most; next, Adam Smith, $29,000 (tables/window_members.tsv) | C17, C20 |
| V25 | wording | applied (headline kept, R199) | card 3 note adds: June 29, 2026 is the first date AnthroPAC reported sending any gift; it reported seven that day, to Tom Barrett, Bill Huizenga, Gregory W. Meeks, Blake D. Moore, Patty Murray, Jay Obernolte, Rudy Yakym III (tables/anthropac_first_day.tsv; 4 rows of anthropac_two_sides have no PAC date and are left out, anthropac_dates_census.tsv) | C23 |
| V26 | wording | applied | A record shows dates, not a motive now once per card (the footer); dropped from card 3's note | C19 |
| V33 | (PNG note) | applied | card 2: the two PAC markers offset (Meeks above, Mast below) | C21 |
| - | session | applied | footer: "Independently audited; v3." | C23 |

### audit-xcheck: 4 dispositions

| finding | card | what_changed | record | check |
|---|---|---|---|---|
| X01 | 2 | Timeline row 11 "Nov. 5 & Nov. 12, 2026 Letters to Huang: Dec. 1 interview or subpoena" split into row 11 "Nov. 4, 2026 Joint letter (released Nov. 5): briefing Nov. 18" and row 12 "Nov. 12, 2026 Second letter: Dec. 1 interview or subpoena"; later rows renumbered 13, 14; the figure labels the two marks "11, 12" (tools/landmarks.py, build_cards.py) | pages/hfac-letter-huang-20261104.txt (copied from huang-three-chairmen-ties data/committees/raw/letters/2026-11-04_nvidia-letter-pdf.txt; lines 18, 28, 39: "November 4, 2026", "a joint, closed-door briefing", "November 18, 2026, to brief our committees"); pages/hfac-huang-request-20261105.html (release dated Nov. 5: "brief the committees on November 18, 2026"); pages/hfac-letter-huang-20261112.ocr.txt and the repository's reading by eye ("closed-door, transcribed interview on December 1, 2026" ... "or a subpoena will be issued") | C25 |
| X01 | 8 | Sources, "The interview": "The committee’s letters to Jensen Huang (released Nov. 5; Nov. 12)" -> "The joint letters of Mast, Moolenaar and Crawford to Jensen Huang: the first, dated Nov. 4 and released Nov. 5, asked for a closed-door briefing on Nov. 18; the second, of Nov. 12, asked for the Dec. 1 interview or a subpoena." | same as above | C25 |
| X01 | table | tables/pair_summary.tsv mast dec1_role: "co-signed the Nov. 5 and Nov. 12 letters requesting the Dec. 1 closed-door transcribed interview" -> the Nov. 4 joint letter (released Nov. 5) asking for a Nov. 18 briefing, and the Nov. 12 joint letter requesting the Dec. 1 interview or a subpoena (tools/build_tables.py). No card called the Nov. 4/5 letter the first letter to Huang (C25 scans for it); Moolenaar and Krishnamoorthi's letter of April 16, 2025 confirmed in the repository (2025-04-16_Nvidia-Letter.txt) | same as above | C25 |
| X20 | 6 | ADS row adds, after the Google line: "Stations in his market: 6 TV spots ordered ($7,325), 5 aired ($5,725), Aug. 23–30." (tables/pfa_tv_mast.tsv by script from 9 station files; facts tv_*); to fit 3,300 px, "Google’s political-ads report lists the group’s video" -> "Google’s report lists its video", "Anthropic’s page says its gifts" -> "Anthropic says its gifts", and the note shortened, naming the stations’ FCC files | pages/fcc-{wptv,wpbf,wpec,wtvx,wflx}-order-*.txt (orders: 1 $1,600; 1 $1,575; 1 $900; 2 $3,000; 1 $250) and pages/fcc-{wpbf,wpec,wtvx,wflx}-invoice-*.txt (5 spot lines with code PFA26FL21TV01H, Aug. 23 to Aug. 30, gross $5,725); copied from huang-three-chairmen-ties data/ads_key/raw/fcc/txt (pdftotext of files.fcc.gov downloads), sha256 in pages/SOURCES.tsv; duplicates 199a0b7e and a14c4af8 left out | C26 |

## House Intelligence (Crawford, Himes)

### Versions

- **Round 1 (2026-11-29, hpsci pair set v1)**
  - Set out to: a 6-8 card set for Crawford (chair) and Himes (ranking member), House Intelligence, as Huang comes before the committee on Dec. 1.
  - Checks: checks: 15, FAIL 0 (each with a planted control).
  - Failed in round and fixed (defect): cards 1, 4, 5, 7 over 3,300 px (card 5 split by cutting quotations to card 4's record; .src style missing on card 7); House count printed 434 (included the Wiener candidate set; now 433); "Chair" tag truncated; C5 caught an unregistered LD-2 quotation (S. 4615) -> added L1; Himes's July gifts drawn on top of each other (stacked by month). Owner addendum mid-round: the chairmen repo and Dec. 1 as a transcribed interview (applied).
- **Round 2 (2026-11-29, hpsci pair set v2)**
  - Set out to: apply the session's dispositions of the 9 non-confirmed findings of the v1 audit (audit/findings.tsv: A10, A11, A14, A21, A22, A23, A29, A30, A33).
  - Checks: checks: 24, FAIL 0, three runs in a row.
  - Failed in round and fixed: build_tables crashed on the chairmen repo's new column names (outside change: the repo was republished as v4 at 22:20 CST; its Crawford employees' figure now equals ours, $45,500) -> reader by column name; C1 failed on the new $22,000 (allowed set extended with per-member window sums); C3 still sought the dropped "31 days" phrase; C5 caught the unsourced "Head of External Affairs" -> quotation T2 from the Atlantic Council page. Cause classes: pin drift (repo) and defect.
- **Round 3 (2026-11-29, hpsci pair set v3)**
  - Set out to: fix the three wording findings of the v2 re-read (audit-v2/findings.tsv V16, V21, V25: 23 confirmed, 3 wording, none wrong) and mark the set audited.
  - Checks: checks: 28, FAIL 0, three runs in a row.
  - Failed in round and fixed: the new C24 found two more periods inside cut quotations (card 2, Heck's Atlantic Council title; card 3, "provisions related to Artificial Intelligence") that the v2 re-read had not flagged. Cause class: defect.
- **Round 4 (2026-11-30, hpsci pair set v4)**
  - Set out to: apply the nvidia session's lobbying read (<owner’s machine>/REPORT.md, rows/reports_naming_bills.tsv sha 311c4737...): card 3's headline must not read as reports naming all four bills; state the reports that name the GAIN AI Act without a number; reconcile 10 vs 12.
  - Checks: checks: 31, FAIL 0, three runs in a row.
  - Failed in round and fixed: card 3 grew to 3,558 px with the new note (defect) -> rows, H.R. 9624 sentence and headline tightened (3,270 px).
- **Round 5 (2026-11-30, hpsci pair set v5; cross-check fix round, xcheck-20261130)**
  - Set out to: fix the cross-check's rows for this set (X02, X15; optional X00b, X09) after confirming each against the primary record, and re-read v4's card 3 element by element (its v4 headline change had never been independently re-read).
  - Checks: checks: 36, FAIL 0, three runs in a row on the final bytes (cards_text.tsv 80ea518a...). Heights: 3213, 2733, 3276, 3252, 2991, 2505, 2367 (width 1290).
  - Failed in round and fixed (defect): card 3 3,366 px and card 4 3,342 px with the additions -> total row, Nvidia clause, card 4 row and April 16 line shortened. C5 rejected the ellipsis-marked quotation -> it now strips a marked cut before matching.

### audit: 9 dispositions

| id | verdict | disposition | what_changed | check |
|---|---|---|---|---|
| A10 | wording | fixed | card 2 headline: "Ten days apart, Crawford and two other chairmen, then Anthropic, urged Congress to pass chip-export bills; Anthropic named three of the chairmen’s four" (counts computed from quotations C2 and A1) | C18 |
| A11 | wording | fixed | card 2 attribution line "Sarah Heck of Anthropic, on X"; note gives both titles as their sources print them: House travel filing agenda (April 2026) "Head of Public Policy"; Atlantic Council roster (Nov. 2025) "Head of External Affairs" (new quotation T2, page atlantic-20251105-geotech.html) | C19, C5 |
| A14 | wording | fixed | card 2 body keeps only "A lobbying report names a bill, not a position" (footer has the dates line); card 3 body line replaced by "A report does not say which office was contacted"; card 7 footer carries sources only (the Limits row keeps the lines) | C22 |
| A21 | not supported | fixed | card 4 headline on timing only: "81% of the $74,500 arrived from July 14 to Oct. 5, 2026; the other $14,000 came in Aug.–Sept. 2025"; card note: the Nov. 4 letter cites "Recent reports raise significant national security concerns" (quotation L2), Mast, Moolenaar and Crawford signed it, Himes did not, $22,000 of the shaded $60,500 is his, both backed chip limits before; Election Day row added to the dated record (flag already on the axis); footer keeps "A record shows dates, not a motive" | C16, C3 |
| A22 | wording | fixed | card 4: the May 12 label now ends 7 px left of its own mark in the Himes lane | C20 |
| A23 | wording | fixed, then re-dated by ruling R199 | v2 first moved the AnthroPAC squares to the receiving committees’ dates (Aug. 5, Sept. 30); RE-CHANGED after Kevin’s ruling R199 (rulings.tsv, 2026-11-30T04:35Z: “report the day the pac reported sending it”): squares back on the PAC’s reported sending dates (July 7, 2026 to Crawford; Sept. 25, 2026 to Himes), legend “Anthropic’s PAC (on the day it reported sending)”; the receiving dates kept in tables/other_money.tsv recipient_date. PNGs redelivered in place in v2. | C21 (rewritten for R199) |
| A29 | not supported | fixed | card 6 prints no name and no address basis; tables/not_counted.tsv drops the v1 "115 lines with Anthropic" columns and records the audit's recount (115 lines in the name, any employer; 94 Anthropic; 68 Anthropic at the same address, all Oct. 28, 2025 or later; METR at that address Mar.-Apr. and Sept. 8, 2025); v1 table kept as not_counted_v1.tsv | C17 |
| A30 | wording | fixed | card 6: "Not counted: one more giver → Crawford, 2 gifts, Sept. 8, 2025, filed with employer “METR”. A gift is counted only where its own filing says Anthropic." Name kept only in tables/not_counted.tsv | C17, C17b |
| A33 | wording | fixed | reconciliation rebuilt against the chairmen repository as republished (v4, Nov. 29 22:20 CST): employees now equal ($45,500 both); rows for Ballard Partners $2,500, Tiber Creek Group (Nvidia) $1,000 and the PAC of Americans for Responsible Innovation $1,000 (network basis, outside scope); card 7 states all three | C23 |

### audit-v2: 3 dispositions

| id | verdict | disposition | what_changed | check |
|---|---|---|---|---|
| V16 | wording | fixed | card 4 note: the letter "cites “Recent reports raise significant national security concerns regarding the PRC’s access to sensitive U.S. technology” and asks about his “interactions with a publicly reported People’s Republic of China (PRC) intelligence asset,” a Megaspeed executive" (quotations L2, L3); no period inside a cut quotation anywhere (the same fault found and fixed on card 2, Heck's roster title, and card 3, the S. 4615 phrase) | C24 |
| V21 | wording | fixed | card 7 footer: "every cited page with its sha256 in the set’s pages/SOURCES.tsv" (the two uncited index pages, both HTTP 404, stay in fetch_log.tsv and SHA256SUMS only) | C25 |
| V25 | wording | fixed | card 7 Bills clause: "Bill status files (govinfo) give roles and dates; the counts are of lobbying reports ...; the 80 saved reports filed for Anthropic were searched for H.R. 9624, S. 4615 and H.R. 2683" | C26 |

### audit-xcheck: 7 dispositions

| finding_id | card | what_changed | record | check |
|---|---|---|---|---|
| X02 | 4 | label "First letter to Huang, Nov. 5" -> "First joint letter, Nov. 4 (released Nov. 5)"; dated row "Nov. 5, 2026 First letter to Huang, from the three chairmen" -> "Nov. 4, 2026 Three chairmen’s first joint letter (released Nov. 5)"; mark moved to Nov. 4; note "The chairmen’s first letter" -> "The three chairmen’s first joint letter" + "Moolenaar and Krishnamoorthi had written to Huang on April 16, 2025."; quotes_spec D3/L2/L3 dated 2026-11-04; tables/hearing_sources.tsv row reworded and dated Nov. 4; D0 added | pages/hfac-20261104-letter.txt ("November 4, 2026"); pages/hpsci-20261105-first-request.txt (release dated November 05, 2026); pages/chinaselect-20250416-nvidia-letter.txt (April 16, 2025; Mr. Jensen Huang; John Moolenaar, Chairman; Raja Krishnamoorthi, Ranking Member) | C31 |
| X15 | 4 | first letter quotation L2 closed with an ellipsis: “Recent reports … U.S. technology …” (the sentence goes on "and information.") | pages/hfac-20261104-letter.txt lines 28-29 | C32 (and C5 accepts a marked cut) |
| X00b | 3 | note: "(by name, or as Senate amendment 3505 to S. 2296; 12 Anthropic reports with them)"; to fit 3,300 px: total row "Reports naming any, each once (...)", Nvidia clause "name that amendment" | tables/reconcile_nvidia_read.tsv; pages/ld2-ba2fc44f-...html, pages/ld2-7d16065c-...html; audit-xcheck/findings.tsv | C33 |
| X09 | 3 | H.R. 9624: "(July 9; approved by the committee by voice vote July 20; reported Nov. 18, 2026)" | pages/BILLSTATUS-119hr9624.xml (actions 2026-07-20 "Ordered to be Reported (Amended) by Voice Vote."; 2026-11-18 Reported, H. Rept. 119-886); tables/hr9624_actions.tsv | C34 |
| R-80 (card 3 re-read, audit-xcheck/findings.tsv) | 2, 3, 7 | "the 80 reports filed for Anthropic" -> "the 80 filings for Anthropic" (cards 2, 3); card 7: "the 80 saved filings for Anthropic (69 lobbying reports, one of them an amendment, and 11 registrations)"; tables/ld2_census.tsv gains form and amends columns | lanes/mt6-crawford/pages/ld2-*.html (page titles LD-1/LD-2 Disclosure Form; line 9 amendment box); pages/lda-api-anthropic-*.json (filing types RR 8, RA 1, 2A 1) | C35 |
| re-read (task c) | 3 | card 3 v4 re-read element by element: 59 elements, 58 confirmed, 1 wording (R-80, fixed above); controls 4 of 4 caught | audit-xcheck/findings.tsv, card3_reports_reread.tsv, controls.tsv (reread_card3.py) | - |
| footer | 1-7 | "Independently audited; v4." -> "v5." | - | C27 (control: the v4 build) |

## Select Committee on the CCP (Moolenaar, Khanna)

### Versions

- **Round 1 (2026-11-29 local / 2026-11-30 UTC, special pair set v1)**
  - Set out to: build the China-committee pair set (Moolenaar, chair; Khanna, ranking member) before Huang's Dec. 1 appearance, 10 cards or fewer, on the Warner minimum adapted to a pair; deliver <owner’s machine>/.
  - Checks: `checks: 15, FAIL 0` three runs on the final bytes and once with --out in the scratchpad (build/checks/run1-3.txt).
  - Failed / fixed in round: card 3 ran 4,452 px (split into 3 and 4); card 2 ran 3,774 then 3,519 px (list cut to bursts of $10,000+, labels re-placed, totals moved under the lane names); timeline shading drawn over the 2025 bill markers (drawn first now); timeline labels collided; Nvidia report count took superseded filings (current = yes now; control vs companion_counts); giver ranks broke ties by name (competition rank now); "Built"/"on file" dates first taken in UTC (local now, as the project prints); "the chip bill Moolenaar wrote" (now "sponsors"); the repo reconcile first said "a report filed after that study" (wrong: the repo figure is the pack total with the Sept. 30 cutoff); checks' date regex ate "Dec. 20" from "Dec. 2026". Cause class: defect.
- **Round 2 (v2, audit dispositions) — 2026-11-30T04:39Z**
  - Set out: apply the session's dispositions of audit round 1 (audit/findings.tsv, 70 rows: 55 confirmed, 11 wording, 2 not supported, 2 cannot check); keep v1; deliver v2.
  - Failed and cause: (1) the three-chairmen repo was rebuilt to v4 on Nov. 29 (columns renamed; lobbyist_gifts.csv has no measure/lobbyist_no) -> build_tables and the shared builder's lobbyist_rows broke (pin drift, outside source). Fixed by reading the new columns here; the shared builder untouched. The repo's Moolenaar figure is now $31,750 / 6 people, equal to ours (reconcile row says so). (2) first .fec parse used splitlines(), which splits on the 0x1c field separator -> empty rows (defect, fixed with split('\n')). (3) "Reattribut" matched the 60-day notice on a counted Jandali gift -> narrowed to "Reattributed from\|to" (defect). (4) C4b caught an unchecked quoted span on card 9 -> Q22 added.
  - Checks: 23, FAIL 0, three runs (build/checks/v2_run1..3.txt). All 9 PNGs looked at.
- **Round 3 (v3, re-read dispositions) — 2026-11-30T04:50Z**
  - Set out: fix audit-v2 (58 rows: 49 confirmed, 7 wording, 2 wrong) and the session's ruling on V2-07; keep v2 (build-v2/, tools-v2/, tables-v2/, story-v2.tsv); deliver <owner’s machine>/.
  - Failed and cause: V2-12 and V2-28 were defects of round 2 (placement had no lane bounds; a qualifier dropped while rewording). C24 first passed vacuously (a conditional expression without brackets swallowed the conjunction): caught by debugging a later FAIL, fixed; its v2 control first read the footer from cards_text.tsv, which carries no footer (fixed: reads build-v2/china-1.html). Committee marks first failed the new lane test at the top edge (base moved 55 -> 54).
  - Checks: 26, FAIL 0, three runs (build/checks/v3_run1..3.txt). Looked at cards 2, 6, 7 whole and the changed lines/footers of 1, 3, 4, 5, 8, 9.
- **Round 4 (v4, cross-check fixes) — 2026-11-30 (UTC ~17:20-17:45)**
  - Set out: apply the cross-check M/special/huang-hearings/xcheck-20261130/xcheck.tsv rows X04, X05, X06 (required) and X12, X19 (optional) after confirming each against the primary record; keep v3; deliver <owner’s machine>/.
  - Failed and cause: card 2 first ran 3,312 px (longer legend wrapped; legend shortened -> 3,282). xcheck_pages' first control compared all three Navigators items, but the saved LD-203 rows start in 2024 (defect in the control; now: each item read must be one of lob_not_counted's rows).
  - Checks: 33, FAIL 0, three runs (build/checks/v4_run1..3.txt). Heights: 2346, 3282, 3006, 2736, 2187, 3255, 1914, 3003, 2655 (all 1290 wide). Looked at cards 2, 5, 8, 9 whole.
- **Round 5 (v5, combined-set reader fixes) — 2026-11-30T17:47Z**
  - Set out: the coordinator's two number-reader findings on Khanna (a: $7,000 reattribution memo lines on Ro for Congress's Q2 2025 report; b: the $50 gift dated by ActBlue's report) and the story reader's fault classes (Anthropic "employees", terms before explanation, internal labels, several names for the China committee, Dec. 1 ranking-member labels); keep v4; deliver <owner’s machine>/.
  - Failed and cause: card 2 first 3,348 then 3,315 px (longer headline; defect of layout) -> section label shortened back, date column widened so gift rows take one line -> 3,240. Card 8 3,309 px -> memo note merged into the rank note -> 3,237. First story.tsv rewrite dropped CRLF (fixed).
  - Checks: 38, FAIL 0, three runs (build/checks/v5_run1..3.txt). Heights: 2427, 3240, 3006, 2736, 2187, 3255, 1914, 3237, 2967 (all 1290 wide). Looked at cards 1, 2, 8, 9 whole.

### audit: 16 dispositions

| finding | card | verdict | disposition | what changed in v2 | check |
|---|---|---|---|---|---|
| CH-A1-12 | 1, 9 | cannot check | fixed: rows shown | Card 1 now says "Nothing found from Anthropic's PAC or from its registered lobbyists (card 9)". Card 9 "Lobbyists" states the rows read: 3 items on lobbyists' own reports naming Moolenaar (2023-24, before their firm was named for Anthropic) and 4 name-only lines on the committees' reports, none counted. Rows: tables/anthropic_lobbyist_rows.tsv (from M/lobbyists/lob_named, lob_not_counted, lob_recipient_side). | C20 |
| CH-A1-17 | 2 | not supported (framing) | fixed: headline replaced; memo stated | Headline (v2.1): "Their two largest bursts of gifts from Anthropic employees: $25,000 to Khanna on Sept. 15–16, 2025, and $21,000 to Moolenaar on May 16–20, 2026"; no gift-to-act interval anywhere. 25 -> Oct. 1, 2026, BILLSTATUS). No before/after-hearing line or shading remains (baseline 98.97% of all such dollars to serving members after June 25, 2025, in tables/baseline.tsv, not printed). Kate Jensen reattribution ($7,000, May 14, 2025, Khanna Q2 2025 report 1901934.fec lines 586-587) printed as not counted on card 2 and card 9 (ruling audit-a5-27: memo lines are not gifts); tables/not_counted.tsv. | C16, C5 |
| CH-A1-26 | 2 | not supported | fixed: quoted from the Nov. 12 letter | Dec. 1 row: "on Nov. 12 the chairmen asked for 'a closed-door, transcribed interview on December 1, 2026'". Letter copied into pages/ with sha256 (chairmen-letter-20261112.pdf, .ocr.txt; repo reading as second source); quote Q21. | C15, C4a |
| CH-A1-27 | 2 | wording | fixed | Legend: "Posts naming Huang or Nvidia (Moolenaar's: reposts)". | C10 (legend), read v3 correction: Khanna's band includes 1 repost; legend now "Khanna: 4 own, 1 repost; Moolenaar: 7 reposts" (audit-v2 V2-14). |
| CH-A1-28 | 2 | wording | fixed | One mark per report: reports placed without overlap (9 marks visible); legend says "(one mark each)". | C22, C8 |
| CH-A1-29 | 2 | wording | fixed | Committee lane marks Nov. 4 / Nov. 12 / Nov. 17 / Dec. 1 placed so none overlaps (greedy vertical offset). | C22 |
| CH-A1-30 | 2 | wording | fixed | The apparent rings were overlapping dots; gifts now placed without overlap, so no ring appears and no ring legend entry is needed (no joint committee in this set). | C22, C10 |
| CH-A1-38 | 4 | wording | fixed | Headline: "... the GAIN AI Act, a chip bill Moolenaar sponsors, and one more he cosponsors" (SCALE Act stays listed on the card). | C21, C3 |
| CH-A1-52 | 6 | wording | fixed | Headline: each man's own words ("has become a symbol of elite impunity" Khanna; cannot "be irresponsible" Moolenaar, Nov. 10 quoted by @ChinaSelect). Moolenaar's box opens with his own words and statement; the repost is labelled "a @ChinaSelect post he reposted". | C17, C4a v3 correction: the own-words box held the repost and "7 times" lacked its qualifier; repost moved to its own box, count "15 times; 7 of those name Huang or Nvidia" (audit-v2 V2-27, V2-28). |
| CH-A1-55 | 7 | wording | fixed | Headline quotes "we will use all options to compel their appearance once we are in the majority" and names 23 other signers; the box label says "Khanna and 23 other members of Congress". | C18 |
| CH-A1-56 | 7 | note | fixed: line dropped | The "$21,000 after the Aug. 10 letter" box is removed (not distinctive against the 99% baseline). | C18 |
| CH-A1-60 | 8 | wording | fixed | Lofgren: "Member of Technical Staff / Software Engineer (as filed by each committee)". | C19 |
| CH-A1-61 | 8 | wording | fixed | Three gifts under $300 folded into one row: "Three more people, each gave less than $300 ($550 in all)", Moolenaar $250, Khanna $300. Table now 13 rows. | C13, C19 |
| CH-A1-62 | 8 | wording | fixed | By the fold, no Sihao Huang line remains on the card. | C19 |
| CH-A1-64 | 8, 9 | cannot check | fixed: marked not searched | Khanna's Nvidia-lobbyist figure dropped: "Khanna not searched (no table held here covers him)". Moolenaar's $2,625 now read directly from the three-chairmen repo's lobbyist_gifts.csv (v4 columns; 3 BGR items, 2025 on, lobbyist listed) because the shared builder's lobbyist_rows no longer parses that file. | C20, C5 |
| CH-A1-67 | 9 | not supported | fixed | The interview is closed-door replaced by the quoted Nov. 12 letter sentence; the Nov. 17 release cited for "transcribed interviews" (Q22). | C15, C4b |

### audit-v2: 10 dispositions

| finding | card | verdict | disposition | what changed in v3 | check |
|---|---|---|---|---|---|
| V2-12 | 2 | wrong | fixed | Placement now bounded to the mark's own lane (place(..., lo, hi)); the build writes each mark's lane and lane rules to build/timeline_placed.tsv; Moolenaar's May 20 dot sits inside his lane (rules at 70, 166, 286). | C22 (lane test; control: the v2 placement fails on the May 20 dot) |
| V2-13 | 2 | wording | fixed | Khanna's $500 dot, both post bands and every action mark lie wholly inside their own lanes (gifts and actions of one member share one placement list, so none overlaps either). | C22 |
| V2-14 | 2 | wording | fixed | Legend: "Posts naming Huang or Nvidia (Khanna: 4 own, 1 repost; Moolenaar: 7 reposts)", counts from tables/pair_summary.tsv. | C24 |
| V2-22 | 1 | wording | fixed | Nothing counted from Anthropic's PAC or its registered lobbyists (card 9), matching card 9's "read and not counted". | C24 |
| V2-27 | 6 | wording | fixed | Moolenaar's box holds only his own words (Nov. 10 quoted by @ChinaSelect; Nov. 12 statement); the "See you December 1" post is in its own box, "The committee's words, reposted by Moolenaar". | C24, C17 |
| V2-28 | 6 | wrong | fixed | He reposted the committee 15 times; 7 of those name Huang or Nvidia (posts_reposts_chinaselect and posts_huang_nvidia_reposts, added to pair_summary from posts_all.tsv). | C24, C5 |
| V2-31 | 7 | wording | fixed | Label: Khanna, announcing "a first-of-its-kind virtual hearing calling for a U.S.-China agreement to responsibly pace the development of AI" (Q23, word for word from the release; "minority" dropped). | C24, C4a, C4b |
| V2-07 | 2 | open point (session ruling) | fixed | Dated list grouped by kind: "Gifts: $10,000 or more within a week" rows, then "Bills and the Dec. 1 interview" rows; no gift row sits beside an act row. | C25 |
| CH-A1-27 | 2 | wording (disposition) | corrected | The v2 disposition was incomplete: Khanna's band included 1 repost. Now stated in the legend (V2-14). | C24 |
| CH-A1-52 | 6 | wording (disposition) | corrected | The v2 disposition was incomplete: the "his own words" box held a repost and "7 times" lacked its qualifier. Fixed by V2-27 and V2-28. | C24, C17 |

### audit-v3: 2 dispositions

| finding | card | verdict | disposition | what changed | check |
|---|---|---|---|---|---|
| V3-09 | 2 | wording | fixed | Not-counted line restored to name the record: "Not counted: $7,000 reattributed to an Anthropic employee on May 14, 2025 (a memo on Khanna’s report, not a gift)." (filings/C00503185/1901934.fec lines 585–587; tables/not_counted.tsv) | C26 |
| V3-10 | 1–9 | not supported (at delivery) | footer valid as of the closed v3 audit | At delivery the footer anticipated an audit of v3. The v3 re-read (audit-v3/findings.tsv: 21 confirmed, none wrong) has now closed with every finding dispositioned here, so "Independently audited; v3." is true of the redelivered cards; the only change since that audit is V3-09, the wording it asked for. | C26, C24 |

### audit-xcheck: 14 dispositions

| finding | card | disposition | old_words | new_words | record | check |
|---|---|---|---|---|---|---|
| X04 | 9 | fixed (record confirms) | All of it went to their campaign committees; neither has a joint fundraising committee in the record, so no range applies. | All of it went to their campaign committees. Moolenaar has a joint fundraising committee, Moolenaar Victory Fund, but its five reports on file show no gift from an Anthropic employee, so no range applies; Khanna has none in the record. | pages/xc-cm26_selected.txt (C00938795, designation J); pages/xc-mvf-*.fec (5 reports, 0 Anthropic lines); pages/xc-ari-pac-1982202.fec line 16 (ARI PAC $2,500, 2026-06-02; not printed); M/moneytxt_joint_gap.tsv (same committee; none for Khanna); tables/jfc.tsv | C27 |
| X06 | 2 | fixed (record confirms) | 9 report marks; legend "Anthropic lobbying report naming one of their bills (one mark each)" | 10 report marks (adds Fierce Government Relations, 2025 Q4, posted 2026-01-20, naming only S. 3150); legend "Anthropic lobbying report naming their bill or its Senate twin (10 reports)"; tables/anthropic_reports.tsv now on the companion rule of cards 3-4 (columns senate_twins_only, basis) | pages/ld2-b0e6f976-3cb6-499d-885e-9ae42150c81e.html ("S.3150 - Guaranteeing Access and Innovation for National Artificial Intelligence (GAIN) Act of 2025", signed 1/20/2026); M/bills/companion_counts.tsv a_uuids_companion_only | C28, C8, C22 |
| X05 | 8 | fixed (record confirms) | Nvidia's registered lobbyists, while registered for Nvidia: Moolenaar $2,625; Khanna not searched (no table held here covers him). | Nvidia's lobbyists: Moolenaar $2,625 in three gifts from lobbyists named on their firms' Nvidia filings; $2,875 adding $250 from a Tiber Creek Group lobbyist not named on its Nvidia filings. Khanna not searched (no table held here covers him). | pages/xc-ld203_items_three.jsonl (LD-203 6dbeac15, 1f67a7dc: Steven Pfrang, BGR, $875 x3; cd1c2f90: John Smedile, Tiber Creek, $250, 2026-04-29); pages/xc-lda-nvidia-2025.json, -2026.json (BGR Nvidia filings name Pfrang; Tiber Creek's name only Richardson and Molino); tables/nvidia_lobbyists_wider.tsv | C29 |
| X12 | 9 | fixed (optional; record confirms) | Read and not counted: 3 items on lobbyists' own reports naming Moolenaar (2023–24, before their firm was named for Anthropic) | ... (2023–24, before their firm was named for Anthropic; one, $500 on June 28, 2024, came from a lobbyist then named on his firm's filings for Americans for Responsible Innovation, not for Anthropic or Nvidia); Nvidia source line now "lobbyists' gifts to Moolenaar read from their own reports and their firms' Nvidia filings" | pages/xc-ld203_items_three.jsonl (a5755509: Andy Keiser, Navigators, $500, 2024-06-28); pages/xc-lda-navigators-ari.json (2024 Q2 ARI filing 06873329 names Andy Keiser); tables/lobbyist_other_clients.tsv | C30 |
| X19 | 5 | fixed (optional; record confirms) | Jack Clark, Anthropic's co-founder and head of policy, testified | Jack Clark, a co-founder of Anthropic and then its head of policy, testified | pages/hearing-20250625-transcript-nvstore.txt ("Mr. Jack Clark is co-founder and head of policy") | C31 |
| footer | 1-9 | version bumped | Independently audited; v3. | Independently audited; v4. (changes are the listed wording/count fixes; card 2 gains one report mark) | this file | C32 |
| V5-a | 2; 8; 9 | fixed (record confirms; total, people and rank unchanged) | card 2: "Not counted: $7,000 reattributed to an Anthropic employee on May 14, 2025 (a memo on Khanna’s report, not a gift)."; card 8: nothing; card 9: "Not counted: $7,000 in reattribution memo lines on Khanna’s report (a memo is not a gift, by the project’s ruling)." | card 2: "Not counted: $7,000 reattributed on May 14, 2025 to a person filed with employer Anthropic (memo lines on Khanna’s report; card 9)."; cards 8 and 9: "Not counted: Khanna’s report for April–June 2025 lists $7,000 reattributed on May 14, 2025 to a person filed with employer Anthropic, from a spouse’s gift of March 14, 2025, as two memo lines ($3,500 primary, $3,500 general) marked “Reattributed from 3/14/2025 from spouse”. Memo lines are left out of the count; the project is measuring such lines for all members." | pages/xc5-khanna-1901934.fec (= M/filings/C00503185/1901934.fec, sha256 c7cebe3f…) lines 586-587: SA11AI, employer Anthropic, occupation Head Of Sales, 2025-05-14, $3,500 P2026 and $3,500 G2026, memo code X, "* Reattributed from 3/14/2025 from spouse"; lines 584-585 the spouse’s $7,000 of 2025-03-14 and its -$7,000; tables/not_counted.tsv (new columns election, memo_code, moved_from_date); tools/quotes.tsv Q24 | C33, C26, C4a/b |
| V5-b | 9 | fixed (record confirms) | "Gifts filed with Anthropic as the employer, from the committees’ own FEC reports on file Nov. 26, 2026 (and one $50 gift ActBlue reports passing on to Khanna’s committee), each gift counted once." | "... each gift counted once and dated as the receiving committee reported it, except one: a $50 gift to Khanna of June 13, 2025, which his committee’s reports do not itemise, is dated and counted from ActBlue’s report of passing it on." | pages/xc5-fec-schedule-a-anthropic-p002.json (pack lane C05, sha256 a96199e4…): ActBlue C00401224, report 1909062, SA11AI_718970028, GARDNER-PRICE, DELIA, employer ANTHROPIC, $50, 2025-06-13, "EARMARKED FOR RO FOR CONGRESS (C00503185)"; no line naming her in any of M/filings/C00503185/*.fec. Note: the bulk-file pointer in gifts.tsv (indiv26.zip sub_id 4082820251267533623) was not found in the saved indiv26.zip; the API page holds the line. | C34 |
| V5-S1 | 1; 2; 8; 9 | fixed (one giver files occupation Advisor, one Real Estate) | headlines: "$80,550 from Anthropic employees …", "… bursts of gifts from Anthropic employees …", "Anthropic employees’ three largest givers …"; card 1 "from 6/12 Anthropic employees"; card 2 rows "… gifts from Anthropic employees"; card 8 "Nvidia’s employees"; card 9 "from an Anthropic employee", "A gift from an employee" | "people who list Anthropic as their employer" (headlines 1, 2, 8; card 1 counts; card 9); card 2 rows "Khanna: $25,000 in 8 gifts" (the headline names whose); card 8 "Gifts filed with Nvidia as employer" | tables/gifts.tsv occupation_as_filed (Advisor; REAL ESTATE), employer as filed Anthropic/Anthropic PBC/ANTHROPIC on every counted line | C35, C3 |
| V5-S2 | 1; 3 | fixed | card 1 "House Select Committee on the Strategic Competition between the United States and the Chinese Communist Party"; "appears before their committee"; card 3 "Select Committee on China release" | "House Select Committee on the CCP (the China committee)" once on card 1; then "the China committee" (card 1), "China committee release" (card 3) | pages/cl-committees-current.txt (committee name) | C36 |
| V5-S3 | 1; 9 | fixed | card 1 "Ranking member"; card 9 "a joint fundraising committee, Moolenaar Victory Fund" | "Ranking member (senior member of the minority party)"; "Moolenaar Victory Fund (it raises money for several committees at once and passes on each one’s share)" | plain words (story reader class) | C36 |
| V5-S4 | 9 | fixed | "(a memo is not a gift, by the project’s ruling)" | removed (sentence rewritten, V5-a); no file names, rule ids or table names on any card | story reader class | C37 |
| V5-S5 | 1-9 | checked, none present | no "Dec. 1 · in the ranking member’s words" label; the Dec. 1 mark sits on the committee lane | unchanged | build/timeline_placed.tsv (L09 lane committee) | C37 |
| footer | 1-9 | version bumped | Independently audited; v4. | Independently audited; v5. (changes are the listed wording/disclosure fixes; card 2 date column widened to fit 3,300 px; no number changed) | this file | C32 |

## Senate Banking (Scott, Warren)

### Versions

- **Round 1 (2026-11-30T04:13Z; Nov. 29 evening America/Chicago)**
  - Set out: an 8-card set for Scott (chair) and Warren (ranking member), Senate Banking, Huang hearing Dec. 3, 2026; tables; checks with controls; PNGs to Downloads.
  - Failed and why: (a) Warren negative first matched "ANTHROP" as a substring and found 6 lines (Philanthropy...) in her filings: defect; fixed to a whole-word match, and checks.py keeps the substring count as a control. (b) Senate count asserted 100 but rankings.tsv has 101 S rows (candidate elsayed): defect; candidates left out. (c) card 4 at 3,522 px: two-row control table folded into a note. (d) checks false positives: committee id digits, the $200 itemisation threshold, a quoted defined term, "<line" matching "<li": fixed in checks.py.
  - Result: checks: 56, FAIL 0. Heights 2,010–3,195 px.
- **Round 2 (2026-11-30T04:33Z): audit v1 applied (52 findings: 39 confirmed, 12 wording, 1 wrong)**
  - Set out: fix all 13 non-confirmed findings in a v2; keep v1 (build-v1/, tools-v1/, tables-v1/, story-v1.tsv); deliver to <owner’s machine>/.
  - Result: checks: 71, FAIL 0, three runs on the final bytes; every v2 check has a control (most against the v1 build). Heights 2,235–3,240 px. All 8 PNGs looked at whole.
- **Round 3 (2026-11-30T04:46Z): audit v2 applied (22 rows: 19 confirmed, 1 not supported, 2 wording) and the session's NRSC ruling**
  - Set out: v3; keep v2 (build-v2/, tools-v2/, tables-v2/, story-v2.tsv); deliver <owner’s machine>/.
  - Result: checks: 83, FAIL 0, three runs. Heights 1,971–3,240 px; 9 cards.
- **Round 4 (v4, 2026-11-30 UTC): audit v3 applied**
  - Set out to: apply audit v3 (BK3-13, 14, 16, 18, 21, 26, 27; 23 other findings confirmed) and the session's ruling on BK3-13; keep v3 (build-v3/, tools-v3/, tables-v3/, story-v3.tsv).
  - Failed and cause: the new "no straight on any card" check first failed its control because of a doubled regex escape inside a heredoc (defect); fixed. Card 9 still said "Straight to the NRSC" (caught by reading the PNG); renamed "To the NRSC (card 4)".
  - Result: checks: 90, FAIL 0, three runs. Heights 2,256 / 3,240 / 2,844 / 2,382 / 2,664 / 2,979 / 2,592 / 2,199 / 2,547 px.

### audit: 13 dispositions

| id | disposition | what_changed |
|---|---|---|
| BK1-05 | applied | card 1 and card 8 print the period of Warren’s 22 reports (Jan. 1, 2025 to Oct. 14, 2026), computed from each report’s header (tables/warren_zero_check.tsv covers_from/covers_to); check BK1-05 with control |
| BK1-12 | applied | card 2 headline rewritten on the June 10 letter -> June 11 hearing -> Aug. 5 bill thread; no gifts-bracket framing; the Aug. 5 row names the four original sponsors of both parties from the status file (tables/blade_original.tsv); “7 of the 9 gifts” for July 13–17; gifts stay on the axis; “A record shows dates, not a motive” in the card body; checks BK1-12 (two) with controls |
| BK1-13 | applied | full title “Blocking Large-scale Adversarial Distillation Efforts Act of 2026” from the status file (facts blade_title_full); check BK1-13 |
| BK1-15 | applied | June 11 words labelled “machine transcript; speaker by context” on card 2; card 8 names it a machine-made third-party transcript of the hearing video (ScribeHawk) without speaker labels, chair identified by context; quotation now ends with an ellipsis; check BK1-15 |
| BK1-20 | applied | card 2 dated list: each row carries the chart’s own SVG shape (star, flag, ring, square, diamond, triangle); June 11 drawn as the hearing flag in the chart; Warren’s contact triangles drawn above her bill squares so Feb. 10 is visible; check BK1-20 recomputes overlap and flags, control on the v1 chart |
| BK1-26 | applied | card 3: the NRSC’s own August report (filing 2014360) lists 13 memo lines for 9 other people under the Aug. 28 transfers; none of the nine is among them, stated in bold; headline rewritten to “no report yet shows where their $75,000 went”; tables/nrsc_jfc_attrib.tsv; check BK1-26 recomputes from the NRSC filing |
| BK1-31 | applied (wrong in v1) | card 4 counts reports by the project’s companion rule (bills/companion_reports.tsv + anthropic_report_bills.tsv; asserted equal to companion_counts.tsv a_either for Warren’s rows): S. 4456 8 (3 own, 5 firm); S. 1705 5 (2/3); S. 4281 5 (2/3); S. 3150 2 (1/1); S. 5252 1 (1/0); 10 distinct reports, filed Jan. 20 to Oct. 20, 2026; rule stated on the card (asterisk note) and in card 1 and card 8; timeline diamonds use the same rule; checks per row with control |
| BK1-35 | applied | card 5 headline quotes Scott: “The American people deserve answers.”; Warren: Huang and Nvidia owe answers (her words “owe Congress answers”); check BK1-35 |
| BK1-38 | applied | card 6 Feb. 10 line prints only the verbatim Axios sentence in quotation marks; the topics are attributed to Warren (“Axios reports Warren told reporters they discussed …”), unquoted; check BK1-38 |
| BK1-39 | applied (dropped) | Punchbowl line removed from card 6 and its source line (search excerpt only); check BK1-39 that no card names Punchbowl |
| BK1-40 | applied | truncated quotations end with an ellipsis inside the marks (March 23, Oct. 27, June 11); check BK1-40 finds any quotation cut before its sentence ends without one (control: the v1 March 23 text) |
| BK1-44 | applied | card 7 header “employer filed as Anthropic or Anthropic PBC”; names as filed with middle name (Elizabeth Edwards Appell); check BK1-44 |
| BK1-48 | applied | tables/scott_all_reports_check.tsv: the whole-word test on all 22 Scott reports (campaign 7, joint committee 5, two leadership PACs 10), Jan. 1, 2025 to Sept. 30, 2026: 9 lines, all in 2026545; card 8 says so with the start date; check BK1-48 recomputes from the filings |

### audit-v2: 5 dispositions

| id | disposition | what_changed |
|---|---|---|
| BK2-13 | applied | the Axios lines that carry the topics were already saved in the project (lanes/mt6-alsobrooks/pages/axios-amodei-banking-rendered.txt); copied to pages/ with sha256; card 7 (contact) now quotes Warren as Axios quotes her (“We had a good conversation about the importance of keeping high-tech chips here in the U.S.”) and says Axios adds they also spoke about AI safety (its words: “adding that they also spoke about AI safety”); the unsupported sentence is gone; check BK2-13 with control on v2 |
| BK2-19 | applied | card 2 note no longer repeats the fairness line; it appears once (footer); check BK2-19 with control on v2 |
| BK2-20 | applied | sources card: “every cited source, saved in pages/ or referenced in place with its sha256 (SOURCES.tsv)”; check BK2-20 |
| BK2-10 note (session ruling) | applied, widened | the NRSC lines are on their own card 4 (“Separate from the $75,000”), right after card 3: card 3 with them ran to 4,083 px, over the 3,300 limit, so they were split out with their own headline. By script from the NRSC’s 2026 reports on disk (Jan. 1 to Oct. 14; tables/nrsc_direct.tsv): AnthroPAC $15,000 dated Aug. 6 by its own report 2013792 (R199), the NRSC dating receipt Aug. 26; Todor Markov $15,000 on Aug. 20 and $15,000 on April 28 ($30,000 aggregate as filed). The same test over all 2026 NRSC reports also finds Daniel Ziegler $44,300 (Feb. 5) and Peter Lofgren $44,300 (Feb. 17 and 18), both of the nine: three of the nine, $118,600 in all, shown, so the list is not selective. All six lines agree with donor_other_federal.tsv and network/anthropac_gifts.tsv in both directions (tables/nrsc_direct_agreement.tsv); the only difference is the AnthroPAC date: NRSC receipt Aug. 26 against AnthroPAC sending Aug. 6, both printed. Headline and kicker say “Separately” / “Separate from the $75,000”; card 3 headline kept. Checks recompute from the NRSC and AnthroPAC filings, with controls |
| footer | applied | every card: “Independently audited; v3.”; check with control on v2 |

### audit-v3: 7 dispositions

| id | disposition | what_changed |
|---|---|---|
| BK3-13 | applied (session ruling) | new table tables/nrsc_nine_via_other_jfc.tsv, by script from the NRSC's 2026 reports: SA12/SA17 memo lines carrying "JFC ATTRIB" whose name matches one of the nine (first name plus surname, a hyphenated surname matched on either part: EDWARDS-APPELL = Appell); 17 lines, 5 people, 9 parent committees, $292,486.63 as filed, no parent from C00776526; card 4 carries one computed line ("Also through other joint committees", names as filed, "none through Scott's fund") and the remaining 14 Anthropic-named lines are said to be other people's; check BK3-13 recomputes from the filings, control on v3. Whether each parent is a joint committee is taken from the memo text ("JFC ATTRIB"), and the card says "as the memo lines label them" |
| BK3-14 | applied | straight and "themselves" dropped from card 4 (and "Straight to the NRSC" from card 9's method list); each line now says "directly" or "through WinRed" from the earmark field (nrsc_direct.tsv how_filed: only Markov Aug. 20 through WinRed); headline and note say "directly or through WinRed"; checks BK3-14 (per-line labels recomputed from the NRSC lines) and "no straight on any card", controls on v3 |
| BK3-16 | applied | card 4 says under its headline: "The NRSC is the Senate Republicans' campaign committee, which Scott chairs; it funds the party's Senate races, not his own campaign."; check with control on v3 |
| BK3-18 | applied | card 3 source line now: Victory Fund filing 2026545; the NRSC's August 2026 report, filing 2014360; where-it-went table; leadership release (AnthroPAC's 2013792 and the all-reports NRSC citation moved to card 4 only); check with control on v3 |
| BK3-21 | applied | card 7: "Warren added that they also spoke about AI safety, Axios reports."; check against the saved Axios text ("adding that they also spoke about AI safety"), control on v3 |
| BK3-26 | applied | footer "Independently audited; v4." on every card. Basis: audit v3 read the v3 build; the v4 changes are wording (BK3-14, 16, 18, 21, 27) plus one computed line (BK3-13) whose 17 lines, 5 people and parents the audit's own search had established; the v4 table reproduces them exactly and a check recomputes them from the filings. Recorded in ROUNDS.md Round 4 |
| BK3-27 | applied | card 9 gains "To the NRSC (card 4)": gifts by the nine and by AnthroPAC read from all 10 NRSC reports Jan. 1 to Oct. 14, 2026 and AnthroPAC's report 2013792; AnthroPAC dated by its own sending date (R199) with the NRSC receipt date beside it; the nine's gifts through other joint committees counted from the NRSC memo lines by name as filed; card 4's own source line names "the NRSC's 10 FEC reports"; check with control on v3 |

