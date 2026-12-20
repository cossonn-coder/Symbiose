# ② Vue — affûter à la pierre et à la meule (sprint MINI-JEUX DE L'ATELIER, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, conception §5, §① (tolérance, geste sûr, clés), le point d'entrée
« action → mini-jeu → q » de `world/PlacesAtelier.cs` (sprint atelier ④). Vue C# (+ petites cuissons si besoin).
Golden **INCHANGÉ**.

## À faire
1. **Cadre commun des mini-jeux** (ex. `world/MiniJeu.cs` + un fichier par mini-jeu) : médaillon sur la pièce (abri
   ou atelier), pause conservée, Échap = abandon (aucune action envoyée), fin → `q` → commande du pont → message du
   moteur ; « geste sûr » proposé si `sur_possible`. Mêmes gestes de main que le jardin (`sprint_gestes_de_main`).
2. **Affûter** : la lame EN COUPE (fil de profil) sur la pierre (ou la meule qui tourne). Souris : **x = glisser** le
   long du fil, **y = angle** de la lame, **vitesse du coup = force** (trop vite = dérape sans mordre, trop lent = ne
   mord pas). Angle cible lu au pont (par outil). Fenêtre d'angle = cible ± (base × tolérance de la main). Retour :
   le fil s'éclaire là où un passage est bon (couverture du fil), étincelles à la meule (maintenir le clic gauche
   AVANT pour tourner la manivelle à rythme régulier — rythme irrégulier = meule qui cale). `q` = couverture ×
   justesse d'angle × régularité (formule à documenter, placeholders). Le juste emploi est jugé par le MOTEUR.
3. Dessin : pixel-art au grain de la pièce ; lame en coupe = forme simple dessinée en C# ou petite cuisson — choisir,
   noter. Aucun chiffre, aucune jauge.
4. **Banc** : capture des états (début, bon angle, mauvais angle, fin) → `planche/affuter_*.png`. LIRE.
5. `00_etat.md` §② (formule de `q`, placeholders) ; LDC.

## Ne PAS faire
Pas de moteur (sauf bug bloquant, signalé) ; pas d'autre mini-jeu.

## Vérifier
Golden `bce813af…` ; build vert ; images lues.
