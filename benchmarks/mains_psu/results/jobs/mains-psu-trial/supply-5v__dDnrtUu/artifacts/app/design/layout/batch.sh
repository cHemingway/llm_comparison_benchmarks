#!/bin/bash
# batch.sh tag margin secs lam seeds...
t=$1; m=$2; s=$3; l=$4; shift 4; python3 dump.py $m > p_$t.txt
for k in "$@"; do ./place $k $s $l p_$t.txt > run/$t$k.txt & done; wait
