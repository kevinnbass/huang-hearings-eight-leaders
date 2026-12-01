#!/bin/bash
# v3: extract one conduit report's lines for the 22 committees. Idempotent: skips a file whose .jsonl exists.
set -o pipefail
D=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/lobbyists-both-20261130
Z=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/fec-efile-bulk
day=$1; fn=$2; cid=$3
out=$D/work/conduit3/$fn.jsonl
[ -s "$out" ] && { echo "$fn: kept"; exit 0; }
unzip -p "$Z/$day.zip" "$fn.fec" | LC_ALL=C grep -a -F -f "$D/work/conduit3/ids.txt" | python3 -I "$D/tools/conduit3_parse.py" "$fn" "$cid" > "$out.part.$$"
rc=("${PIPESTATUS[@]}")
# grep exits 1 when nothing matched: not an error here
if [ "${rc[0]}" != 0 ] || [ "${rc[1]}" -gt 1 ] || [ "${rc[2]}" != 0 ]; then echo "$fn: FAILED ${rc[*]}"; rm -f "$out.part.$$"; exit 1; fi
mv "$out.part.$$" "$out"; echo "$fn: done $(wc -l < "$out") lines"
