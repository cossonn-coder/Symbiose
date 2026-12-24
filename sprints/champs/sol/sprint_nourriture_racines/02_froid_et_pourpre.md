# 02 — La terre froide et les feuilles pourpres (golden re-figé, annoncé)
**But** : EX-20. Au printemps froid, les feuilles sont pourpres puis reverdissent ; en terre pauvre, elles le restent.
## À faire
1. **Frein du phosphore par le froid** dans l'étage du haut, prise ET nourriture ressentie. Conception, point 5 ; `RAMPE_P` dans `proto_sol.py`, sur `eco.temperature_sol`.
   - Le mettre dans la demande et dans `richesse` des cellules, PAS dans `facteurs_sol` : les pots s'en servent aussi, et l'essai les laissait tels quels.
   - Terre hors tuile : pas de `temperature_sol`. Prendre la moyenne du frein des tuiles (essai : `tP` ; patron `parts_moyennes`).
2. **Signe `pourpre`** dans `sim/semiologie.py` : rampe sur le phosphore reçu (`plant.nutrition_sentie[2][1]`), avec une mémoire courte (quelques semaines) pour ne pas clignoter. Seulement si la plante a des feuilles.
   - `semiologie.py` ne fait que LIRE. La mémoire s'écrit dans le tick, dans `_prelever`, à côté de `nutrition_sentie` : un champ neuf sur `PlantInstance` (`instance.py`, une ligne). La partir de la première mesure, pas de 1.
   - `DETECTEURS` (l. 242) et `PRIORITE` : juste après la chlorose (6), avant l'ombre (7), donc 6,5.
   - Repères [calcul à la main, plantain, sans champignons] : terre riche à 5 °C, phosphore reçu ≈ 0,39 ; à 13 °C ≈ 0,86 ; haut pauvre (0,1 de l'équilibre) ≈ 0,25, puis ≈ 0,39 en semaine 20. Un seuil vers 0,5 les sépare.
3. **Texte** (`sim/signes_corpus.py`) : première lecture, « feuilles pourpres » ; une fois appris, la cause, terre froide ou terre pauvre. Voix du naturaliste, pas de chiffre. Info-bulle : la cause vient du même calcul.
   Patron des deux causes : `soif_fond` (`tools/simserver/eau_pont.py`) et `VOIX_SOIF_FOND` (`signes_corpus.py` l. 308). Ici, la fonction pure qui dit « froid » ou « pauvre », et ses phrases ; le pont les livre au 04. Concept : `sol`, comme la chlorose.
   **Un signe voisin existe déjà** : le palier thermique `violace` (`sim/signes_corpus_thermique.py` l. 44, « feuilles pendantes teintées de violet », concept `météo`), froid de l'AIR ; sa fiche dit même « violet ou pourpre ». Le nouveau parle de la TERRE et du phosphore.
   Garder « violet » pour l'un et « pourpre » pour l'autre, retirer « ou de pourpre » de l'ancienne fiche, et dire dans la neuve ce qui les sépare : feuilles dressées ou pendantes. Les deux ensemble sont rares : 0 ou 1 plante violette par semaine, des semaines 1 à 15,
   en `full` [deuxième année, graines 42, 7, 2026], une seule bouffée l'hiver, 35 plantes sur 257 [graine 2026, 1 semaine].
4. **Légende et carnet** par les chemins des autres signes : `test_signes_legende` compte en dur 14 signes, il en faut 15. (`test_signes`, cité avant, parle des signes de la météo.)
## Ce que la mesure dit du froid
- Monde `full`, deuxième année, au pied des plantes : 0 à 3 °C en semaine 1, 9 à 11 °C en semaine 8 [médianes, graines 42, 7, 2026]. Le pourpre a donc sa place.
- **Un banc ouvert en semaine 1 part tiède**, à 11,7 °C, et passe 13 °C dès la semaine 3 [banc `deux_terres`, mêmes graines] : presque pas de froid. Pour la preuve, ouvrir sur une terre sortie d'hiver : `temperature_sol=3.0` dans `build_banc_tile`.
  Terre à 3 °C au départ : 6 °C en semaine 1, 13 °C entre les semaines 6 et 8 [même banc, mêmes graines].
- L'hiver, la terre passe sous 5 °C des semaines 39 à 52 environ, puis jusqu'à la 5 : tout ce qui garde ses feuilles sera pourpre des mois. Compter les plantes pourpres par saison en `full`, l'écrire pour la recette, ne rien régler.
## Golden
Il BOUGE (phosphore du printemps). Re-figeage annoncé.
## Preuve
Plantains en terre riche : pourpres avant la semaine 8, plus aucun en semaine 20, même faiblement ; en terre pauvre, encore pourpres en semaine 20. Trois graines. Si le milieu et le fond suffisent à reverdir la terre pauvre, les appauvrir aussi DANS LE BANC, et le dire.
Suites : `test_signes_legende`, `test_causes_bilan`, `test_posture_thermique`, `test_plasticite`, `test_sous_sol`, `test_conteneur`. Les seuils d'EX-20 seront rejoués après le sprint des réseaux.
