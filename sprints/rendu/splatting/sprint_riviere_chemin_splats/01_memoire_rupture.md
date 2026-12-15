# ① Moteur + pont : mémoire de rupture des ouvrages d'eau (pont 0.6.35)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_riviere_chemin_splats.md` (R1, R4).

## Objectif
Un ouvrage d'eau rompu (`endiguer`/`deriver` non entretenu) doit laisser des **restes visibles** qui
s'effacent en quelques années (rendus au ④). Aujourd'hui `tick_ouvrages` (`data/code/fields/peripherie.py`,
~l. 652) remet `ouvrage = None` et la trace disparaît. On garde une **mémoire de rupture** dans le secteur.

## À faire
1. `fields/peripherie.py` :
   - `secteur_neutre` (~l. 132) : deux champs neufs, p. ex. `ouvrage_rompu: None` (type de l'ouvrage rompu,
     "endiguer"/"deriver") et `annees_depuis_rupture: 0.0`.
   - `tick_ouvrages` : à la rupture, poser `ouvrage_rompu` = type, horloge à 0 ; à chaque tick, faire vieillir
     l'horloge d'un secteur qui a des restes ; au-delà d'une constante nommée (p. ex. `RESTES_DUREE_ANS = 3.0`,
     commentée « placeholder F5 ») → `ouvrage_rompu = None`. Reposer un ouvrage (`deplacer_ligne_eau`) efface
     les restes (on rebâtit dessus). Déterministe, aucun tirage.
   - Compatibilité : les sauvegardes/états antérieurs n'ont pas ces clés → lire avec `.get(...)` partout.
2. `tools/simserver/peripherie_route.py` : ajouter `ouvrage_rompu` et `annees_depuis_rupture` à
   `CHAMPS_VUE` (la vue en a besoin pour estomper les restes — commenter pourquoi, comme pour `entaille_cm`).
3. `tools/simserver/version.py` : `ENGINE_VERSION` 0.6.34 → **0.6.35** + entrée d'historique.
4. Tests : compléter la suite périphérie concernée (`tests/test_peripherie_eau_roche.py` ou
   `test_peripherie_pont.py`, au plus proche de l'existant) : rupture → restes posés ; vieillissement →
   effacement à la durée ; nouvel ouvrage → restes effacés ; clés présentes dans le bloc pont.

## Golden
**INCHANGÉ** attendu (`bce813af…`) : le smoke n'a pas de ceinture, `tick_ouvrages` y est no-op. Tout écart =
régression, pas un re-figeage.

## Ne PAS faire
Aucun effet écologique des restes (pas d'humidité, pas d'ombre) — c'est un artefact visuel issu de la
vérité Python. Ne pas toucher au C# (le ④ lira les clés). Ne pas lancer `test_epaisseur_500ans`.
`test_peripherie` a 1 échec PRÉ-EXISTANT (70/71) : ne pas le compter comme régression, ne pas l'aggraver.

## F5
Aucun (rien de visible avant le ④).
