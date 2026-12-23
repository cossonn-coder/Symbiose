#!/bin/bash
# Reste-t-il assez de quota pour lancer un tronçon ? (D196 ③, conception §6)
#   tools/verif/quota.sh [dossier de l'epic]
# Sortie 0 = continuer, 1 = s'arrêter (avec l'heure de reprise), 2 = on ne sait pas.
#
# Relevé : écrit par ~/.claude/hooks/context-monitor.sh, commun à toutes les sessions. Il ne bouge
# PAS pendant qu'un sous-agent travaille : la marge se prend donc avant de lancer.
# Coût : le plus gros tronçon du tableau « Quota mesuré » de 00_epic.md (après - avant).

FACTEUR=2           # « nettement » plus que le plus gros tronçon ; large, faute de relevé en route
COUT_5H=20          # % supposés par tronçon tant qu'il y a moins de MESURES_MIN lignes : prudence,
COUT_7J=3           # pas une mesure
MESURES_MIN=3
TROP_VIEUX=900      # s

fichier="${CC_QUOTA_FILE:-/tmp/cc-quota.json}"
if ! jq -e 'objects' "$fichier" >/dev/null 2>&1; then
  echo "ON NE SAIT PAS : aucun relevé de quota lisible ($fichier)."
  exit 2
fi
if [ -n "$1" ] && [ ! -f "$1/00_epic.md" ]; then
  echo "ON NE SAIT PAS : $1/00_epic.md introuvable."
  exit 2
fi

# Lignes « | tronçon | 5 h avant | 5 h après | 7 j avant | 7 j après | ». Une ligne incomplète, ou à
# cheval sur une remise à zéro (« remise » à la place du chiffre), ne compte pas.
# Rend : plus gros coût et nombre de lignes, pour 5 h puis pour 7 j.
read -r max5 n5 max7 n7 < <(LC_ALL=C awk -F'|' '
  /^## /                  { dedans = ($0 ~ /^## Quota mesuré/) }
  dedans && NF >= 7       { mesure(5, $3, $4); mesure(7, $5, $6) }
  function mesure(f, av, ap) {
    gsub(/[ %]/, "", av); gsub(/[ %]/, "", ap)
    if (av !~ /^[0-9.]+$/ || ap !~ /^[0-9.]+$/ || ap + 0 < av + 0) return
    n[f]++; if (ap - av > max[f]) max[f] = ap - av
  }
  END { print max[5] + 0, n[5] + 0, max[7] + 0, n[7] + 0 }' "${1:+$1/00_epic.md}" /dev/null 2>/dev/null)

reponse=$(jq -r --argjson f "$FACTEUR" --argjson min "$MESURES_MIN" --argjson vieux "$TROP_VIEUX" \
  --argjson c5 "$COUT_5H" --argjson c7 "$COUT_7J" \
  --argjson m5 "${max5:-0}" --argjson n5 "${n5:-0}" --argjson m7 "${max7:-0}" --argjson n7 "${n7:-0}" '
  def heure: strflocaltime(if strflocaltime("%F") == (now | strflocaltime("%F")) then "à %H:%M" else "le %d/%m à %H:%M" end);
  def fenetre($nom; $defaut; $gros; $n):
    (if $n < $min then [$gros, $defaut] | max else $gros end) as $cout
    | if . == null then {etat: "inconnu", texte: "\($nom) : pas de relevé"}
      elif .remise_a_zero <= now then {etat: "inconnu", texte: "\($nom) : remise à zéro passée, pas de relevé depuis"}
      else (now - .releve) as $age
      | {remise: .remise_a_zero,
         # Un vieux relevé suffit pour s arrêter (l usage ne fait que monter), pas pour continuer.
         etat: (if .usage + $f * $cout > 100 then "arret" elif $age > $vieux then "inconnu" else "ok" end),
         texte: ("\($nom) : \(.usage | round) % utilisés, relevé il y a \($age / 60 | floor) min, remise à zéro \(.remise_a_zero | heure), "
           + "marge \($f * $cout | round) % [\(if $n < $min then "supposée, " else "" end)n=\($n) tronçons mesurés]")} end;
  [(.cinq_heures | fenetre("5 h"; $c5; $m5; $n5)), (.sept_jours | fenetre("7 j"; $c7; $m7; $n7))]
  | (map(select(.etat == "arret") | .remise) | max) as $reprise
  | (if $reprise then "S\u0027ARRÊTER, reprise \($reprise + 120 | heure). Réveil : sleep \($reprise + 120 - now | ceil)"
     elif any(.etat == "inconnu") then "ON NE SAIT PAS : relevé absent ou trop vieux."
     else "CONTINUER" end), .[].texte' "$fichier" 2>/dev/null) || reponse="ON NE SAIT PAS : relevé de quota mal formé ($fichier)."
echo "$reponse"
case "$reponse" in CONTINUER*) exit 0 ;; "S'ARRÊTER"*) exit 1 ;; *) exit 2 ;; esac
