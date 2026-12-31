# ⑤ Étagères et récoltes en splats (cuisson)

## Objectif
Les images des étagères et de ce qu'on y pose. Pas de C# ici.

## Existant vérifié
- Décor de l'appentis en perspective : `tools/splat/recettes/interieur_appentis_decor.js` (table des places `PLACES` en cm, source unique) ; caméra
  `interieur.js`, boîte `interieur_boite.js`, meubles `interieur_meubles.js` ; stock `interieur_appentis_stock.js`.
- L'étagère de l'abri est un précédent à suivre : `etagere` de `interieur_meubles.js`, appelée par `interieur_abri.js`, objets dans `interieur_abri_objets.js`.
  `interieur_appentis.js` (vue de face) est l'ancienne pièce, plus affichée : ne pas partir d'elle. Un objet n'a la bonne image qu'à SA place (`notes.ancre_px`).
- Sorties : `assets/splats/interieur/*.png` + `.json`. Planche de contrôle : `tools/splat/controle_perspective_ressources.js`. Mode d'emploi : `tools/splat/README.md`.
- La pièce est en PERSPECTIVE, jamais orthographique (règle de Nico).

## À faire
Places prises au 2026-12-31 (`PLACES`, x en cm) : fagots −108, bois mêlé −92, osier −58, broyeur −14, hache et billot 80, feuilles 124.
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
- **Prérequis** : `sprint_economie_vigueur` (D192), clos côté code, vérifié le 2026-12-31 (code, git, tests).
- **Chemins** : `sim/`, `plants/`, `tools/simserver/`, `tools/jardinier_auto/`, `tests/` et `bancs/` sont sous `data/code/` ; `tools/splat/`, `tools/capture_vm.sh`, `tools/compte_ldc.py`, `world/`, `visuals/` et `assets/` sont à la racine du dépôt.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` ; `tests/golden_hash.txt` (`5c8dec87…`) INCHANGÉ, aucun re-figeage prévu. `python3 -m tests.test_vigueur` aussi.
- Zéro RNG ; aucune modification du tick écologique ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Taille (`tools/compte_ldc.py`, code pur au 2026-12-31) : `serialize.py` 391, `simserver/actions.py` 334, `gestes.py` 329, `carnet.py` 326, `quetes.py` 324, `instance.py` 318, `PlantRenderer.cs` 318, `evenements.py` et `commands.py` 300. Code neuf dans des modules neufs ; dans ceux-là, le branchement seul.
- Repères relus au code le 2026-12-31 (pont 0.6.70, après l’epic Sous-sol et les petits correctifs).
- Tout chiffre mesuré porte sa limite entre crochets, collée au chiffre. Commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas embarquer le travail d’une autre session.
