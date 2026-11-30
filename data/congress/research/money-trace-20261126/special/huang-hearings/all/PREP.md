# PREP: for the session

## Tables the session should register (members.sqlite / DATA.md)
- tables/members.tsv, gifts.tsv, givers.tsv, where.tsv, bills.tsv, bill_roles.tsv, reports.tsv, contacts.tsv, quotes.tsv, posts_huang.tsv,
  pair_compare.tsv, all_summary.tsv (special set `huang-hearings/all`, v1).

## Disagreements found between the pair sets (stated, not fixed; tables/pair_compare.tsv)
1. Where it ended up, Mast and Meeks: hfac/tables/where_ended.tsv places joint-committee shares by memo lines (Mast: campaign $49,000,
   Valor PAC $5,000, NRCC $3,000; Meeks: campaign $38,500, Build America PAC $14,500). rankings.tsv leaves those shares unsplit
   (Mast: own campaign $42,000, own share unplaced $12,000, party $3,000; Meeks: $28,000 and $25,000 unplaced). The repository v4 says Mast
   $9,000 campaign / $5,000 PAC / $3,000 "neither" of the $17,000 joint. This set prints the rankings.tsv basis.
2. Bill report counts: banking v1 used Senate numbers only (S. 4456: 2, S. 4281: 4, S. 3150: 1); the project rule (either chamber) gives
   8, 5, 2. hpsci and china carry both bases; hfac counts own number only (H.R. 3447: 3; either chamber 5). This set uses either chamber.
3. Huang/Nvidia post counts differ by basis: hpsci counts Lutnick and chips words (Crawford 5), hfac excludes reposts' basis differently;
   this set counts Huang|Jensen|Nvidia (own 1 + reposts 4 for Crawford). banking pair_summary has posts_huang 3 / posts_nvidia 5 for Warren;
   this set: 5 own, 1 repost.
4. hpsci card 2 headline speaks of "the same three chip-export bills"; the chairmen's Nov. 12 statement names four (Remote Access Security Act
   too); this set says three of the four.
5. Headlines in the pair sets that set gift dates beside events (hfac card 2 "13 days around the May 4 gathering"; banking card 2 "Between his
   gifts of Aug. 4 and Aug. 10"; hpsci card 4 "31 days after the last gift") conflict with the session's later notes; not repeated here.

## Pair versions read for round 2 (2026-11-30T04:45Z)
hfac v2 (ROUNDS round 2; story.tsv 22:35), hpsci v3 (round 3), china v2.1 (round 2 + v2.1), banking v2 (round 2; v3 in progress, not read).
v1 errors they fixed and checked here: either-chamber report counts (banking BK1-31); Scott quoted, not "owes" (BK1-35); no money-to-NRSC
implication (BK1-26; this set never names the NRSC transfer); BLADE with its four sponsors of both parties; cut quotations close with an
ellipsis (banking BK1-40, hpsci V16/V21: new check C17); machine-made Banking transcript labelled (BK1-15); Hudson quote not used (hfac);
no gift-date-beside-event headline (hfac card 2, china card 2, hpsci card 4: check C14); Khanna's letter with 23 others and the full "once we
are in the majority" (china); Heck's title omitted (hpsci attributes it to an Atlantic Council page instead).

## Open questions
1. (Answered by the session: every counted giver named as filed; done on cards 6-8. Tao Lin's two Crawford lines, employer METR, are not
   counted and not shown.)
2. "Warren received nothing" leans on rankings.tsv; banking's warren_zero_check.tsv holds the control. No independent recheck here.
3. Card 5 counts a contact for Scott through Anthropic's letter to him and his citing it; Crawford has none among the saved pages (a scoped
   negative, no search beyond the four sets' pages).
4. Post-general reports (due Dec. 3) may place the $110,000 in the Crawford and Scott joint committees; card 7 then changes.
5. members.sqlite.buildinfo reports checks_fail 1 (built 2026-11-29T17:16Z); gifts_card totals equal rankings.tsv for all eight.

## Round 3 (v2, 2026-11-30T05:04Z)
- Pair versions read: hfac v3, hpsci v3, china v3 (v3 final), banking v4 (NRSC card 4; audit-v3 REPORT and dispositions). tables/pair_compare.tsv refreshed:
  the only differences left are the hfac where-it-ended-up split (basis, stated on card 9) and Warren's rank (none printed for $0 on either side).
- Banking v4's NRSC finding is card 10 here (tables/nrsc_direct.tsv and nrsc_nine_via_other_jfc.tsv copied from banking/tables, sha256 in inputs.tsv).
- Card 16's repository claim checked against /home/kevin/code/huang-three-chairmen-ties/README.md (v4): tables/repo_v4_check.tsv, 3 of 3 same totals and people.
- Open: Jandali's second line (memo "Refund or reattribution will be made within 60 days"): counted as filed; Khanna's post-general report (due Dec. 3)
  may show a refund, which would lower Khanna by $3,500 and the set total to $336,550.

v3 (2026-11-30): largest sideways dot shift in the pair sets' final timelines, measured read-only (tables/pair_shift.tsv): hfac v3 0.09 days; hpsci v3 7.19 days; china v3 0.01 days; banking v4 0. This set: under 7 days (check C19).
