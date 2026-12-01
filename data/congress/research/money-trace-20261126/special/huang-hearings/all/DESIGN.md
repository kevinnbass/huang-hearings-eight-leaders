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

# DESIGN note, extended (round 11, v10): height overflow, same cause twice in a row
Rounds 10 and 11 both overflowed cards 1, 12, 13, 17 (and 2) on additions. Redesign this round: each addition took a line out of the same card
(card 13 dropped its duplicate own-reports sentence and per-member line; card 1 shortened its callout; card 12 folded its new sentence into an existing
paragraph). Next: cards 1 (3,300), 7 (3,291), 12 (3,297) and 4 (3,288) are at the limit; the next addition to any of them must move to its own card or
fold a card through cards_dropped.tsv. Attacked by: reader round 5 (planted controls all caught).

# DESIGN note, extended (round 12, v11): height overflow a third time; text owed to two places
What keeps failing: every round that adds required text (rounds 10-12) pushes cards 4, 12, 13, 17 past 3,300 px (defect, same cause three rounds running),
and each fix cuts wording that an older check pinned exactly (C28, C63, F03, F24 had to be re-pinned this round).
Why: these cards carry both the finding and its method; each new rule (R200, R201, first-filed, refunds) adds a method clause to the card that prints the figure.
Redesign (applied in part): a method clause lives once, on card 17, and the figure's card points to it (done: Census/SEC sources, the FEC reattribution rule,
the ActBlue/WinRed gloss now on card 1 only). Next addition to cards 4, 12 or 17 must take a whole card's method paragraph to card 17 or split the card
(card 12: Khanna detail vs. Warren/earlier years) through story.tsv; checks should pin the facts (figures, which filing says what), not whole sentences.
Attacked by: reader round 6 (planted controls all caught); the three measurements B1-B3.

# DESIGN note, extended (round 13, v12): the height rule
Rule (brief r7, after three rounds in which a cut made to fit was flagged): when an addition does not fit, move a self-contained block to another card of the set
where it belongs, or to the sources card, and say so; never trim sentences readers approved, never shrink type. Applied: card 12's counting rules to card 17;
card 17's "Where it ended up" to card 9 and "The appearances" to card 16. Checks C114 pin each moved block to exactly one card. Checks pin facts and blocks, not
cards, so a move re-points a check instead of breaking it (C49, C63, C70, C72 now read the new home).
