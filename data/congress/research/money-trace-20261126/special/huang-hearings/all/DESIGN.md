# DESIGN note (round 8, 2026-11-30): the build-order fault

What keeps failing: rounds 6 and 7 each built the cards from tables older than an edited spec file (spec_events.tsv E06), so a card
shipped stale text until caught by eye (same cause twice in a row: install order). Round 6 also hit the round-6 design-note rule.

Redesign: build_cards.py refuses to run while tables/facts.tsv is older than build_tables.py or any tools/spec_*.tsv
("run tools/build_tables.py first"); checks.py C52 fails while that holds or while build/cards_text.tsv is older than the tables
(control: a spec made newer). The order is enforced, not remembered.

Also found by eye this round (defect, card 2): each lane's rule was drawn with the previous lane's height, so a mark could sit
outside its lane (Khanna's Sept. 2026 triangle). Fixed; C53 checks every gift, bill and post mark against its own lane's bounds.

Who attacked it: the build round itself (no outside reader yet); the next reader should look at card 2's lanes and PAC line.
