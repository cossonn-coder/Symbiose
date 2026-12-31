# ④ Pont, banc et calibrage

## Objectif
La vue peut tout lire et tout demander ; les nombres sont réglés par la mesure.

## Existant vérifié
- `tools/simserver/appentis_pont.py` : bloc en mots et commande (patron) ; dispatch et mixins dans `server.py` ; version dans `version.py` (0.6.70
  aujourd'hui), recopiée en dur dans cinq tests : `tests/simserver/` `voix`, `conteneurs`, `structures`, `emission`, `delta`.
- Une clé de plante se pose dans `tools/simserver/taille_pont.py` (`marquer_taille`, déjà appelé, clé absente si nulle), pas dans `serialize.py`, presque plein.
- Le snapshot peut être en delta (`pont_delta.py`) : une clé neuve sur la plante doit y passer.
- Fruits déjà envoyés par cohorte avec `nombre` ; la réponse d'une action joint un snapshot frais.

## À faire
1. `tools/simserver/reserve_pont.py` : `player.reserve` = lots {id, espèce, organe, texte, quantité en mots, niveau de contenant, état frais / avancé / gâté /
   qui sèche / séché, verbes possibles}. Mots fabriqués par le pont, aucun nombre dans les textes. Une commande `reserve` (verbe, lot).
2. Sur la plante : places de brins prises et nombre total, clé absente si rien n'est pris. `recolter` accepte le fruit ou le brin visé.
3. Snapshot avant / après, monde `full`, seed 42, quelques semaines, sans geste : identique hors clés neuves et version. Outil : `tools/verif_pont_identique.py` ;
   il compare tout le snapshot, donc retirer `player.reserve` avant l'empreinte.
4. Banc `tools/banc_recolte.py`, un an, 2 seeds : fruits pris, mangés, gâtés, séchés ; travail dépensé ; Vigueur rendue ; nombre de lots au plus fort.
   Profils : cueille ce qu'il mange, cueille tout, sèche ; puis l'automate du ③, en LIBRE et en BRIDE.
   D192 avait trouvé des fruits qui nourrissent moins que leur effort sur les arbres de bord (`qi_local` lisait hors de la tuile). C'est réparé depuis (D195) :
   remesurer d'abord, avant de toucher à une fiche.
5. Critères : manger ce qu'on cueille rend plus que l'effort de cueillette, pour chaque organe ; cueillir tout sans sécher en perd plus de la moitié ;
   sécher permet de manger tout l'hiver ; moins de 100 lots au plus fort. Si deux critères se contredisent, garder les valeurs et le dire.
6. Un banc F5 `recolte_gardee` (patron `data/code/bancs/objet_en_main.py` : bac, pied vieilli, fruits mûrs et verts déjà posés) : un pied mûr par organe, un bac, une réserve déjà garnie avec un lot gâté et un lot séché ;
   pieds en zone cultivée, pour que l'automate s'en occupe.
7. Reporter les valeurs retenues dans le doc §3.

## Ne PAS faire
Changer les fiches des 11 fruits réglées par D192 sans le signaler.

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
