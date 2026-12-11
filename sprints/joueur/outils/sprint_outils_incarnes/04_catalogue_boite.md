# ④ Catalogue d'objets, colis, boîte aux lettres (moteur + pont)

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (§①-③), `docs/joueur/outils/conception_outils_incarnes.md` §5.
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Objectif
On **commande** les outils et objets au catalogue (= magazine étendu aux objets, Vigueur) ; le colis arrive la
semaine suivante à la **boîte aux lettres** ; on le prend. L'Atelier ne vend plus d'outils (il construit, ③).

## À faire
1. **Commander** : étendre `sim/magazine.py` (ou un module voisin si la responsabilité y gonfle trop — garde-fou
   taille ≤ 300 LDC) d'une offre d'**objets** reprise du registre `OUTILS` (provenance `catalogue`, avec leur
   `requiert` : la girouette garde la fenêtre météo). Même gate/débit que `acheter_au_magazine` (Vigueur payée
   en entier ou rien). Idempotence : un outil déjà possédé n'est pas re-commandable, SAUF un outil dont le
   métal est très rouillé (arrosoir percé) — à trancher simplement et consigner.
2. **Livraison** : commande → `en_route` ; au pas hebdo joueur suivant → lieu `boite`. `prendre_colis` (clic sur
   la boîte) → outil en main (si on tient déjà un outil, celui-ci part à l'atelier ; consigner). La **girouette** livrée se pose directement sur la cheminée à
   la prise du colis (marqueur `posseder_girouette` comme aujourd'hui).
3. **Atelier** : `acquerir_outil` n'est plus offert par l'Atelier (garder la fonction, marquer obsolète ; la
   commande du pont `acheter_outil` répond par un refus explicite ou est redirigée — vérifier au code les
   appelants, `tools/simserver/actions.py`, `voix.py cmd_atelier`, tests). Les MATÉRIAUX (`acheter_materiau`,
   mulch importé) : les basculer aussi au catalogue (c'est de la commande), même livraison par colis.
4. **Boîte aux lettres** : état `boite` (colis en attente, `drapeau` = lettre non lue OU colis). Position :
   **en lisière devant la maison**, côté fixé par hash du seed, au bout d'un chemin carrosable en terre ;
   exposer au pont la géométrie MONDE (point de la boîte, tracé du chemin = polyligne simple de la façade de la
   maison au bord du monde) — chemin NON simulé (aucune écriture dans les champs ni dans la périphérie).
   Vérifier au code d'où vient « lettre non lue » (`tools/simserver/courrier.py`, `sim/quetes.py etat_courrier`).
5. **Pont** : `player.boite {drapeau, colis[]}`, `monde.boite_aux_lettres {x_cm, y_cm, chemin[]}` (placement des
   clés au choix, cohérent avec le snapshot), commandes `commander_objet`, `prendre_colis`, offre du catalogue
   (objets) dans `cmd_magazine`. Version montée. Comparer le snapshot HEAD vs après (hors clés neuves) sur
   12 semaines `full` : identique (`tools/verif_pont_identique.py` si adapté).

## Tests
`tests/test_catalogue_objets.py` : commander (débit, refus fonds, requiert girouette), livraison en S+1, drapeau
(lettre / colis), prendre le colis, Atelier ne vend plus, matériaux livrés. Suites touchées vertes (magazine,
outils, fenêtre météo, pont).

## Golden
**Inchangé** (`bce813af…`).

## NE PAS
Pas de C#, pas de chemin simulé, pas de bâtiment Atelier (D153).

## Fin
`00_etat.md` : tableau + §④ (règles tranchées, écarts).
