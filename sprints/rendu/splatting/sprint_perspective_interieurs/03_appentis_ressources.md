# ③ Cuisson — l'appentis des ressources, en perspective (sprint PERSPECTIVE DES INTÉRIEURS, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§①-②), conception §1-§3, `sprint_interieur_appentis/00_etat.md` §③ (stock).
Pure cuisson. Golden **INCHANGÉ**.

## Objectif
Recuire l'appentis avec la caméra commune : il ne contient plus d'outils de jardin, seulement les ressources.

## À faire
1. Décor `interieur_appentis` refait en perspective (même caméra, mêmes règles qu'au ①) : PAS de planche à outils
   ni de râtelier ; **billot + hache plantée**, **broyeur** au sol, places des **fagots** (pile), **osier**,
   **bois mêlé**, **feuilles**. Garder le nom de famille si la vue D166 s'y fie (sinon le dire) ; conserver le code
   ortho (règle « ne jamais jeter de code ») en le marquant supplanté.
2. Stock (`interieur_fagot`, `interieur_osier`, `interieur_bois_mele`, `interieur_feuilles`) cuit **à ses places**.
3. **Pile de fagots** : mesurer l'erreur d'une botte cuite au bas de la pile puis TRANSLATÉE à l'étage n (comparer à
   une cuisson réelle à l'étage n). ≤ 1 px d'art → translation admise ; au-delà, cuire chaque étage (plafond de pile
   D166 : 100 cm). Consigner la mesure.
4. Hache (poses D166) et broyeur cuits à leur place.
5. Planche `planche/appentis_ressources.png` — LIRE. Temps + poids → `00_etat.md` §③.

## Ne PAS faire
Pas de C#, pas de moteur.

## Vérifier
Golden `bce813af…` ; planche lue ; porte 30 min CPU tenue.
