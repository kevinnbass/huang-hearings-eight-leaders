# all: the combined Huang set (eight leaders, four committees): tables

Built 2026-11-29 (local; 2026-11-30T04:40Z) by tools/build_tables.py, read-only on the project (inputs and sha256 in tables/inputs.tsv).
Cards: tools/build_cards.py. Checks: tools/checks.py (16 checks, each with a planted control).

| table | one row is | from |
|---|---|---|
| members.tsv | one of the eight: post (as the congress-legislators YAML lists it), committee, counted dollars, rank, people, gifts, receiver ledger columns | M/rankings.tsv; pages/china--cl-committee-membership-current.txt |
| gifts.tsv | one counted gift (65) | M/members.sqlite gifts_card (totals asserted equal to rankings.tsv) |
| givers.tsv | one person (29): dollars and gifts to each of the eight | gifts.tsv |
| where.tsv | member x receiver-ledger kind | rankings.tsv (own_campaign, own_lpac, own_share_unplaced, party_doc, other_doc, in_no_report) |
| chamber_counted.tsv | every serving member (433 House, 100 Senate): counted dollars, rank | rankings.tsv (is_candidate empty) |
| months.tsv | month: dollars to the eight | gifts.tsv |
| bills.tsv | bill family (8): House/Senate numbers, chairmen's Nov. 12 list, Anthropic reports (either-chamber rule), roles of the eight | M/bills/companion_counts.tsv; member_named_bills.tsv (no companion); china/tables/bills.tsv (GAIN AI Act reports without a number) |
| bill_roles.tsv | member x bill: sponsor/cosponsor and date | BILLSTATUS files (M/bills/, china/pages, banking/pages, lanes/mt6-hydesmith/pages) |
| reports.tsv | Anthropic lobbying report naming a bill one of the eight backs (10): registrant, class, posted, families | M/bills/companion_reports.tsv |
| quotes.tsv | a quotation printed on a card, found word for word on its page or post | tools/spec_quotes.tsv; pages/; posts_all.tsv |
| contacts.tsv | a dated contact between a leader and Anthropic (10 events) with its passage | tools/spec_events.tsv; pages/ |
| landmarks.tsv | a shared timeline landmark (letters, appearances, election, Anthropic before the committees) | tools/spec_landmarks.tsv; pages/ |
| posts_huang.tsv | a post naming Huang, Jensen or Nvidia (text match; "Jensen Beach" removed), Oct. 27 to Nov. 26, 2026 | posts_all.tsv (stance never read) |
| posts_span.tsv | member: posts in the collection, first and last date | posts_all.tsv |
| facts.tsv | every computed number the cards print | build_tables.py |
| pair_compare.tsv | this set vs each pair set's pair_summary.tsv / where_ended.tsv | the four pair folders (read only) |
| all_summary.tsv | one row per member for later use | members.tsv, facts |

Pages: 25 files copied (no fetches) from the four pair folders, sha256 in pages/SOURCES.tsv; text versions in pages/txt/ (pdftotext for PDFs).
Build outputs: build/cards_text.tsv, card_numbers.tsv (every printed number with its source), dots.tsv, bars.tsv, jobs.json, capture.json, checks/.

## v5 additions (2026-11-30)
| table | one row is | from |
|---|---|---|
| memo_lines.tsv | a memo line (memo code X) with Anthropic in employer or occupation on the eight's receiving committees' reports; person_counted yes/no | M/filings/<committee>/*.fec |
| conduit_dated.tsv | a counted gift the receiving committee never itemised (dated by ActBlue's report) | gifts.tsv; M/filings |
| contact_acts.tsv | event x member: act under card 5's verbs (met, questioned, wrote to/about, spoke about) or recipient; basis record/context | tools/spec_events.tsv acts |
| negatives.tsv | the measured scoped negatives N8, N9 with controls | tools/negatives.py over the four pair folders' pages |

## v8 tables (Nvidia's side, 2026-11-30)
- nvidia_gifts.tsv: counted lines from people who list Nvidia as employer, copied from N (nvidia-side-20261130/tables/gifts_nvidia.tsv) with filing pointers.
- nvidia_by_member.tsv: per leader, Nvidia dollars, people, gifts, parts (committee reports, conduit-only, notice-only), 2020-2024 apart, Anthropic beside.
- nvidia_confirmed.tsv: the four largest Nvidia lines read on the filings (pages M--*.fec, efile--2034953.fec).
- trade_pac_gifts.tsv, trade_group_members.tsv: SIA/ITI PAC gifts to Mast and Meeks, confirmed on efile pages; member lists (repo sources/trade-groups).
- nvidia_bill_reports.tsv, nvidia_gain_nonum.tsv: Nvidia's lobbying reports naming the set's bills (same rule), with the pair sets' counts.
- khanna_place.tsv: CA-17 counties (Census file), Nvidia HQ address (8-K).
- nrsc_nvidia.tsv: NRSC lines with employer Nvidia (banking table), overlap with Scott's Nvidia givers.
- pair_compare_nvidia.tsv: the pair sets' printed Nvidia figures beside this set's.
