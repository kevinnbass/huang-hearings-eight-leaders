#!/bin/bash
# Lines of the FEC bulk individual file indiv26 (as of 2026-11-22) whose bytes match an Nvidia-like or Anthropic string; idempotent.
set -o pipefail
[ -f /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile/indiv26_hits.txt ] && { touch /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile/GREP_DONE; exit 0; }
mkdir -p /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile
unzip -p /mnt/data/projects/anthropic/congress/research/money-trace-20261126/bulk/indiv26-20261122.zip | LC_ALL=C grep -a -i -E 'N[IV]{1,3}D[IE]{0,2}A|ANTHROP|ANTROPIC|ANTRHOPIC' > /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile/indiv26_hits.tmp
rc=$?
[ $rc -le 1 ] || exit $rc
mv /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile/indiv26_hits.tmp /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile/indiv26_hits.txt && touch /mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/bulkfile/GREP_DONE
