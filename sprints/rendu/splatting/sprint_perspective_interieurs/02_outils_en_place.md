# ② Cuisson — les outils À LEUR PLACE dans l'abri (sprint PERSPECTIVE DES INTÉRIEURS, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§① : caméra, ancres, table des places), conception §2.
Pure cuisson. Golden **INCHANGÉ**.

## Objectif
En perspective un sprite ne se déplace plus : chaque outil est cuit **à sa place** de l'abri, avec la caméra de ①.

## À faire
1. Réutiliser `tools/splat/recettes/interieur_outil.js` (formes partagées avec `outil_formes.js`, aucune forme
   dupliquée) : chaque outil posé à sa position 3D (`notes.places_cm` de `interieur_abri`) puis photographié par la
   caméra commune → `interieur_abri_outil_<nom>` (ou une famille équivalente), mêmes poses (lame/manche cassé…) et
   couches (`metal` = rouille par teinte) que D166.
2. **Pierre à aiguiser** (nouvelle petite recette) à sa place sur l'étagère.
3. Objets d'étagère (`interieur_objets` : pots, panier, voile, tuteurs) recuits à leurs places de l'abri.
4. Les **silhouettes** restent dérivées par la vue (masque de la pièce re-teinté) : vérifier qu'un masque cuit à la
   place convient (il doit, même caméra).
5. Planche `planche/abri_outils.png` (abri composé, tous outils + un état mêlé) — LIRE. Temps + poids → `00_etat.md` §②.

## Ne PAS faire
Pas de C#, pas de moteur ; pas d'outils de l'appentis (hache → ③) ni de l'atelier.

## Vérifier
Golden `bce813af…` ; planche lue ; porte 30 min CPU tenue.
