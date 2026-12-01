# DESIGN (hfac card set): what keeps failing, and why (written round 11, 2026-11-30)
1. Height is the binding constraint: every card sits 0-90 px under 3,300, so each added sentence forces cuts elsewhere (rounds 5-11 all record "over 3,300 px" fixes).
2. The cuts drift meaning: context lines (8-K dates, companion rule, NVPAC) migrate between cards; checks pin some (C31, C46) but not all, so readers must re-read moved text.
3. Shared tables lag the measurements (committee_approved_chip_bills.tsv four vs seven; L v1 vs v2): the set copies into tables/ and reports the shared gap rather than editing shared files.
4. Each reader round finds wording, not numbers: numbers are script-registered (C2); prose is not, so every wording fix is a hand edit with one check.
5. Planted controls show both readers catch planted faults (r6: 5 of 5); r3 and r5 each had one miss by read_n.
6. Redesign to stop the loop: give each card a fixed text budget (characters per block) checked in checks.py before capture, so overflows fail fast.
7. Move definitions (card 1 note) to one glossary block on card 9 if the set grows again; card 1 then carries only its point.
8. Read shared measurements by sha256 (C50, C58, C71) so drift fails a check instead of surfacing in a reader round.
9. Attacked by: reader rounds 3-6 (two independent readers each, planted controls). Next: the r7 read on v11.
10. Stop rule: one more clean read (no BLOCKING, no factual POLISH) ends the set's rounds.
11. Height rule (round 7 brief, 2026-12-01): when an addition does not fit, move a self-contained block to another card where it belongs, or to the sources card, and say so; never trim approved sentences; never shrink type. Round 12: the Sept. 8 Axios row moved from card 7 to card 6 (which already carries the report and its quotation); for card 9 no card had room for a block, so its block spacing was reduced (type unchanged) and reported.
