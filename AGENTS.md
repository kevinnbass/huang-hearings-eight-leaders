# For AI agents: how to verify and reproduce this repository

You can check every number on every card here without network access, a database or a key. Start with the one command, then use
the evidence table to walk any number back to its record, then (with network access) re-fetch the records from their official
sites and compare them with the copies here.

**Before relying on any figure, read [`docs/KNOWN_ISSUES.tsv`](docs/KNOWN_ISSUES.tsv)** (set, version, card, issue, status, found_by):
what is known and not yet fixed in the versions in this copy: faults a reader round has found, and limits only later filings can lift
(the post-general reports due Dec. 3, 2026; the lobbyists' reports due Jan. 30, 2027). Read it before relying on a lobbyist figure in
particular. The README
renders it as "Known faults in these versions" under the status paragraph, and the lobbyist table points to the rows that touch it
(`scripts/build_readme.py`; `build_all.py --check` fails while the README and the file differ). The file is kept by hand by whoever
runs the reader rounds; when it is absent or empty the README section is left out.

## 1. The commands

```
python3 scripts/build_all.py --check            # everything: inputs vs manifest, rebuild all five sets in a scratch copy, compare, run every set's checks
python3 scripts/build_all.py --check --sets banking   # one set (the combined set 'all' reads the four pair sets' tables, so build those first)
python3 scripts/verify_data.py                  # only the inputs: each file in data/ against data/MANIFEST.tsv
python3 scripts/build_readme.py --check         # README.md is what its template and the tables give
python3 scripts/build_changes.py --check        # CHANGES.md is what the sets' ROUNDS.md and dispositions give
python3 scripts/make_evidence.py --check        # docs/EVIDENCE.tsv is current
```

`--check` exits 0 only when every rebuilt table, card page and check result equals the committed file byte for byte (after the
normalisation in [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md)) and every set's `checks.py` ends with `FAIL 0`. Its last line
names a log with each step's output. Needs Python 3.12+, Pillow and `pdftotext`; see [requirements.txt](requirements.txt).

## 2. The layout

- `data/congress/research/money-trace-20261126/special/huang-hearings/<set>/` is one card set, as built in the project:
  - `tools/` its own scripts. Run order: [scripts/steps.tsv](scripts/steps.tsv). `checks.py` recomputes each printed number from
    the tables or the records a second way; every check has a planted control that must fail (a check whose control passes is
    itself a failure). The only change from the project's copy is the first line after each docstring (the repository's paths;
    see `scripts/repo_paths.py`).
  - `pages/` the saved sources it cites, with `pages/SOURCES.tsv` (file, sha256, and the address or the project path it came from;
    the columns differ by set).
  - `tables/` every table the cards are drawn from; `tables/facts.tsv` holds the computed numbers (where the set has one).
  - `build/` the card pages (`<set>-<n>.html`), PNGs, `cards_text.tsv` (every card's text), the number register
    (`card_numbers.tsv` or `numbers.tsv`, where the set has one), `checks/` (the last check run).
  - `story.tsv` one line per card: its headline, its one point, why it follows the card before, the rows that prove it.
  - `DATA.md` what each table is and where it comes from; `ROUNDS.md` each version's log; `PREP.md` the set's open questions.
  - `audit*/findings.tsv` an auditor's element-by-element reading (verdict per element); `audit*/dispositions.tsv` what was done.
  - Older versions are kept beside the current one (`tools-vN/`, `tables-vN/`, `build-vN/` without PNGs, `story-vN.tsv`): the
    checks' controls read them.
- `data/congress/...` (other paths), `data/nvidia/...`, `data/huang-three-chairmen-ties/...`: the inputs the tools read, at the
  same relative paths as in the three folders on the owner's machine (`/mnt/data/projects/anthropic/congress`, `~/nvidia`,
  `~/code/huang-three-chairmen-ties`).
- `data/MANIFEST.tsv`: one row per input: `sha256`, `bytes`, `mode` (how it was kept), `original_path`, `original_sha256`,
  `original_bytes`, `original_mtime_utc`, `read_utc`, `source` (official address, or what derived table it is), `what`.
- `IMPORT_MANIFEST.tsv`: every imported set file with the set's version and sha256 (here and in the project) and the file's
  time in the project (the README and CHANGES date each audit and reader round by it). The cards print no version: a set's version
  is the one its `ROUNDS.md` names in its last round heading.
- The README's status line is written by `scripts/build_readme.py` (`status_line()`) from the audit folders, `docs/IN_PROGRESS.tsv`
  and the Nvidia-side measurement's log; `docs/STATUS.txt` is no longer read.
- `scripts/reader_rounds.py`: one summary of every audit and reader round (date, readers, verdict counts, planted faults caught and
  missed, wrong numbers not planted, dispositions) that both `build_readme.py` and `build_changes.py` print.
- `cards/<set>/NN.png|html`: copies of the current cards.

## 3. Where each number comes from

[`docs/EVIDENCE.tsv`](docs/EVIDENCE.tsv), one row per printed number: `set`, `card`, `part`, `printed`, `basis`,
`registered_as`, `table` (path), `table_row`, `table_from` (the set's DATA.md line, or the fact's own recipe), `data_files`,
`source_urls`. `basis` is `registered` when the set's builder logged that number with its source as it printed it (the combined
set, Foreign Affairs, Banking); `matched by value` when the number was matched to a table cell after the fact (Intelligence,
China: those sets have no register, and their `checks.py` recomputes the numbers); `registered (not from a table)` for literals
(a party letter, a form name, an axis tick). For money, `source_urls` lists the FEC filings the gifts are in.

To trace one number by hand: find its card in `build/cards_text.tsv`, its row in `docs/EVIDENCE.tsv`, the fact or cell in
`tables/`, the input named by the set's `DATA.md` or `tools/build_tables.py`, and the record in `data/` (sha256 in
`data/MANIFEST.tsv`) or `pages/` (sha256 in `pages/SOURCES.tsv`).

## 4. Re-fetching the records from their official sites

Compare what you fetch with `original_sha256` in `data/MANIFEST.tsv` (or `sha256` in a set's `pages/SOURCES.tsv`).

| Kind | Where | How |
|---|---|---|
| FEC electronic filings (`*.fec`) | `https://docquery.fec.gov/dcdev/posted/<filing id>.fec` | the filing id is the file name. Where `mode` is `fec_lines`, the copy here holds only the lines the build reads, with individuals' street fields emptied; the whole filing's sha256 is `original_sha256`. |
| Senate lobbying reports (LD-2), registrations (LD-1), contribution reports (LD-203) | `https://lda.senate.gov/filings/public/filing/<uuid>/print/` (form); `https://lda.senate.gov/api/v1/filings/<uuid>/` (JSON; the API also answers at lda.gov) | the uuid is in the file name (`ld2-<uuid>.html`) or the table row. |
| Bill status | `https://www.govinfo.gov/bulkdata/BILLSTATUS/119/<hr|s|hres>/BILLSTATUS-119<type><number>.xml` | govinfo updates these files when a bill moves; a later copy may differ from the one here in its update dates and actions. |
| Committee letters, releases, hearing notices and transcripts | the address in the set's `pages/SOURCES.tsv` | some rows give the project path a page was copied from instead of its address; the page itself usually names its address. |
| Posts on X | the `url` column of `posts_all.tsv` | the collection holds posts from Oct. 27 to Nov. 26, 2026 only. |
| Members, committees, posts | `https://unitedstates.github.io/congress-legislators/` (the `cl-*` pages) | |

Not official records, and not re-fetchable as such: the project's derived tables (`rankings.tsv`, `donor_gifts.tsv`,
`bills/*.tsv`, `jfc_all/`, `lobbyists/`, `network/`, `complete/`, the `members.sqlite` subset, the Nvidia project's tables).
Each is built from the records above by the owner's project, whose code is not in this repository; the set tools cross-check
their totals against the filings where they can (for example the Banking set's `tables/warren_zero_check.tsv`, and each set's
`checks.py`). `data/congress/scripts/member_db.py` and `data/congress/scripts/alt_member_dossier_x.py` are a stand-in and an
extract written by the import (their headers say which); `data/congress/scripts/dot_timeline.py` is the project's own file.

## 5. What is not copied, or not whole

- The project's member database (over 1 GB): only the tables the tools query (`members.sqlite`, rows as stored, with their indexes).
- The project's script `member_db.py`: not run and not copied; its saved output for the two Intelligence leaders is vendored.
- The project's shared card builder: only `nvidia_facts()` and the five helpers it calls are copied, verbatim.
- FEC filings that the build reads only in part (mode `fec_lines` in `data/MANIFEST.tsv`: the NRSC's reports, AnthroPAC's and one more committee's): the lines read.
- Two receipt tables of the China committee's leaders: the header and the lines naming Nvidia.
- The owner's scratch paths are replaced by `<scratch>` in the posts collection and in the Intelligence set's member records.
- A reader round still in progress (`audit-r7/` and `r7-planted.tsv` now; `scripts/import_from_project.py` IN_PROGRESS): left out until
  it has dispositions; `docs/IN_PROGRESS.tsv` lists them and the README's status line names them.
- Paths of the owner's machine that no rebuild needs (a Downloads folder in a style comment, a rendering venv, other projects):
  rewritten to `<owner's machine>/<file name>` by the import, and by `build_all.py` in every rebuilt file (one rule,
  `scripts/repo_paths.py` `scrub_local()`); `docs/LOCAL_PATHS_REWRITTEN.tsv` lists each file and how many.
- PNGs of superseded card versions; the sets' agent prompts; auditors' scratch folders; every file whose name says it holds planted
  faults, except the control files a set's checks read: the readers' fault-planted copies of the cards (`audit-v4/copy_n|copy_s`,
  `audit-r2/` and `audit-r3/copy_n|copy_s`, each with a `CONTROL_COPIES_README.txt`) and the tables of planted faults
  (`all/audit-v4/audit-v4-planted.tsv`, `audit-r2-controls/r2-planted.tsv`, `audit-r3-controls/r3-planted.tsv`, each folder with a
  `CONTROL_README.txt`; `audit-r4-controls/`, `audit-r5-controls/` and `audit-r6-controls/` likewise), moved under audit folders, the
  checks' paths following.
- News reports and organisations' pages (anything under copyright that is not an official record) are NOT kept whole. The list is
  `scripts/excerpt_pages.tsv`; for each, the set's `EXCERPTS.tsv` gives `url`, `read_utc`, `full_sha256`, `full_bytes`,
  `excerpt_sha256`, `excerpt_bytes`, `passages`. The file under the page's own name in `pages/` is a plain-text excerpt (it begins
  "EXCERPT, not the whole page."): every passage a card quotes or relies on, with about one sentence of context on each side,
  passages separated by "[…]" (how passages are chosen: `scripts/excerpts.py`). The set tools read the excerpts as they read the
  page; for a PDF excerpt, `scripts/shims/pdftotext` (first on PATH during builds) prints its text. In the sets' `pages/SOURCES.tsv`
  the sha256 of these files is the excerpt's; `EXCERPTS.tsv` keeps the whole page's. To check a passage against the whole page:
  fetch `url` (or an archived copy from around `read_utc`), and compare its sha256 with `full_sha256`; a live page may have changed.
  `build_all.py --check` alters one letter of a quotation in an excerpt, per set, and requires the set's checks to fail.
- Official records stay whole: FEC, LDA and govinfo records; committee pages, letters, releases and hearing transcripts published
  by Congress or its members; members' own posts on X; the congress-legislators files.
- What differs from the project's own files because of the excerpts (text copies of excerpted pages, sha256 columns that record
  them) is listed in `docs/DIFFERS_FROM_PROJECT.tsv`; the import refuses to finish if any card page or card text differs.

## 6. Known open questions

Each set's `PREP.md` lists its own; in short:
- Joint fundraising committees whose reports do not yet show where the money went (Crawford's and Scott's); post-general reports
  were due Dec. 3, 2026, after these cards.
- The Nov. 12, 2026 letter to Huang is an image; its quoted sentences rest on a reading checked by eye (no OCR was run here).
- Bill report counts: the cards count a report that names either chamber's version; reports naming a bill without its number are
  stated apart. The sets and the three-chairmen repository differ in basis in places; `xcheck-20261130/xcheck.tsv` lists each.
- The posts collection covers Oct. 27 to Nov. 26, 2026 only.
- The combined set's `PREP.md` lists the disagreements between the pair sets that it states rather than fixes.
- The combined set compares its totals with the three-chairmen repository by reading that repository's README table as text. The
  README version it read is vendored here (`data/huang-three-chairmen-ties/README.md`, mode `version_read_by` in the manifest: taken
  from that repository's history by the sha256 the set recorded), so nothing here depends on the live README. Reading the
  repository's own data table instead would need a change to the set's code, not only a path; it is left to the set's builder.

## 6a. Rerunning the Nvidia-side count

The sets' Nvidia figures come from one measurement, kept here in
`data/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/`: `READ_SUMMARY.txt` (what was counted and
found), `CHECKS.txt` (its checks, each with a control), `ROUNDS.md`, `tables/` (what the sets read: `by_member.tsv`, `gifts_nvidia.tsv`,
`by_giver.tsv`, `pac_gifts.tsv`, the Anthropic control `control_anthropic.tsv`), `raw/`, `lake/`, `nvpac/`, `bulkfile/` and `tools/`.

- **What this repository reruns:** `python3 scripts/build_all.py --check` rebuilds every set from those tables and checks every Nvidia
  figure the cards print against them. It does not recount the measurement.
- **Recounting it** needs the owner's project, not this copy: the FEC e-filing archive the tools scan (every ActBlue and WinRed report
  in force, about 74 GB, and every filing of the eight leaders' committees), the FEC bulk file `indiv26`, and the project's own ledger
  code (`scripts/fec_member_money.py`, whose `lines_for` the count runs with only the employer word changed). In the project, from the
  measurement's folder, in this order (each reads its parser first: none takes `--help`; each skips work already done):
  1. `python3 -I tools/bulk_scan.py raw [--jobs N]` - raw byte scan of the archive into `raw/<file number>.tsv` (resumable).
  2. `bash tools/indiv26_grep.sh` - the bulk-file lines into `bulkfile/` (idempotent).
  3. `python3 -I tools/count.py` - the count, by the project's ledger code, Nvidia and the Anthropic control.
  4. `python3 -I tools/pac_scan.py` - gifts from Nvidia's PAC (NVPAC) and the trade groups' PACs.
  5. `python3 -I tools/write_tables.py` - the tables.
  6. `python3 -I tools/checks.py` - writes `CHECKS.txt`; exits 1 on any FAIL. Its K3 must reproduce every Anthropic figure.
  Then re-import (section 7): the sets read the new tables, and `--check` shows every card that changes.
- **Saved pages the sets cite by sha256** (in their `pages/SOURCES.tsv`) are kept byte for byte, local paths and all: the import's path
  rewrite skips them, so the checks that re-hash them pass. A few short passages a check reads and no card quotes (a post's byline and
  date) are added to excerpts by hand in `scripts/excerpt_extra.tsv`.
- **The limit, the same sentence on every set's cards** (the README quotes it by script and fails if the sets differ): "A committee
  must list a giver by name only once that person's gifts to it pass $200; smaller givers that neither the committee nor an online
  giving platform (ActBlue, WinRed) lists carry no employer in the record and are counted for neither company." Each set saved the
  FEC rule pages it rests on in its `pages/` (`fec-rule-*`).
- **Due next:** the committees' post-general reports (due Dec. 3, 2026), NVPAC's next report, and ActBlue's and WinRed's reports after
  Oct. 14, 2026 (the measurement's `ROUNDS.md`, "Next round must check first").

## 6b. Rerunning the lobbyist count (both companies' firms), v3

The sets' lobbyist figures come from `data/congress/research/money-trace-20261126/special/huang-hearings/lobbyists-both-20261130/`:
`READ_SUMMARY.txt` (written by `tools/summary3.py`; every figure summed from `tables/`), `tables/by_member.tsv` (the source of every
figure the README prints: `*_total_usd` with the committees' reports, `*_lobbyist_reports_basis_usd` by the lobbyists' own reports
alone), `tables/gifts.tsv` (every item, with its class and whether it is counted), `tables/coverage.tsv` (one window: every report and
48-hour notice of the 22 committees on file on Nov. 30, 2026), `CHANGES_v2.tsv` and `CHANGES_v3.tsv` (every cell each version changed, with why; v1's tables in
`tables-v1/`, v2's in `tables-v2/`), `tables/in_doubt.tsv` (lines whose names match a lobbyist but whose filings show no tie to the firm: not
counted; the README states how many), `raw/` (the lda.gov responses with `raw/MANIFEST.tsv`), `fec/`, `lake/`, `tools/`. Its FEC-line caches (`work/fec_lines*.json`,
276 and 395 MB) are not copied; its small work files are.

- **What this repository reruns:** `build_all.py --check` rebuilds the sets from those tables; the combined set's checks C73 and C77 hold
  its printed totals to the sums of `by_member.tsv`.
- **Recounting it** needs the owner's project (the committees' e-filings, the FEC API, the project's database for 2023-2024). In the
  project, from the measurement's folder (read each tool's parser first; none takes `--help`): `tools/fec_fetch2.py` and
  `tools/fec_pacfiles2.py` (move `fec/api/*-filings-*` aside first to refresh), `tools/fec_lines2.py`, `tools/gifts2.py`,
  `tools/recipient2.py`, `tools/combine2.py`, `tools/changes2.py`, `tools/summary2.py`, then `tools/checks2.py` three times (exit 1 on any
  FAIL). Then v3's name test (`tools/namematch3.py`, `tools/decide3.py`), in its `ROUNDS.md` order: `tools/gifts3.py`, `tools/recipient3.py`
  (about 12 minutes), `tools/combine3.py`, `tools/changes3.py`, `tools/post3.py` (database queries), `tools/controls3.py` three times,
  `tools/cards3.py`, `tools/summary3.py`. New LD-203s: `tools/fetch.py <outdir> <slug> <url>` first (2.1 s apart; skips pages already saved), then `tools/roster.py`.
- **Due next:** the committees' post-general reports (Dec. 3, 2026), LD-2s for the fourth quarter (Jan. 20, 2027), LD-203s for July to
  December 2026 (Jan. 30, 2027), senators' year-end reports (Jan. 31, 2027).

## 6c. The measurements of the round-6 and round-7 versions

Each is kept here with its summary, tables, checks and tools; rerunning any of them needs the owner's project (the data each scans is far
larger than this repository). In each case read the measurement's own `ROUNDS.md`, "Next round must check first", before a rerun.

- **Chip-export bills** (`data/congress/research/money-trace-20261126/special/chip-bills-gap-20261130/`; read by the sets: `leaders.tsv`,
  `bills.tsv`, `contradictions.tsv`, `READ_SUMMARY.txt`, `pages/`). `bills.tsv` classes every bill and resolution of the 119th Congress
  that might be a chip-export measure (`in`: 22; `borderline`; `out`); `leaders.tsv` gives each of the eight's chip-export bills with the
  number of Anthropic's and Nvidia's lobbying reports naming it (the README's table). Rerun in the project: `tools/scan_bulk.py <zip_dir>
  <out.jsonl>` over govinfo's bill-status zips, then `tools/candidates.py`, `tools/project_rule.py`, `tools/analyze.py`, `tools/cards_scan.py`,
  `tools/controls.py` (each prints its usage in its docstring; read it first).
- **Nvidia spellings and refunds** (`.../huang-hearings/nvidia-side-20261130/spelling-v2/`; read by the sets: `by_member_v2.tsv`,
  `by_giver_v2.tsv`, `new_lines.tsv`, `refunds.tsv`, `first_filed.tsv`, `cards_affected.tsv`, `READ_SUMMARY.txt`, `CHECKS.txt`,
  `raw/2024347.tsv`, and the 2022-cycle lines naming McIntyre from `lake/own_2024.tsv`). Corrects Nvidia-employer figures for misspelt
  employers ("Nuidiacarp", "NUIDIA CORP"), first-filed lines later amended (ruling R11) and refunds; the README's Nvidia column reads
  `by_member_v2.tsv` (`p2526_corrected`, `p2526_people`; its row "the eight" for the totals). Its raw byte scans and bulk and database
  extracts (780 MB) are not copied, except the two files above. Rerun in the project: `tools/scan_raw.py <out_dir> [--jobs N]` (skips files
  done), `tools/recount.py`, `tools/recount.py --plant`, `tools/tables.py`, `tools/checks.py` (exit 1 on any FAIL), `tools/summary.py`.
- **Earlier election cycles over every committee** (`.../nvidia-side-20261130/spelling-v2/committees-v3/`, round 7; read by the sets and the
  README: `by_member_v3.tsv`, `committees.tsv`, `added_lines.tsv`, `shared_context.tsv`, `refunds_v3.tsv`, `READ_SUMMARY.txt`, `CHECKS.txt`).
  Lists every committee of the eight, 2020-2026 (FEC linkage, committee and transfer files), and adds the gifts on committees the earlier
  list lacked (for Warren, Warren for President, Inc.); the README's earlier-cycles sentence reads `by_member_v3.tsv` (`p2020_24_*`).
  Rerun in the project with its `tools/` (`committees.py`, `ids.py`, `early3.py`, `scan_raw_added.py`, `fuzzy_added.py`, `recount3.py`,
  `tables3.py`, `checks3.py`, `summary3.py`); its `ROUNDS.md` says what each wrote. Read that and each parser first.
- **Employers on two filings** (`data/congress/research/money-trace-20261126/special/employer-conflicts-reverse-20261130/`; read by the sets:
  `conflicts.tsv`, `card_sentences.tsv`; ruling R201 in `data/congress/research/money-trace-20261126/rulings.tsv`). Pairs every counted gift
  with the other filing of the same gift and compares the employers, in both directions. Rerun in the project: `tools/raw_conduits.py`
  (resumable), `tools/measure.py`, `tools/checks.py`, `tools/summary.py`.

## 7. Updating from the owner's project

Only on the owner's machine, one command: `python3 -I scripts/import_from_project.py [--trace-dir DIR]`. It copies the sets (tools'
paths rewritten, news and organisation pages turned into excerpts, planted-fault files left out), vendors the inputs in
`scripts/inputs.tsv`, then runs every set's steps under strace against the project's own folders (in a sandbox that can write only
its scratch mirror) and adds every input the steps open that the list lacks, as a whole file with a manifest row; it stops, listing
the path, if such an input is over 50 MB or lies outside the three roots (the project, `~/nvidia`, the three-chairmen repository).
It then rebuilds the sets in place from `data/`, requires every card page and card text to equal the project's byte for byte, and
copies the cards. Then: `python3 scripts/build_all.py --check`. Rounds of this repository: [docs/ROUNDS.md](docs/ROUNDS.md).
