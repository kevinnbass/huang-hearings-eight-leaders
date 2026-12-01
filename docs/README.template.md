# Jensen Huang before Congress: the eight committee leaders and the records that tie them to Anthropic

<!-- This file is written by scripts/build_readme.py from docs/README.template.md: edit the template, not README.md. Every number below is filled from the sets' tables and card text. -->

**Status: {{STATUS}} Versions in this copy: {{VERSIONS}}. Every table and card page here is rebuilt from the records in
[`data/`](data/) by one command, and checked: see [Rebuild everything](#rebuild-everything). A gift is the person's own money.
A record shows dates, not a motive. A lobbying report names a bill, not a position.
{{KNOWN_FAULTS}}
## The combined set: {{N_ALL}} cards on all eight leaders

Jensen Huang, the head of Nvidia, faces four congressional committees: three House committees on Dec. 1, 2026 (a closed-door,
transcribed interview) and the Senate Banking Committee on Dec. 3 (an open hearing). These cards are about the chair and the
ranking member of each. Click a card to open it full size (1,290 pixels wide).

{{CARDS:all}}

## Each committee's own set

### House Foreign Affairs: Brian Mast (chair) and Gregory Meeks (ranking member)

{{CARDS:hfac}}

### House Intelligence: Rick Crawford (chair) and Jim Himes (ranking member)

{{CARDS:hpsci}}

### House Select Committee on the Chinese Communist Party: John Moolenaar (chair) and Ro Khanna (ranking member)

{{CARDS:china}}

### Senate Banking: Tim Scott (chair) and Elizabeth Warren (ranking member)

{{CARDS:banking}}

## What this is

Five sets of cards, made for social media, about the eight people who lead the committees Huang faces, and the public records
that tie each of them to Anthropic, the maker of the Claude AI models. The
records are of four kinds: gifts from people who list Anthropic as their employer, as the members' committees reported them to the
Federal Election Commission (FEC); gifts from Anthropic's political action committee (AnthroPAC); lobbying reports filed for
Anthropic that name a bill one of the eight sponsors or cosponsors; and dated contacts, letters, hearings and posts.

This repository holds the cards, the tables every number on them comes from, the primary records those tables are built from,
the scripts that rebuild it all, and the audits the cards went through.

## The short version

{{LEADERS}}

- {{N_WITH}} of the eight received gifts from people who list Anthropic as their employer: {{TOTAL}} in {{N_GIFTS}} gifts from {{N_PEOPLE}} people, by
  the FEC filings on file {{FILED}}. Warren received none. Counted the same way, people who list Nvidia as their employer gave
  {{NV_TOTAL}} from {{NV_PEOPLE}} people, to {{NV_WITH}} of the eight. Both totals have the same limit, in the words all five sets print:
  "{{SMALL_GIFT}}"
- {{EARLIER}}

Gifts from lobbyists and PACs of firms registered to lobby for each company (from
`data/congress/research/money-trace-20261126/special/huang-hearings/lobbyists-both-20261130/tables/by_member.tsv`):

{{LOBBYISTS}}

A lobbyist's gift is the lobbyist's own money; most of these lobbyists were not named on the firm's filings for that company; a firm
lobbies for many clients; these sums are never added to the employer-listed totals above; and the lobbyists' reports for July to
December 2026 are due Jan. 30, 2027. {{LOB_DOUBT}}{{LOB_FAULTS}}

Chip-export bills the eight sponsor or cosponsor ({{CHIP_N}} measures), and how many lobbying reports filed for each company name each
(the bill, its companion in the other chamber, or its title; counts in the order of the bills; from
`data/congress/research/money-trace-20261126/special/chip-bills-gap-20261130/leaders.tsv`). A lobbying report names a bill, not a position.

{{CHIP_BILLS}}

- Anthropic's lobbying reports, through the {{LOBBY_THROUGH}}, name {{N_BILLS}} bills that one or more of the eight sponsor or
  cosponsor, in {{N_REPORTS}} reports.
- "Rank" is the member's place among every serving member of the same chamber, by the same count, members with nothing included.

## Rebuild everything

```
python3 scripts/build_all.py --check     # rebuild every table and card page in a scratch copy and compare with the committed files
python3 scripts/build_all.py             # rebuild in place, render the PNGs, copy the cards, rewrite this README and docs/EVIDENCE.tsv
```

It needs Python 3.12 or later (it was built and checked with {{PYVER}}), Pillow, and `pdftotext` (poppler-utils). The full
build also needs Playwright with Chromium and the fonts Inter and Noto Serif: see [`requirements.txt`](requirements.txt). No
network, database or key is used. `--check` runs, in order:

1. `scripts/verify_data.py`: every file in `data/` against its sha256 and size in [`data/MANIFEST.tsv`](data/MANIFEST.tsv);
2. for each set, its own tools (the order is in [`scripts/steps.tsv`](scripts/steps.tsv)): the tables, the card pages, then
   `checks.py`, which recomputes each printed number a second way and runs a planted control for every check (a check whose
   control passes is itself a failure);
3. a byte-for-byte comparison of every rebuilt table, card page and check result with the committed one.

It exits non-zero on any difference or any failed check. What is normalised before comparing (paths, the PNGs, file times) is
listed in [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md). A run from a fresh clone, with the owner's project folders
hidden from the process, is recorded in [`docs/CLEAN_CLONE_CHECK.txt`](docs/CLEAN_CLONE_CHECK.txt). The checks at this version:

{{CHECKS}}

An AI agent that wants to verify or extend this should start with [`AGENTS.md`](AGENTS.md).

## How every number is counted

- **Gifts from people who list Anthropic as their employer.** A gift counts when the giver filed Anthropic as employer (on a
  few lines the committee filed it in the occupation field; the cards say where), it went to the member's
  campaign committee, leadership PAC or joint fundraising committee, and it is in the committee's own FEC report. Refunds are
  netted. There is no start or end date: every report on file counts, through the filings on file {{FILED}}. Each gift is dated
  by the receiving committee's report.
- **Joint fundraising committees.** A gift to a joint fundraising committee counts in full for the member whose committee it is
  (the gross gift). Where the money ended up is shown apart, from the reports that split it; some joint committees have not yet
  filed the report that shows where the money went.
- **People.** One person is one name, joined across committees by the project's record. Givers are named as the filings print
  them, with the employer and occupation as filed. Street addresses are never printed on a card.
- **AnthroPAC.** A gift from Anthropic's PAC is dated by the day the PAC's own report says it sent it; the date the receiving
  committee reported it is kept beside it. AnthroPAC's gifts and lobbyists' gifts are not added to these totals.
- **Bills and lobbying reports.** A bill is "theirs" when the bill record (govinfo) lists the member as sponsor or cosponsor. A
  lobbying report counts for a bill when it names the bill or its companion in the other chamber. Reports filed by Anthropic
  itself and by firms it hired are both counted and shown apart. Reports that name a bill without its number are stated apart.
- **Reattributions.** When a committee reports that part of a gift is reattributed to another person (memo lines under the FEC's
  rules), the part reattributed counts as the gift of the person it names if that line files Anthropic as employer, dated by the
  reattribution, and the negative part is taken off the giver it came from. See [`CHANGES.md`](CHANGES.md).
- **Posts.** Posts on X come from the project's collection ({{POSTS_WINDOW}}); a post is matched by its text; reposts are labelled.
- **Quotations.** Every quotation is checked word for word against a saved page or post.

## What the records do not show, and what is still to come

- Why anyone gave, wrote, lobbied or acted. A gift is not a vote. A lobbying report names a bill, not a position.
- What was said at any meeting, or at the interviews and the hearing.
- Where the money given to some joint fundraising committees ended up: their reports covering it are not yet on file.
- Filings not yet on file when the cards were built. What the cards themselves say is still due:
{{STILL_TO_COME}}

## Where each source came from

{{SOURCES}}

Public records are kept as filed, names and all. Where a build needs a whole FEC filing (because a table records its sha256, its
line count or a line number), the filing is kept whole, and it carries the street addresses of individual givers as the FEC
publishes them; so do the lobbyists' contribution reports (LD-203) that one set copies with their sha256, and the text the
combined set extracts from one whole filing. Where the build reads only some lines of a filing, only those lines are kept, and the street-address fields of
individuals are emptied (the build never reads them). [`data/MANIFEST.tsv`](data/MANIFEST.tsv) says which, file by file, with
the original's sha256 and size so that the whole filing can be fetched from the FEC and compared. Official records (FEC, Senate lobbying and govinfo records, committee pages, letters, releases and hearing transcripts
published by Congress or its members, members' own posts on X) are kept whole in each set's `pages/` folder, with their sha256
in `pages/SOURCES.tsv`.

**News reports and organisations' pages are not kept whole.** {{EXCERPTS}} For each, the set's `EXCERPTS.tsv` gives the page's
address, when it was read, and the sha256 and size of the whole saved page; the file under the page's own name in `pages/` is an
excerpt: each passage a card quotes or relies on, with about one sentence of context on each side. The sets' quotation checks
read these excerpts, and `--check` proves on each set that a quotation altered by one letter in an excerpt fails them. To see a
whole page, open its address (or a web archive's copy of it) and compare its sha256 with `full_sha256` (a live page may have
changed since it was read).

## The audits and the cross-check

Each set was read element by element by an auditor that did not build it, working from the cards and the saved records, and each
finding that was not a plain confirmation got one written disposition. Then came rounds of two independent readers each: a numbers
reader (every number and quotation against the primary records) and a story-and-fairness reader, each reading a copy of the cards
into which faults had been planted on purpose, to show whether the reader catches them. On Nov. 30, 2026 the sets were also
cross-checked against each other and against the published three-chairmen repository. The cards carry no version label; their
footer points here.

{{VERSION_TABLE}}

{{READER_ROUNDS}}

{{AUDITS}}

{{XCHECK}}

Every finding that was not a plain confirmation and what was done about it, round by round, every version, and the counting rule for
reattributions applied on Nov. 30, 2026, with the lines it touches across Congress: [`CHANGES.md`](CHANGES.md).

## Layout

| Path | What |
|---|---|
| `cards/<set>/NN.png`, `NN.html` | the cards, numbered as in the set |
| `data/congress/research/money-trace-20261126/special/huang-hearings/<set>/` | each set: `tools/` (its builders and checks), `pages/` (saved sources), `tables/`, `build/`, `story.tsv` (one line per card: its point and why it follows), `DATA.md`, `ROUNDS.md`, `audit*/` |
| `data/congress/...`, `data/nvidia/...`, `data/huang-three-chairmen-ties/...` | the inputs the tools read, at the same relative paths as on the owner's machine |
| `data/MANIFEST.tsv` | every input: sha256, size, how it was kept, its original's sha256 and size, its source address |
| `IMPORT_MANIFEST.tsv` | every set file imported, with its version and sha256 |
| `scripts/` | `build_all.py` (rebuild and check), `import_from_project.py` (the owner's import), `build_readme.py`, `make_evidence.py`, `build_changes.py`, `render_png.py` |
| `docs/` | `EVIDENCE.tsv` (where each printed number comes from), `REPRODUCIBILITY.md`, `CLEAN_CLONE_CHECK.txt`, `ROUNDS.md` |

## Who made this

The cards, the tables, the scripts and this file were drafted with Claude, a model made by Anthropic, working at the direction
of the repository's owner. Anthropic is a subject of the cards. For that reason every number is tied to a record a reader can
open, the records are in this repository with the code that rebuilds every number from them, each set was audited element by
element, and the corrections made on the way are listed in [`CHANGES.md`](CHANGES.md).

## Licence

The scripts are under the MIT License; the cards, the tables and the text written for this repository under CC BY 4.0. Copies
of public records are reproduced as published; quoted passages belong to their authors. See [`LICENSE.md`](LICENSE.md).
