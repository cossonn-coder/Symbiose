# ⑤ Vue — panier et tuteur, puis clôture de la série D185 (sprint MINI-JEUX DE L'ATELIER, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§②-④), conception §5. Vue C#. Golden **INCHANGÉ**.

## À faire
1. **Panier** : les montants en étoile ; à chaque passage, l'osier doit aller **dessus** puis **dessous** (clic au bon
   moment / direction du geste) ; une erreur laisse une maille lâche visible. `q` = mailles justes / total. Le pont
   dit la qualité en mots dans la bulle du panier.
2. **Tuteur** : (a) **choisir** une branche à l'appentis parmi les fagots qui conviennent (le moteur juge ; une
   branche tordue ou trop fine donne un `q` plafonné, lu au pont si exposé, sinon le signaler) ; (b) **ébrancher AU
   RAS** chaque ramille (ramilles générées par hash de l'id du fagot) : coupe trop loin = chicot, trop près = écorce
   blessée, toutes deux visibles ; (c) **appointer la base** à la serpe (coups obliques qui façonnent la pointe).
   `q` = combinaison documentée.
3. Banc → `planche/panier_*.png`, `planche/tuteur_*.png` ; LIRE.
4. **Clôture de la série D185** : `00_etat.md` §⑤ + **§F5 exhaustive de toute la série** (abri au jardin ; pièces
   abri / appentis / atelier en perspective ; établi ; chaque mini-jeu : bon geste, mauvais geste, geste sûr, Échap ;
   main qui apprend ressentie) ; LDC ; `DETTE.md` (**D185 CLOSE côté code**) ; `BACKLOG.md` ; journal ;
   `/refactor` léger si un fichier dépasse 400 LDC.

## Ne PAS faire
Pas de moteur ; pas d'effet mécanique de la qualité du panier / des tuteurs (dette ouverte au sprint atelier ①).

## Vérifier
Golden `bce813af…` ; build vert ; images lues.
