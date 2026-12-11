# 2026-12-11 — Sprint ENCART MUET (D151) CLOS côté code (①→②)

Sprint : `sprints/joueur/interface/sprint_encart_muet/` · conception `docs/joueur/interface/conception_encart_muet.md`.
Exécuté par `/sprint-auto`. Golden **`bce813af…` intact** aux deux tronçons, build C# vert.

## ① Moteur + pont (`73171ec3`)
- `sim/ciel.py` : `LECTURE_PALIER = 3`, champ `CielSemaine.lisible` (palier météo ≥ 3). `signe_compose`
  reste émis à tous paliers (la vue en a besoin pour le liseré rouge du préavis).
- Pont **0.6.29** : clé `ciel.lisible`. Test `test_lisible_gate_par_palier` (paliers 0-4).

## ② Vue (`fe43a192`)
- `SkyVignette.Lecture` : nom de l'état PEINT (5 noms, mêmes seuils 0,45/0,72 que le dessin, constantes
  nommées) + événement `Repeinte` → le texte change en même temps que l'image. `SkyPanel.SkyRead` retiré.
- Paliers 1-2 : aucun texte sous l'encart ; plomb + liseré rouge toujours là. Palier 3 : lecture ; palier 4 :
  nom du composé (inchangé).
- Banc `-Z ciel` annoté (planche `planche/encart_muet.png`, 5 noms couverts).

## Écarts / reliquats
- Largeur du halo 0,27 laissée en dur (0,72 − 0,45 en float décale d'un cran l'image).
- Défilé F12 : ne transmet pas `lisible` → pas de ligne de lecture pendant le défilé (hors périmètre).
- À juger au F5 : « ciel couvert » (neb 0,625) garde un halo pâle (seuils de conception).

## F5
Checklist 7 points au §F5 de `00_etat.md`.
