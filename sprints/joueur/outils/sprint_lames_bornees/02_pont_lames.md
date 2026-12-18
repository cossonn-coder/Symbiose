# ② Pont — lames multiples, bornes et refus exposés à la vue

Conception : `docs/joueur/outils/conception_bornes_outils.md` §2. Python (`data/code/tools/simserver/`).
Golden **intact** (`bce813af…`) — attention, le golden ne voit PAS `tools/simserver` : vérifier
par comparaison de snapshot JSON avant/après sur un monde de jeu (mémoire projet
« refactor du pont : golden aveugle »). Pas de DeepSeek. Ne JAMAIS lancer `test_epaisseur_500ans`.
Prérequis : ① fait (lire `00_etat.md` pour ses écarts).

## Contexte vérifié au code (2026-12-18)
- Version : `ENGINE_VERSION = "0.6.38"` (`tools/simserver/version.py:1050`), historique
  commenté au-dessus (suivre le style).
- `player.gestes_outil` = `OUTIL_DU_GESTE` sérialisé (`serialize.py:617`), lu par
  `world/WorldView.Outils.cs:70` (dictionnaire verbe → outil).
- Route plante : `tools/simserver/plante_route.py` (`VERBES`, `couper` l.101, `tailler` l.143+) ;
  réponse `bilan(applied, cost, gain, message)` (`tools/simserver/actions.py:116`).

## À faire (intention)
1. **Route `couper`** : accepte `target.segment` (désigné à la souris, mêmes validations que
   `tailler` : entier, dans la structure, collet protégé) et `garder_bois` ; appelle la façade ①.
   Sans segment : comportement de repli défini par ① (apex). Message = le NOM du résultat
   (« taillé : pommier », « branche coupée : chêne »).
2. **Refus de borne** : la réponse porte un champ de refus distinct (ex. `refus: "borne"`, plus
   l'outil et la cible) quand l'outil ne peut pas, pour que la vue fasse clignoter en rouge
   sans parser le message. Aucune Vigueur dépensée.
3. **Snapshot** : `gestes_outil` devient verbe → LISTE d'outils (ou forme équivalente décidée en
   ①) ; exposer les bornes des outils (`player.outils[*].bornes` ou bloc statique) pour un futur
   pré-survol. Garder les clés existantes.
4. `tailler` : retirer de la palette joueur (le joueur n'a plus que `couper`), garder la route
   pour compat des bancs.
5. **Version** 0.6.39 + entrée d'historique. Tests de pont (`tests/simserver/`) adaptés/ajoutés :
   refus de borne, segment désigné, nom du résultat, forme de `gestes_outil`.

## Ne PAS faire
Toucher au C# (③), aux gestes de main (sprint B), au moteur au-delà d'un correctif signalé.

## Fin de tronçon
Golden identique + snapshot comparé, suites vertes, `00_etat.md` (forme exacte du protocole
pour ③), commit.
