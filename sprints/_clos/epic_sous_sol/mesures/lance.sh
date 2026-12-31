#!/bin/bash
# lance.sh <nom> <semaines> <options...> : trois graines ensemble
n=$1; w=$2; shift 2
for g in 42 7 2026; do nice python3 -B releve_vraie_vitesse.py $g $w riche soleil menu rossolis calme places fiches sol reseaux allee sonde "$@" > res/${n}_$g.txt 2>&1 & done; wait
