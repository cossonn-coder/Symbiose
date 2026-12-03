#!/usr/bin/env bash
# Captures du tronçon ⑤ (maison en splats) : nom | options
cd "$(dirname "$0")/../../../../../.."
M=sprints/rendu/splatting/sprint_structures_maison_splats/mesures/vue5
while IFS='|' read -r nom env opts; do
  [ -z "$nom" ] && continue
  env $env timeout 600 tools/capture_vm.sh -o $M/$nom $opts -w 1 -n 3 --no-build > $M/log_$nom.txt 2>&1
  cp $M/$nom/frame00000002.png $M/$nom.png 2>/dev/null
  grep -h "MaisonSplats\|PiecesSol\] maison\|ClicMur\|ERROR" $M/$nom/godot.log >> $M/journal.txt
  echo "== $nom" >> $M/journal.txt
  rm -rf $M/$nom   # garder l'image 3 seule (poids git)
done <<'L'
x0_5_r0||-z 0.5 -c 1000,1000 -r 0
x0_5_r1||-z 0.5 -c 1000,1000 -r 1
x0_5_r2||-z 0.5 -c 1000,1000 -r 2
x0_5_r3||-z 0.5 -c 1000,1000 -r 3
x1_off|SYMBIOSE_SPLATS=0|-z 1 -c 1000,1000
x1_r2||-z 1 -c 1000,1000 -r 2
x1_jm60||-z 1 -c 1000,1000 -j -60
x1_jp60||-z 1 -c 1000,1000 -j 60
x4_r0||-z 4 -c 1028,1028
x16_r0||-z 16 -c 1027,1155
x32_r0||-z 32 -c 1027,1155
x32_toit||-z 32 -c 820,820
L
