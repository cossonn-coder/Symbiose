# 02 — La terre froide et les feuilles pourpres (golden re-figé, annoncé)
**But** : EX-20. Au printemps froid, les feuilles sont pourpres puis reverdissent ; en terre pauvre, elles le restent.
## À faire
1. **Frein du phosphore par le froid** dans l'étage du haut, prise ET nourriture ressentie. Conception, point 5 ; `RAMPE_P` dans `proto_sol.py`, sur `eco.temperature_sol`.
   - Le mettre dans la demande et dans `richesse` des cellules, PAS dans `facteurs_sol` : les pots s'en servent aussi, et l'essai les laissait tels quels.
   - Terre hors tuile : pas de `temperature_sol`. Prendre la moyenne du frein des tuiles (essai : `tP` ; patron `parts_moyennes`).
2. **Signe `pourpre`** dans `sim/semiologie.py` : rampe sur le phosphore reçu (`plant.nutrition_sentie[2][1]`), avec une mémoire courte (quelques semaines) pour ne pas clignoter. Seulement si la plante a des feuilles.
   - `semiologie.py` ne fait que LIRE. La mémoire s'écrit dans le tick, dans `_prelever`, à côté de `nutrition_sentie` : un champ neuf sur `PlantInstance` (`instance.py`, une ligne). La partir de la première mesure, pas de 1.
   - `DETECTEURS` (l. 242) et `PRIORITE` : juste après la chlorose (6), avant l'ombre (7), donc 6,5.
   - Repères [calcul à la main, plantain, sans champignons] : terre riche à 5 °C, phosphore reçu ≈ 0,39 ; à 13 °C ≈ 0,86 ; haut pauvre (0,1 de l'équilibre) ≈ 0,25, puis ≈ 0,39 en semaine 20.
   - **Un seuil à 0,5 ne verrait jamais le pourpre au banc** : la terre s'y réchauffe trop vite, le reçu ne descend qu'à 0,52 à 0,61 (tableau plus bas). Viser un signe qui naît vers 0,65 et qui est plein vers 0,3 ; à caler par la mesure. Plus haut, une terre riche un peu vidée en semaine 20 resterait faiblement pourpre.
3. **Texte** (`sim/signes_corpus.py`) : première lecture, « feuilles pourpres » ; une fois appris, la cause, terre froide ou terre pauvre. Voix du naturaliste, pas de chiffre. Info-bulle : la cause vient du même calcul.
   Patron des deux causes : `soif_fond` (`tools/simserver/eau_pont.py`) et `VOIX_SOIF_FOND` (`signes_corpus.py` l. 308). Ici, la fonction pure qui dit « froid » ou « pauvre », et ses phrases ; le pont les livre au 04. Concept : `sol`, comme la chlorose.
   **Un signe voisin existe déjà** : le palier thermique `violace` (`sim/signes_corpus_thermique.py` l. 44, « feuilles pendantes teintées de violet », concept `météo`), froid de l'AIR ; sa fiche dit même « violet ou pourpre ». Le nouveau parle de la TERRE et du phosphore.
   Garder « violet » pour l'un et « pourpre » pour l'autre, retirer « ou de pourpre » de l'ancienne fiche, et dire dans la neuve ce qui les sépare : feuilles dressées ou pendantes. Les deux ensemble sont rares : 0 ou 1 plante violette par semaine, des semaines 1 à 15,
   en `full` [deuxième année, graines 42, 7, 2026], une seule bouffée l'hiver, 35 plantes sur 259 [graine 2026, 1 semaine]. Recompté le 2026-12-25.
4. **Légende et carnet** par les chemins des autres signes : `test_signes_legende` compte en dur 14 signes (l. 49 et 54) et 20 appris (l. 180) : 15 et 21. Le nom court de la cause fait moins de 40 lettres (l. 170). (`test_signes`, cité avant, parle des signes de la météo.)
## Ce que la mesure dit du froid
Relevé refait le 2026-12-25, après « l'air qui sèche » ; semaines comme à l'écran.
- Monde `full`, deuxième année, au pied des plantes : −1 à 2 °C en semaine 1, 5 à 10 °C en semaine 8, 11 à 13 °C en semaine 10 [médianes, graines 42, 7, 2026]. Le pourpre a donc sa place.
- **Un banc se réchauffe bien plus vite que le jardin.** L'ancien relevé (« 13 °C entre les semaines 6 et 8 ») ne se retrouve pas, ni sur ce code ni sur celui d'avant.
  | Terre à l'ouverture (semaine 1) | Écran, semaine 2 | semaine 3 | semaine 4 | Reçu prévu en semaine 2 |
  |---|---|---|---|---|
  | 11 °C, sans rien faire | 11,7 | 12,6 | 13,6 | 0,79 |
  | 3 °C | 7,7 à 8,8 | 10,6 à 12,3 | 12,6 à 14,7 | 0,55 à 0,61 |
  | 0 °C, celle du jardin | 7,2 | 11,4 | 14 | 0,52 |

  [terre franche, bancs `deux_terres` et `pied_arbre`, graines 42, 7, 2026 ; reçu calculé, haut à l'équilibre]. Pour la preuve, ouvrir à `temperature_sol=0.0`. Le froid n'y dure que deux semaines : c'est la mémoire du signe qui le laisse voir ensuite.
- **« Terre riche » = le haut à l'équilibre** (0,8 de phosphore pour une terre franche, 1,0 à l'ouverture du jardin), pas au plafond : à 3,0 le froid ne ferait jamais rougir. « Pauvre » = 0,1 de l'équilibre, ce que le jardin connaît : haut à 0,39, 0,00 et 0,15 de l'équilibre au pied des plantes, au début de la troisième année [médianes, graines 42, 7, 2026].
- L'hiver, la terre est sous 5 °C de la semaine 40 à la 52, puis jusqu'à la 4 à 8 [mêmes parties] : tout ce qui garde ses feuilles sera pourpre des mois.
## EX-20 avec les valeurs du jardin
Au banc, le pourpre s'en va. **Au jardin, il risque de rester** : le phosphore du haut y est déjà bas. Prévision grossière, avec le haut d'aujourd'hui, et un milieu et un fond à leur part de départ (la recharge sera deux fois plus lente, mais une partie de la prise ira dessous) :
| Part des plantes en feuilles qui recevraient moins de 0,5 (moins de 0,6) | graine 42 | graine 7 | graine 2026 |
|---|---|---|---|
| Premier été | 0 (0) % | 0 (0) % | 0 (0) % |
| Hivers 1 et 2 | 93 à 95 (99) % | 95 à 98 (99) % | 97 (99 à 100) % |
| Deuxième printemps, semaines 1 à 8 | 79 (90) % | 70 (84) % | 91 (97) % |
| Deuxième été | 39 (45) % | 44 (52) % | 61 (67) % |

[calcul sur trois parties de `full`, une par graine, automate éteint ; plantes-semaines]
- **À mesurer une fois codé**, même monde, mêmes graines, deux ans : la part des plantes en feuilles qui portent `pourpre`, par saison, en séparant froid et pauvre ; et, en semaine 20 de l'an 2, celles dont le haut est à 0,8 de l'équilibre ou plus : elles, au moins, doivent avoir reverdi.
- Ne rien régler. Si plus du tiers des plantes restent pourpres au deuxième été, l'écrire en tête de `00_etat.md` : c'est à dire à Nico avant la recette, UC-6 promet un pourpre de printemps qui s'en va.
## Ce que le joueur perd
- Au printemps, les plantes prennent moins de phosphore, donc poussent moins vite (voulu, DEC-28). Donner l'écart de croissance de mars à mai, avant et après.
- **Une seule couleur à la fois** : la vue garde le signe coloré le plus fort (`PlantRenderer.cs` l. 311). Un pourpre plein cacherait l'hiver l'acclimatation et l'ombre, l'été une partie de la chlorose et de la soif. Compter combien de plantes changent de couleur dominante ; le 05 le regarde à l'écran.
## Golden
Il BOUGE (phosphore du printemps). Re-figeage annoncé.
## Preuve
Plantains en terre riche : pourpres avant la semaine 8, plus aucun en semaine 20, même faiblement ; en terre pauvre, encore pourpres en semaine 20. Trois graines. Si le milieu et le fond suffisent à reverdir la terre pauvre, les appauvrir aussi DANS LE BANC, et le dire.
Suites : `test_signes_legende`, `test_causes_bilan`, `test_posture_thermique`, `test_plasticite`, `test_sous_sol`, `test_conteneur`. Les seuils d'EX-20 seront rejoués après le sprint des réseaux.
