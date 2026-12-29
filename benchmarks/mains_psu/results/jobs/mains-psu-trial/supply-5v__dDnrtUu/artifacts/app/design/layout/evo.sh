#!/bin/bash
# evo.sh tag rounds secs lam margin n seedbase initfiles...
tag=$1; R=$2; S=$3; L=$4; M=$5; n=$6; sb=$7; shift 7; python3 dump.py $M > pe_$tag.txt; pool=("$@")
for r in $(seq 1 $R); do
 for k in $(seq 1 $n); do src=${pool[$((RANDOM % ${#pool[@]}))]}; t=$(python3 -c "import random;print(random.choice([2,4,7,11,16]))"); ./place $((sb+r*100+k)) $S $L pe_$tag.txt $src $t > run/$tag.$r.$k & done; wait
 pool=($(for f in "${pool[@]}" run/$tag.$r.*; do echo "$(head -1 $f | cut -d' ' -f1) $f"; done | sort -n | awk '!s[$1]++' | head -5 | cut -d' ' -f2)); done
for f in "${pool[@]}"; do echo "$f $(head -1 $f)"; done > run/$tag.top
