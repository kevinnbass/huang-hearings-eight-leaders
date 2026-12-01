#!/bin/bash
# One pass over the FEC bulk indiv26 file: every line received by, or earmarked to, the pair's four committees (all employers). Idempotent.
set -o pipefail
O=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/china/emp_source
[ -f $O/indiv26_pair.txt ] && exit 0
unzip -p /mnt/data/projects/anthropic/congress/research/money-trace-20261126/bulk/indiv26-20261122.zip | LC_ALL=C awk -F'|' 'BEGIN{c["C00503185"];c["C00561530"];c["C00938795"];c["C00583526"]} ($1 in c)||($16 in c)' > $O/indiv26_pair.tmp && mv $O/indiv26_pair.tmp $O/indiv26_pair.txt
