# ③ Appentis, bois tracé, Atelier qui construit, lettre de vannerie (moteur + pont)

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (§① §②), `docs/joueur/outils/conception_outils_incarnes.md` §4.
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Objectif
Le bois coupé peut être **gardé** (fagot tracé à l'appentis) ; le bois mort se **glane** (bois mêlé) ;
l'Atelier **construit** (manche de rechange, panier d'osier, tuteurs) à partir de l'appentis, contre Vigueur.

## À faire
1. **Table des qualités du bois** par espèce (module data neuf, ex. `sim/bois_qualites.py`) : `densite`,
   `chocs`, `dehors`, `souplesse` ∈ [0,1], valeurs réelles simplifiées (doc §4.2) pour tous les ligneux du
   catalogue + `frene` (déjà dans la table même si l'espèce n'arrive qu'au ⑤) + défaut moyen.
2. **Réglage `garder_bois`** sur les gestes qui coupent du bois (vérifier au code : `tailler`, `couper` dans
   `sim/actions/gestes.py` ; `receper`, `abattre` dans `sim/actions/paysage.py` agissent sur un SECTEUR de
   lisière, pas sur une plante — prendre l'espèce dominante ligneuse du secteur si l'état de la périphérie la
   connaît, sinon « bois de lisière » mêlé ; à trancher au code et à consigner). Défaut = laisser (comportement
   actuel, litière). Gardé : la masse qui allait en litière va en **fagot** (`espece, diam_cm, longueur_cm,
   droit, sec=0, masse`) et n'est PAS déposée. `droit` : vrai pour un rejet/brin jeune vertical (recépage,
   rejet clonal), faux pour une branche de taille — énoncer la règle choisie.
3. **Glaner le bois** : `glaner` (`sim/actions/paillage.py`) prend aussi la litière `bois` du plot (par
   `retirer_litiere`) → **bois mêlé** (espèce inconnue, sec, solidité réduite selon l'âge de la parcelle).
   Le **panier** (s'il est possédé) augmente la quantité glanée par geste (placeholder).
4. **Appentis** : `game_state["appentis"][player]` (fagots, bois mêlé, osier = fagots de saule fins) ; séchage
   hebdomadaire (`sec` → 1 en ~8 semaines) dans le même pas hebdo joueur que le ② ; `mulch_stock` reste où il
   est (simplement exposé au pont avec l'appentis).
5. **Atelier construit** (`construire(recette, lot)`) : recettes `manche` (fagot droit 2,5-4 cm, ≥ 80 cm ;
   remplace le manche d'un outil choisi : manche → 1, qualités du bois → celles du fagot, bois vert → usure
   accélérée), `panier` (osier, exige le savoir `vannerie`), `tuteurs` (fagots droits fins ; crédite le stock
   que `poser_tuteur` consomme — vérifier au code d'où viennent les tuteurs aujourd'hui, `posseder_tuteurs`, et
   brancher sans casser la porte `palissage`). Coût Vigueur MODÉRÉ (placeholders). Matière insuffisante → refus
   sans Vigueur.
6. **Lettre de vannerie** (`sim/quetes_corpus.py`, grammaire `("technique", "vannerie", "lettre_vannerie")`) de
   Gaston (voix du vieux voisin, cf. lettres existantes de Gaston), déclencheur : osier présent à l'appentis.
   Technique `vannerie` déclarée là où vivent les techniques (vérifier : `technique_corpus.py`, portes), avec
   ses entrées encyclopédie/carnet au minimum requis par les tests d'alignement.
7. **Pont** : `player.appentis` (en MOTS : « fagot de noisetier, droit, gros comme le pouce, encore vert » —
   le formatage en mots peut vivre côté pont ou vue, choisir et consigner), réglage `garder_bois` accepté dans les
   `params` des gestes qui coupent, commandes `construire`, `remplacer_manche` si distincte. Version montée.

## Tests
`tests/test_appentis.py` : fagot gardé (masse conservée : ce qui va au fagot ne va pas en litière), bois laissé
= comportement inchangé, glaner bois → bois mêlé, séchage, recettes (matière, savoir, refus), manche remplacé
hérite des qualités, lettre de vannerie arrive. Suites touchées vertes.

## Golden
**Inchangé** (`bce813af…`) : défaut « laisser le bois », couche joueur.

## NE PAS
Pas de pergola ni d'autres constructions (D153), pas de fruits à l'appentis (D137), pas de C#.

## Fin
`00_etat.md` : tableau + §③ (règle `droit`, cas des secteurs de lisière, coûts, écarts).
