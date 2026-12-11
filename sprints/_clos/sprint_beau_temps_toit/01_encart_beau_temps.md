# ① Encart du ciel par beau temps : gros soleil plein, ciel nu — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/interface/conception_fenetre_meteo_rose.md` §7 (et §3.5),
`sprints/joueur/interface/sprint_fenetre_meteo_rose/00_etat.md` §④ (chaîne de cuisson du ciel) et §⑤ (peintre).
Code : `world/SkyVignette.cs` (`Peindre`), `visuals/CielSplats.cs` (`De(forme)` charge `ciel_<forme>`),
`tools/splat/recettes/ciel.js` (+ `ciel_astre.js` comme modèle de fichier), `tools/splat/cuire.js`,
`tools/splat/controle_fenetre_meteo.js` (planche du ciel), `world/WorldView.BancCiel.cs`, `tools/capture_vm.sh`.
Golden attendu : **`bce813af…` INTACT** (vue seule, aucun fichier de `data/code/` touché).
Filet : `dotnet build Symbiose.csproj`. Ne JAMAIS lancer `test_epaisseur_500ans`.

## A. Pièce `ciel_soleil` (cuisson)
- Ajouter la forme `soleil` à `ciel.js` : disque PLEIN de ~16 px d'art (≈ 40 % de la hauteur de l'encart 60×38),
  même principe que `astre` (ellipsoïde très aplati face à l'œil → teinte presque égale = « plein »), un éclat
  franc, **aucun anneau**. Entrées `RAYON_PX` (≥ demi-emprise + marge), `COUCHE` (couche `astre` réutilisable),
  `variantes` 1. Fichier `recettes/ciel_soleil.js` sur le modèle de `ciel_astre.js`.
- Cuire comme les autres `ciel_*` au ④ du sprint source (mêmes paliers, mêmes sorties dans `assets/splats/ciel/`,
  `.import` compris s'ils y sont produits de la même façon). Vérifier que les pièces existantes ne changent pas
  (pas de recuisson des autres formes).
- Ajouter le soleil à la planche `controle_fenetre_meteo.js` (ou planche dédiée) et la LIRE.

## B. Peintre `SkyVignette.Peindre`
- **Seuil nommé** (constante, ex. `BeauTempsSeuil = 0.18f`) : si `charge < seuil` → **aucun nuage** ; sinon la loi
  actuelle (`n = round(1 + 7·charge)`) inchangée. `charge` = la même que pour les nuages (neb + ½·conv) :
  la convergence ramène les nuages, c'est voulu (préavis du composé).
- **Soleil plein** si `neb < 0,18` (même seuil que la borne basse du soleil voilé) : pièce `soleil`, couleur
  plein éclat (base proche de `Astre`, nettement plus claire et chaude que le ciel), **sans halo**, posé après
  les nuages, position au choix (haut-droit comme l'astre, ou un peu plus haut — attention à ne pas déborder
  si 16 px). Pièce non cuite → fallback : l'astre existant (jamais un ciel sans astre par beau temps).
- Soleil voilé 0,18-0,72 (astre + halo) et brume : **inchangés**.
- Garde la règle du cran : rien ne se repeint hors changement de cran.

## C. Banc `-Z ciel`
- Les 6 états existants restent ; « dégagé » (0,05) doit montrer le gros soleil sur ciel nu. Ajouter (si la grille
  le permet, sinon remplacer l'onglet de bas de planche par une ligne de plus) un état **« beau mais ça converge »**
  (neb 0,08, conv 0,5) : soleil plein + quelques nuages revenus. Capture `tools/capture_vm.sh -b smoke -Z ciel`,
  planches `planche/encart_avant.png` (HEAD) / `planche/encart_apres.png` dans le dossier du sprint. LIRE les planches.

## Ne PAS faire
- Toucher au moteur, au pont, au halo/astre du soleil voilé, à la loi des nuages au-dessus du seuil.
- Ajouter un chiffre ou une icône (philo #5).

## Clôture du tronçon
Build vert, golden intact, LDC `SkyVignette` (via `tools/compte_ldc.py`), §① dans `00_etat.md` (formes choisies,
écarts, planches lues), commit.
