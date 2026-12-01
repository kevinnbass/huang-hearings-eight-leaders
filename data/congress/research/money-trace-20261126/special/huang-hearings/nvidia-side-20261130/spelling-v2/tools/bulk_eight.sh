#!/bin/bash
# Every line of FEC bulk indiv26 (as of 2026-11-22; itcont.txt only) received by the eight leaders' 22 committees (CMTE_ID)
# or earmarked to them (OTHER_ID, conduit lines). Idempotent: skips if the output exists.
set -o pipefail
D=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/spelling-v2/bulk
Z=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/bulk/indiv26-20261122.zip
[ -f $D/indiv26_eight_all.txt ] && exit 0
IDS="C00377143 C00430991 C00434191 C00462374 C00494112 C00495887 C00500843 C00503185 C00540302 C00561530 C00570770 C00583153 C00583161 C00583526 C00632257 C00776526 C00827519 C00833319 C00912543 C00916700 C00927939 C00938795"
nice -n 19 ionice -c3 unzip -p $Z itcont.txt | LC_ALL=C nice -n 19 mawk -F'|' -v ids="$IDS" 'BEGIN{n=split(ids,a," ");for(i=1;i<=n;i++)s[a[i]]=1} ($1 in s)||($16 in s)' > $D/indiv26_eight_all.tmp || exit 1
mv $D/indiv26_eight_all.tmp $D/indiv26_eight_all.txt
