# ① Moteur — l'abri de jardin, lieu des outils (sprint ABRI DE JARDIN, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/outils/conception_abri_etabli.md` §1 et §4 (ligne Pierre).
Python + pont. Golden **INCHANGÉ** (tout opt-in : mondes de jeu `full`/`propre` seulement).

## Objectif
Un 3ᵉ lieu réel, l'**abri de jardin**, où l'on range les OUTILS ; l'appentis ne garde que les ressources.

## À faire
1. **Géométrie** : nouveau module (ex. `sim/abri_lieu.py`) sur le patron EXACT de `sim/appentis_lieu.py` (`geometrie`,
   `poser`, `lire`, clé `game_state["abri_lieu"]`), adossé au pignon **opposé** à celui de l'appentis (lire `cote` de
   `appentis_lieu.geometrie` ; ne pas re-tirer un hash). Dimensions placeholders du même ordre (300×150×220 cm),
   pris sur l'emprise de la maison (aucun obstacle neuf lumière/vent : NE PAS l'ajouter aux occulteurs). Vérifier
   que l'emprise de la maison porte bien les deux rectangles sans chevauchement avec l'appentis.
2. **Lieu rangé** : ajouter `abri` aux lieux de `sim/outils_usure.py` (`RANGES`, `ABRIS` : à l'abri = pas de rouille
   ni pourriture). Le **défaut** de `sim/outils_objets.ranger` (aujourd'hui `LIEU_RANGEMENT = APPENTIS`, ou l'Atelier
   s'il est bâti — relire la règle) devient **l'abri** quand il existe (monde de jeu) ; l'appentis cesse d'être un
   lieu de rangement d'OUTILS, **sauf la hache** (sa place est le billot de l'appentis — intention ; choisir le
   mécanisme le plus simple et le documenter). `livrer` d'un achat direct → abri. Hors monde de jeu (abri absent) :
   comportement d'aujourd'hui inchangé (bancs, tests).
3. **Pierre à aiguiser** : nouvelle entrée du registre `sim/outils.py` (objet de pose, sans pièces d'usure, provenance
   `depart` ou équivalent — vérifier les provenances existantes), posée **rangée à l'abri** à l'init des mondes de
   jeu (là où `init_outils_depart` est appelé ; elle ne traîne PAS au jardin). Voix : `outil_corpus` (entrée en mots).
4. **Affûter** (`sim/outils_usure.affuter`) : lieu ∈ (abri, atelier) ; dans un monde de jeu, **pierre requise** au
   même lieu que l'outil, sinon refus en mots (« il te faudrait une pierre ») AVANT dépense. Aucun autre changement
   de coût ni de résultat (la qualité arrive au sprint atelier ①). Le déclencheur `premiere_casse` reste juste.
5. **Pont** (`data/code/tools/simserver/`) : `world.abri` (géométrie, comme `world.appentis`) ; `ranger_outil` accepte
   `lieu: "abri"` ; bloc joueur : outils `lieu` = `abri` ; pierre visible (objet ou `materiel_possede`, suivre le
   patron le plus proche). Bump de version patch (`version.py`).
6. **Tests** : nouveau `tests/test_abri.py` (géométrie opposée, rangement par défaut, hache à l'appentis, pierre au
   départ, affûter sans pierre refusé / avec pierre accepté, monde sans abri inchangé) ; adapter `tests/test_ranger_lieu.py`
   et les suites outils (`grep -l outils tests/`) qui supposaient l'appentis = lieu de rangement.
7. `00_etat.md` §① (mesures, écarts au kickoff).

## Ne PAS faire
Pas de C# (② s'en charge, sauf adapter un appel C# qui casserait la compilation) ; pas d'ombrage ni de vent pour
l'abri ; pas de meule/étau/brosse/huile (sprint atelier) ; pas de migration de save.

## Vérifier
`python3 -m tests.test_golden` → `bce813af…` ; suites outils + `test_abri` vertes ; `dotnet build Symbiose.csproj` vert.
