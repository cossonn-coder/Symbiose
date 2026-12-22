# ⑤ Étagères et récoltes en splats (cuisson)

## Objectif
Les images des étagères et de ce qu'on y pose. Pas de C# ici.

## Existant vérifié
- Décor de l'appentis en perspective : `tools/splat/recettes/interieur_appentis_decor.js` (table des places `PLACES` en cm, source unique) ; caméra
  `interieur.js`, boîte `interieur_boite.js`, meubles `interieur_meubles.js` ; stock `interieur_appentis_stock.js`.
- L'étagère de l'abri est un précédent à suivre. Un objet n'a la bonne image qu'à SA place (`notes.ancre_px`).
- Sorties : `assets/splats/interieur/*.png` + `.json`. Planche de contrôle : `tools/splat/controle_perspective_ressources.js`. Mode d'emploi : `tools/splat/README.md`.
- La pièce est en PERSPECTIVE, jamais orthographique (règle de Nico).

## À faire
1. Étagères sur le mur nu : lire le décor cuit pour choisir le pan libre ; ne masquer ni osier, ni fagots, ni broyeur, ni hache, ni feuilles.
2. Contenants par famille, pas par espèce : cageot (fruits ronds), panier (petits fruits), botte pendue (brins, ail), caisse (racines), sac (grains, fruits secs).
   Trois niveaux de remplissage ; la couleur de l'espèce vient de la teinte de couche, posée par la vue.
3. États : gâté reconnaissable sans texte (affaissé, taché), pas seulement plus sombre ; séché distinct du frais.
4. Assez de places pour toutes les sortes à la fois ; au-delà, dire dans `00_etat.md` la règle de regroupement que la vue suivra.
5. Planche de contrôle PNG dans `planche/`, regardée et jugée : lisible à l'échelle du jeu, pas « trop réaliste ». Même style que la pièce.

## Ne PAS faire
Recuire les autres objets de la pièce ; toucher au moteur ou au pont.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/gestes/conception_recolte_gardee.md` (§3 = ce sprint ; §4-§5 hors périmètre).
- **Prérequis** : `sprint_economie_vigueur` (D192) CLOS côté code. Sinon s’arrêter et le dire.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` ; `golden_hash.txt` INCHANGÉ, aucun re-figeage prévu. `python3 -m tests.test_vigueur` aussi.
- Zéro RNG ; aucune modification du tick écologique ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Taille : `tools/compte_ldc.py`. `gestes.py`, `serialize.py` et `boucle.py` (moteur) sont déjà entre 300 et 400 : code neuf dans des modules neufs.
- Les repères « vérifié » datent du 2026-12-22, avant D192 et l’eau de l’arrosoir : refaire le `grep` avant de s’y fier.
- Tout chiffre mesuré porte sa limite entre crochets, collée au chiffre. Commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas embarquer le travail d’une autre session.
