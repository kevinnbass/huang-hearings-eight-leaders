#!/bin/bash
# v11: every ActBlue (C00401224) and WinRed (C00694323) F3X report in force in the daily e-filing archive (latest version of each
# coverage period: highest file number), ALL lines that name one of the pair's four committee ids, any employer.
# One output per report: conduit_pair/<file_number>.txt, written whole then moved into place (resumable; a done report is skipped).
# Usage: conduit_extract.sh [jobs]
set -o pipefail
B=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/fec-efile-bulk
O=/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/china/emp_source/conduit_pair
J=${1:-8}
LC_ALL=C awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i;next}
 ($h["filer_id"]=="C00401224"||$h["filer_id"]=="C00694323") && $h["base_form"]=="F3X" {k=$h["filer_id"] SUBSEP $h["cov_from"] SUBSEP $h["cov_through"]; if(!(k in f)||$h["file_number"]+0>f[k]+0){f[k]=$h["file_number"]; d[k]=$h["day"]; m[k]=$h["member"]}}
 END{for(k in f) print f[k] "\t" d[k] "\t" m[k]}' $B/index.tsv | sort -u > $O/IN_FORCE.tsv || exit 1
one() {
  set -o pipefail
  fn=$1; day=$2; mem=$3
  [ -f $O/$fn.txt ] && return 0
  unzip -p $B/$day.zip $mem | LC_ALL=C grep -aE 'C00503185|C00561530|C00938795|C00583526' > $O/$fn.tmp
  rc=$?; [ $rc -le 1 ] || { echo "FAIL $fn rc=$rc"; return 1; }
  mv $O/$fn.tmp $O/$fn.txt && echo "done $fn $(wc -l < $O/$fn.txt)"
}
export -f one; export B O
awk -F'\t' '{print $1, $2, $3}' $O/IN_FORCE.tsv | xargs -P $J -n 3 bash -c 'one "$@"' _
n=$(wc -l < $O/IN_FORCE.tsv); d=$(ls $O/*.txt 2>/dev/null | wc -l)
echo "in force $n, extracted $d"; [ "$n" = "$d" ]
