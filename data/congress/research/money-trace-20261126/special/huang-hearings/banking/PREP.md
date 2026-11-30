# Banking pair: for the session

## Tables the session should register (members.sqlite / DATA.md), when it chooses
- `special/huang-hearings/banking/tables/pair_summary.tsv` (read by the combined four-pair set).
- `tables/warren_zero_check.tsv` (the negative with its control), `tables/fund_q3.tsv`, `tables/fund_transfers_q3.tsv`, `tables/bills.tsv`, `tables/events.tsv`.
Nothing shared was edited.

## Hearing sources
Official: the committee's own notice (pages/banking_huang_scheduled.html, sha256 in pages/SOURCES.tsv): Thursday, Dec. 3, 2026, 10:00 a.m., open session, hybrid, "Protecting America’s AI Advantage: Oversight of U.S. Export Controls", witness Jensen Huang. The brief's list said "behind closed doors" for the House hearings only; this one is open by its notice. Lutnick: Scott's letter of Nov. 12 asks him to appear on Dec. 10 (pages/scott_letters_20261112_p3.jpg), not Dec. 3; no committee notice for Dec. 10 was found on disk.

## Open questions
1. Warren reposted a reporter's post saying she "will likely chair the Senate Banking Committee in about six weeks". Not used (a forecast in a repost). If the Senate majority changes in January, the lead's roles change; the session may want a line.
2. Scott's $75,000: the fund's next report (Oct.–Dec. 2026) may attribute shares; where_it_went then changes. Re-run build_tables.py after new filings.
3. Punchbowl roundtables (card 6) rest on a search-index excerpt (publisher 403); kept with that label. Drop if the session wants only full pages.
4. The June 11 hearing words come from a third-party transcript (scribehawk); no official transcript is saved.
5. Givers' names are printed as filed. Two of the nine (Ehrlich, Lofgren) have their own special folders in the project; nothing from them is used here.
6. Lake: lake.fec_itcont_2026 was queried first for the Warren negative, but its rows end with the April 2026 ingest (Scott's July gifts absent, so its control fails); the test uses the filings on disk instead.
