# Sprint FINITIONS INVENTAIRE — état partagé (D163 + D167)

Correctif inséré dans la série ATELIER & EAU entre ② `sprint_appentis_visible` et ③
`sprint_atelier_batiment`. Conception FIGÉE le 2026-12-17 :
`docs/joueur/outils/conception_finitions_inventaire.md`. Golden **intact** attendu (`bce813af…`).
Pas de DeepSeek. Petit sprint (vue + une option d'init de test).

## Décisions (Nico, 2026-12-17)
- D1 outils rangés = les vrais outils (pièces cuites + usure) couchés sous l'abri, plus d'icônes.
- D2 curseur = icône de l'OUTIL armé, avec son usure. D3 un seul surlignage, cases d'inventaire
  distinctes des gestes. D4 clic droit jardin = désarmer. D5 prendre à l'onglet / à l'appentis =
  en main + geste armé. D6 un outil posé ne se reprend que cliqué dessus.
- D7 option « Panier offert (test) ». D8 pignon rétabli. D9 gestes de l'automate à ×2 écran.
- D10 manche : Gaston conseille (lettre du ③). D11 icônes des onglets → règle générale D169.
- Hors sprint (dettes neuves) : D168 inventaire = palette, D169 icônes dans les onglets, D170 automate
  complet, D171 graines au magazine ; D164 enrichie (contenants ↔ Vigueur).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_inventaire.md` — bug ramassage, curseur outil, surlignage, clic droit, prendre, panier test (pont 0.6.38) | à faire |
| ② | `02_appentis_automate.md` — vrais outils sous l'abri, pignon, gestes automate ×2, banc, §F5 | à faire |

## §REPRISE
`/sprint-auto sprint_finitions_inventaire` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff
« à faire ». Ensuite : F5 de Nico (§F5 des deux kickoffs), archiver aussi `sprint_appentis_visible`,
puis `/sprint-auto sprint_atelier_batiment`.
