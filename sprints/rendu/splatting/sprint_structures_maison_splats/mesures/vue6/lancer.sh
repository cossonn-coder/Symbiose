#!/usr/bin/env bash
# Captures du tronçon ⑥ (revue ×0,5→×32) : nom | env | options. Image 3 gardée seule.
# gl_* = banc gestes_lisibles (bac 1925,1525 · pile 1925,1625 · ruche 1925,1725 · pot 1825,1725) ;
# m_* = maison (banc smoke, centre 1000,1000). Complète mesures/vue4 et mesures/vue5.
cd "$(dirname "$0")/../../../../../.."
M=sprints/rendu/splatting/sprint_structures_maison_splats/mesures/vue6
while IFS='|' read -r nom env opts; do
  [ -z "$nom" ] && continue
  env $env timeout 600 tools/capture_vm.sh -o $M/$nom $opts -w 1 -n 3 --no-build > $M/log_$nom.txt 2>&1
  cp $M/$nom/frame00000002.png $M/$nom.png 2>/dev/null
  grep -h "ERROR\|PiecesSol\] struct\|MaisonSplats" $M/$nom/godot.log >> $M/journal.txt
  echo "== $nom" >> $M/journal.txt
  rm -rf $M/$nom
done <<'L'
gl_x0_5_on||-b gestes_lisibles -z 0.5 -c 1875,1625
gl_x0_5_off|SYMBIOSE_SPLATS=0|-b gestes_lisibles -z 0.5 -c 1875,1625
gl_x0_5_r1||-b gestes_lisibles -z 0.5 -c 1875,1625 -r 1
gl_x2_on||-b gestes_lisibles -z 2 -c 1875,1625
gl_x2_off|SYMBIOSE_SPLATS=0|-b gestes_lisibles -z 2 -c 1875,1625
gl_x2_r1||-b gestes_lisibles -z 2 -c 1875,1625 -r 1
gl_x8_on||-b gestes_lisibles -z 8 -c 1875,1625
gl_x8_off|SYMBIOSE_SPLATS=0|-b gestes_lisibles -z 8 -c 1875,1625
gl_x8_r1||-b gestes_lisibles -z 8 -c 1875,1625 -r 1
gl_x16_bac_on||-b gestes_lisibles -z 16 -c 1925,1525
gl_x16_bac_r1||-b gestes_lisibles -z 16 -c 1925,1525 -r 1
gl_x32_pile_on||-b gestes_lisibles -z 32 -c 1925,1625
gl_x32_pile_off|SYMBIOSE_SPLATS=0|-b gestes_lisibles -z 32 -c 1925,1625
gl_x32_ruche_on||-b gestes_lisibles -z 32 -c 1925,1725
gl_x32_pot_on||-b gestes_lisibles -z 32 -c 1825,1725
m_x0_5_off|SYMBIOSE_SPLATS=0|-z 0.5 -c 1000,1000
m_x2_r0||-z 2 -c 1000,1000
m_x2_r1||-z 2 -c 1000,1000 -r 1
m_x4_off|SYMBIOSE_SPLATS=0|-z 4 -c 1028,1028
m_x4_r3||-z 4 -c 1028,1028 -r 3
m_x8_r0||-z 8 -c 1027,1155
m_x8_r1||-z 8 -c 1027,1155 -r 1
m_x16_r2||-z 16 -c 1027,1155 -r 2
m_x32_off|SYMBIOSE_SPLATS=0|-z 32 -c 1027,1155
L
