# How the rebuild is compared, and what is normalised

`python3 scripts/build_all.py --check` copies the five sets into a scratch folder whose `data/` links to this repository's
`data/` (so the sets' tools find their inputs where they expect them, and nothing in the repository is written), runs each
set's tools as listed in `scripts/steps.tsv`, and compares every file the tools write under `tables/`, `build/` and `pages/`
with the committed file. A file is "the same" only if its bytes are equal after the four steps below; there is no tolerance.

## 1. Paths

On the owner's machine the tools read three folders by absolute path: the project (`/mnt/data/projects/anthropic/congress`), the
owner's Nvidia project (`~/nvidia`) and the published three-chairmen repository (`~/code/huang-three-chairmen-ties`). Here they
are `data/congress`, `data/nvidia` and `data/huang-three-chairmen-ties`. The import rewrites each string literal in a tool that
starts with one of those paths into an expression computed from the tool's own location (one added line per tool, marked
`# repository paths`); nothing else in the tools is changed. Some tables record the paths they read (for example
`tables/inputs.tsv`, `jobs.json`); after a rebuild, the repository's absolute `data/...` paths in the written files are mapped
back to the project's paths, so a table reads the same wherever the repository sits. The committed tables are byte for byte the
project's.

## 2. Inputs kept in part

Some inputs are not kept whole (`mode` in `data/MANIFEST.tsv` other than `whole`): the project's member database (only the
tables queried), FEC filings read only in part (`fec_lines`), two receipt tables (`grep`), and two files whose scratch paths are
replaced (`scrub_scratch`). Where a rebuilt table records such an input's sha256 and size (the input fingerprints some sets keep),
the line's sha256 and size are mapped to the original file's, as recorded in the manifest. Every other byte must match. The
proof that the subset gives the same result is the comparison itself: every table and card built from the subsets equals the one
the project built from the whole files.

## 3. PNGs

`--check` does not render. The committed PNGs are the project's. Two sets' checks test that each PNG is newer than its card
page; since `--check` rebuilds the pages, it marks the committed PNGs as current before those checks run. The sets' checks also
test every PNG's size (1,290 px wide, height within the limit). The write mode (`python3 scripts/build_all.py`) renders the PNGs
with `scripts/render_png.py` (Chromium through Playwright, the project's settings). On the machine the cards were made on, a
render of the Banking set from this repository gave PNGs pixel for pixel equal to the committed ones; on another machine, fonts
and the browser build can move pixels, so PNGs are not compared byte for byte.

## 4. File times and time zone

One tool (the China set's `build_cards.py`) prints "FEC reports on file <date>" from the newest modification time of the filings
its gifts sit in, read in local time. `build_all.py` gives each input in `data/` the modification time its original had
(`original_mtime_utc` in the manifest) and runs the tools with `TZ=America/Chicago`, the time zone of the machine the sets were
built on. The tools also run with `LC_ALL=C.UTF-8`, `python3 -s -B -X utf8`, a minimal environment, and no network.

Order: `build_all.py` runs every tool with `PYTHONHASHSEED=0` (so not with `-I`, which would ignore it), so that any order that
depends on hashing is the same at every run. One set's check log (the Intelligence set's C38) prints {card: tables} in the order
the file system lists the card files, which differs between file systems; in check logs such a {number: number} list is sorted by
its first number before comparing (and in the committed logs).

## 5. The checks' verdict

A set passes only if its `checks.py` exits 0 and its last line says `FAIL 0` (some sets' `checks.py` exit 0 whatever the count, so
the printed count decides as much as the exit code). `build_all.py` tests this rule on five planted results at every run (for
example "FAIL 1" with exit 0 must fail) and stops if any is judged wrongly.

## 6. Excerpted pages

News reports and organisations' pages are excerpts here (AGENTS.md, section 5). The set tools read them as they read the whole
page; `scripts/shims/pdftotext` stands first on PATH so that an excerpt of a PDF reads as text. The import rebuilt every set from
the excerpts and found every card page and card text equal to the project's; what does differ (text copies of excerpted pages,
sha256 columns recording them) is listed in `docs/DIFFERS_FROM_PROJECT.tsv`. `--check` then alters one letter of a quotation that
rests only on an excerpt, per set, and requires the set's checks to fail.

## What is not compared

- The PNGs and `build/capture.json` (written by the renderer).
- Files a set has that its tools do not write (saved pages, older versions, audits): they are inputs, checked by sha256 where
  the set records one (`pages/SOURCES.tsv`) and by `data/MANIFEST.tsv` / `IMPORT_MANIFEST.tsv` otherwise.

## Dependencies

Python 3.12 or later; Pillow (the checks read PNG sizes); `pdftotext` from poppler-utils (three sets turn saved PDFs into text;
a different poppler version could change that text, and the comparison would show it). Rendering also needs Playwright with
Chromium and the fonts Inter and Noto Serif. Versions: `requirements.txt`.
