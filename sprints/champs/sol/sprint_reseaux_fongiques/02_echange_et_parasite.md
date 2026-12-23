# 02 — L'échange et la dispute des souches (golden re-figé, annoncé)
**But** : le réseau compte pour la plante, la moutarde s'en passe, le parasite trouve à qui parler. Conception, points 4 à 6.
## À faire
1. **La plante paie** : `sim/bilan.part_racinaire` suit le besoin de phosphore (modèle : fonction du même nom dans `proto_sol.py`). Ce qui part au réseau nourrit le réseau des racines là où sont ses racines ; le reste nourrit le
   microbiome, comme aujourd'hui. Le compte des sucres reste juste : rien ne se dépense deux fois.
2. **Le réseau rend** : prise de P, nourriture ressentie, Qi et secours des racines rongées lisent le réseau des RACINES, plus `mycelium`. `myco_effectif` reste la source unique. `MYCO_P_BONUS` passe à 1,5, commentaire et source à jour.
   Les pots gardent leur `mycelium` et le bonus d'aujourd'hui.
3. **Non-hôtes** : la liste est dans la fiche du réseau (`Brassicaceae`), jamais dans le code des plantes.
4. **Parasite** : `pression_parasite` lit le réseau du parasite. Un hôte affaibli le nourrit, et son effet s'efface en quelques mois (× 0,93 par semaine). Un arbre sain n'est jamais touché.
5. **Bois** : `mycelium` avance aussi depuis ses voisines, et prend au parasite jusqu'à 70 % d'une souche.
## Golden
Il BOUGE (sucres, prise de P). Re-figeage annoncé ; population et vigueur aussi s'ils bougent.
## Preuve
Dans le moteur, trois graines : EX-28, EX-29 et EX-45 au niveau des tests (l'essai donnait 12 % de réserves en moins pour l'arbre affaibli [26 semaines, 5 arbres, graine 42]). `test_mycelium`, `test_parasite`, `test_maladies_racines`,
`test_inoculum`, `test_campagnol_uptake`, `test_caracteres_sol`, `test_bilan` verts ou écart expliqué. Rejouer EX-20 : le pourpre doit encore partir en terre riche. Cinq ans : plantes et tick du même ordre.
