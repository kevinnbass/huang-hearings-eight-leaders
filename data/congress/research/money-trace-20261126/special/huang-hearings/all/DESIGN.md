# DESIGN note (round 8, 2026-11-30): the build-order fault

What keeps failing: rounds 6 and 7 each built the cards from tables older than an edited spec file (spec_events.tsv E06), so a card
shipped stale text until caught by eye (same cause twice in a row: install order). Round 6 also hit the round-6 design-note rule.

Redesign: build_cards.py refuses to run while tables/facts.tsv is older than build_tables.py or any tools/spec_*.tsv
("run tools/build_tables.py first"); checks.py C52 fails while that holds or while build/cards_text.tsv is older than the tables
(control: a spec made newer). The order is enforced, not remembered.

Also found by eye this round (defect, card 2): each lane's rule was drawn with the previous lane's height, so a mark could sit
outside its lane (Khanna's Sept. 2026 triangle). Fixed; C53 checks every gift, bill and post mark against its own lane's bounds.

Who attacked it: the build round itself (no outside reader yet); the next reader should look at card 2's lanes and PAC line.

# DESIGN note, extended (round 10, v9, 2026-11-30): what keeps failing

Round 10 is a fixed design-note round (round 6 and every fourth after). Causes across rounds 6-10: install order (6, 7: stale tables),
then height overflow after each addition (rounds 6, 8, 9, 10: cards 1, 2, 5, 11, 16/17 near 3,300 px each time; defect), and figures
taken from summary text rather than rows (round 10: the measurement's READ_SUMMARY and the launch message said Anthropic's firms $10,000;
the rows sum to $9,500).
Redesign: (1) every figure printed comes from a table by script, and each aggregate is asserted equal to the sum of its per-member cells
and of the gift rows (build_tables.py lobbyist block; checks C77 with the summary's $10,000 as its control); (2) checks read the current
cards under their v8 numbers (page 13 -> key L), so a new card does not silently re-point older checks at the wrong page; (3) height:
cards 1, 2, 4, 5, 7, 11 and 17 sit within 40 px of 3,300; the next addition to any of them must take a line out or move to its own card.
Who attacked it: reader round 4 (two readers, planted controls all caught); the coordinator's correction on the $9,500.
