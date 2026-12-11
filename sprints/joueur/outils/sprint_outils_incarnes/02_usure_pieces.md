# ② Usure par pièce + affûter (moteur + pont)

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (dont §① : forme réelle de l'état des outils),
`docs/joueur/outils/conception_outils_incarnes.md` §3. Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Objectif
Chaque outil à main a des pièces `lame`, `manche`, `metal` (selon l'outil, cf. §3 du doc), état continu [0,1].
L'usure pèse sur le **jardinier** (Vigueur) ou sur le **flux livré** (eau), jamais sur une plante (philo #2).

## Modèle
- **Au geste** : lame −`u_lame × dureté` (dureté : ∝ diamètre/masse coupée si disponible, sinon constante par
  verbe) ; manche −`u_manche × effort ÷ chocs(bois)`. Calculé quand le geste est APPLIQUÉ.
- **Par semaine, si l'outil n'est PAS à l'atelier** : manche −`p × humidité_plot ÷ dehors(bois)` (pourriture) ;
  métal −`r × humidité_plot` (rouille) ; lame −`r' × (1 − metal)` (une lame rouillée s'émousse). Outil en main =
  exposé, au plot du joueur ? → non : en main, prendre le plot de son dernier lieu au jardin (ou la maison si
  aucun). Lire l'humidité via le champ existant (vérifier au code `eco.humidite` et l'accès au plot).
  Accrocher le pas hebdomadaire dans la **couche joueur** de `sim/engine/boucle.py` (bloc gardé
  `if "vigueur" in self.game_state` vers la ligne 800, à côté de `tick_player_vigueur`) ou dans un module sim
  appelé de là — gardé par la présence de l'état des outils (no-op golden).
- **Effets** :
  - lame : coût Vigueur du geste `× (1 + k_lame × (1 − lame))` ; manche lourd : `× (1 + k_dens × densité)`.
    Appliquer en facteur à côté de `cout_action` (`sim/actions/couts.py`), SANS toucher le seam de maîtrise
    (`f_globale`, `f_objets`) : vérifier au code où l'appelant applique déjà l'urgence et faire pareil.
  - manche ≤ 0 → **cassé** : outil inutilisable, geste refusé sans Vigueur (même voie que le gate du ①).
  - arrosoir : dose d'eau livrée `× (0,4 + 0,6 × metal)` (placeholder) ; le reste est perdu (pas d'eau ailleurs).
- **Bois du manche** : tant que le ③ n'existe pas, manche d'origine = qualités par défaut moyennes (valeurs
  constantes dans le registre, que le ③ remplacera par la table d'espèces).
- **Affûter** : geste à l'Atelier (outil rangé ou en main à l'Atelier — choisir le plus simple), coût FAIBLE,
  lame → 1 (le métal ne se répare pas).
- **Calibrage** (placeholders, à chiffrer par un petit banc Python, n'importe quel seed `full`) : sécateur rangé
  et utilisé normalement ≈ une saison avant émoussé sensible ; laissé dehors un hiver humide → rouille nette et
  manche bien entamé ; manche cassé atteignable en ~1-2 ans d'usage sans entretien. Consigner les chiffres avec
  leurs limites entre crochets (`[n=1 seed]`).

## Pont
État lisible par outil : `neuf / emousse / rouille / manche_use / manche_casse / sans_manche` (seuils
placeholders ; plusieurs états à la fois possibles, ex. liste) — **jamais les nombres bruts dans ce que la vue
affiche** (philo #5 ; le nombre peut être exposé sous une clé debug). Commande `affuter`. Version montée.

## Tests
`tests/test_usure_outils.py` : usure au geste, abri à l'atelier (0 usure hebdo), rouille ∝ humidité, coût
Vigueur qui monte avec l'émoussé, manche cassé → refus sans Vigueur, arrosoir percé livre moins, affûter.
Déterminisme (deux runs identiques).

## Golden
**Inchangé** (`bce813af…`).

## NE PAS
Pas de remplacement de manche (③, il demande du bois), pas de C#, aucun malus sur une plante, aucun RNG.

## Fin
`00_etat.md` : tableau + §② (coefficients retenus, mesures du banc, écarts).
