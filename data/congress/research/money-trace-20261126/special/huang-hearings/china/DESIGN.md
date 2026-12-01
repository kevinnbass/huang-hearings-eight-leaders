# DESIGN (china set) — what keeps failing, and the redesign (round 11, 2026-11-30)
1. Height: rounds 7-11 each ran cards 3, 4 or 10 past 3,300 px and cut text to fit. Cause: every finding adds words to the three cards that already sit at the limit.
   Redesign: a per-card word budget in build_cards (assert visible words <= budget before capture), and new notes go to a card with room (5, 6, 7, 9) or replace a line.
2. Scans that read only what matches: v10's employer scan kept conduit lines naming a company, so it could not see the other side of a conflict. Rule: a comparison
   scan reads every line of both sources for the pair's committees, then filters; its control is a planted partner line with another employer.
3. Identity by surname: matching gifts on surname alone paired two Alvarezes. Rule: surname + first initial, date +/- 3 days, amount to the cent.
4. Shared tables move under the set (member_subject_bills took the chip fix mid-round). Rule: build_tables asserts its outputs against the measurement (leaders.tsv), not against
   the table's count, and removes from "more" any bill already on a card.
5. Pinned-string checks break on every wording fix (12 this round). Keep them, but each new wording fix adds its own check with the previous build as control.
6. Readers miss plants (S missed "paid them"): verb and wording rules are now script checks on every visible word (C91, C92), not left to the reader.
Attacked by: reader rounds 3-6 (N and S), the cross-check, and the controls on build-v10.
7. Height rule (round 12; the coordinator's r7 brief, after three rounds where a cut made to fit was then flagged): when an addition does not fit, move a
   self-contained block to the card where it belongs or to the sources card, say so, and check the move (C101: block word for word at its new place, gone from
   the old). Never trim a sentence readers approved; never shrink type. Round 12 moved the bills sources block (10 -> 6), kept the small-gift sentence on
   card 1 only, and left card 4's Dec. 1 row to card 1 and the figure label.
8. Measurement drift: shared measurements are re-run under the set (lobbyists v2 -> v3 mid-round). Copies carry a version prefix (lob2-, lob3-); the old rows
   are marked SUPERSEDED, never deleted; a sha check against the source fails first when a measurement moves.
