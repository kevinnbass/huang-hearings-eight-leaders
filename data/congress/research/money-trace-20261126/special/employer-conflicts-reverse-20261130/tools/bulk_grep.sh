#!/bin/bash
# All lines of the FEC bulk individual file indiv26 (file of 2026-11-22, itcont.txt) whose name field starts with a counted giver's surname and first name; idempotent.
set -o pipefail
O=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/employer-conflicts-reverse-20261130
Z=/mnt/data/projects/anthropic/congress/research/primary/bulk-20261126/indiv26.zip
[ -f $O/work/indiv26_givers.txt ] && exit 0
unzip -p $Z itcont.txt | LC_ALL=C grep -a -i -F -f $O/work/name_patterns.txt > $O/work/indiv26_givers.tmp
rc=$?; [ $rc -le 1 ] || exit $rc
mv $O/work/indiv26_givers.tmp $O/work/indiv26_givers.txt
