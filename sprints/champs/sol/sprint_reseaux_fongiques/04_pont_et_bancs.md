# 04 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-20, EX-23 à EX-31 et EX-45 existe dans le pont.
## À faire (version du pont incrémentée)
- `fields` : `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite` (0 à 1, par parcelle de tuile).
- `carpophores` : un 9ᵉ champ, la clé du réseau. Les huit premiers ne bougent pas : la vue les lit par rang.
- Résultat de `becher` : `reseau_coupe` (0 à 1).
- Banc **`moutarde_ble`** : deux carrés, moutarde et blé la première année, puis plantain des deux côtés l'année suivante ; terre pauvre en phosphore, même terre des deux côtés. Variante `couvert` : moutarde semée en septembre contre
  terre nue. Modèle : `epic_sous_sol/mesures/uc6_moutarde.py`.
- Banc **`souches`** : deux souches égales, l'une déjà prise par les champignons du bois, le parasite au bord des deux. Variante `arbres` : quatre pommiers du même âge, sain ou affaibli, avec ou sans parasite, trop loin pour se gêner.
- Une variante est un nom de banc à part (`moutarde_ble_couvert`, `souches_arbres`) si `init` n'a pas d'option pour cela : le dire dans `00_etat.md`, le testeur en a besoin.
- Au banc `deux_terres`, les trois graines donnent la même courbe d'eau : une seule mesure (tri du sprint 2). Dire ce que la graine change dans `moutarde_ble` et `souches` (EX-24, EX-28 à EX-30, EX-45) ; si c'est rien, écrire `[une seule mesure]`.
- **EX-29, le pourpre ne doit pas être partout** (tri de la nourriture, 2026-12-25). Le test compte les plantains qui PORTENT le signe, semaines 4 à 26 de l'an 2, et en veut plus après la moutarde. Or au banc `phosphore`, la terre pauvre
  (0,08 de phosphore en haut) les garde tous pourpres, 9 sur 9 en semaine 20, à 0,23 de phosphore reçu [graines 42, 7, 2026] : les deux carrés seraient à égalité. Choisir une terre où le plantain passe au-dessus de 0,6 avec le réseau et reste
  dessous sans lui, et compter à part les premières semaines, où le froid rougit les deux côtés.
- **EX-30** : `n_milieu` et `n_fond` sont déjà dans le pont (0.6.55). Poser les tuiles à mi-hauteur (`ALT_BASE`, comme `bancs/racines.py`) : un creux reçoit plus d'averse et se fait laver davantage.
- **EX-28 à EX-30, la place compte** : jouer aussi les carrés échangés. Au jardin, une seule plantation a donné la mauvaise lignée gagnante (EX-19).
- `tools/simserver/serialize.py` est à 385 lignes de code sur 400 : n'y mettre que l'appel, le reste dans un fichier à part, comme `mineraux_pont.py`.
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Jouer les exigences du sprint par le pont, chiffres dans `00_etat.md`. Rejouer EX-5 à EX-8, EX-10, EX-19 et EX-22.
