# ④ Vue / clôture : protocole PC, F5, docs, dette — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (résultats ①②③), `docs/rendu/splatting/conception_cuisson_cadree.md`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Objectif
Clore le sprint : ce que Nico doit jouer au PC, et la mémoire du projet à jour.

## À faire
1. **§F5 de `00_etat.md`** (liste pour Nico, ressenti + rapports à coller) :
   - rapport **C** après ×8, ×16, ×32 immobiles (~20 s chacun) puis un pan à la main de ~20 s à ×16 et à
     ×32 : lignes à lire = « pire fenêtre » (cause) et « plantes » (peints / réservés vides / hors cadre) ;
   - rapport **Z** après quelques zooms ×8↔×16↔×32 ;
   - ressenti : pan à ×16/×32 plus fluide ? trou au bord pendant un pan rapide ou un dézoom (toléré s'il est
     petit et bref) ? ombre d'arbre rognée près du bord ? faux contour visible ?
   - si ③ est OFF ou sauté : le dire, et ne lister que ce qui existe.
2. **Docs** : `docs/rendu/splatting/conception_cuisson_cadree.md` — ajouter un §8 « Résultat » (portes,
   chiffres VM, état de l'interrupteur).
3. **DETTE.md D146** : reliquat (t) → résolu / partiellement / non résolu avec la cause mesurée ; si la cause
   des à-coups est le pinceau CPU, l'écrire dans (t) (pas de dette neuve sans en fermer une, mémoire
   `feedback_surcharge_f5_dette`).
4. **BACKLOG.md** : sprint clos côté code, prochain = F5 de Nico.
5. **journal** : entrée du sprint (`journal/`, + ligne d'index dans `journal.md`, format des entrées
   voisines).
6. `00_etat.md` : sprint CLOS côté code, §REPRISE à jour.

## Ne PAS faire
- Toucher la cuisson ou `data/code/`. Lancer `test_epaisseur_500ans`.

## Fin de tronçon
Golden intact, build vert, commit.
