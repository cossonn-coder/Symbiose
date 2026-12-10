# ④ Cuisson splats : pièces du ciel, coq girouette, anémomètre — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/interface/conception_fenetre_meteo_rose.md` (§2 D1, §3.5),
`tools/splat/README.md` (§État courant, §Soleil cuit, §Usage, §Format d'une pièce),
`docs/rendu/splatting/conception_stylisation_pixelart.md` (style cible : la 1ʳᵉ tomate splats,
`docs/rendu/splatting/prototype/tomate_final.png`).
Code : `tools/splat/cuire.js`, `tools/splat/cuire_maison.js`, `tools/splat/recettes/maison_cheminee.js`,
`maison_porte.js` (échelle et palette de la maison), une recette météo (goutte/flocon) et une recette
orientable à lacets (ex. faune) comme modèles ; `visuals/HouseNode.Splats.cs` + `MaisonSplats` (comment la vue
lit une pièce de maison), `world/SkyVignette.cs` (ce que l'encart peint aujourd'hui).
Golden attendu : **`bce813af…` INTACT** (assets + outil VM, `data/code/` jamais touché).

## Règle : réutiliser l'existant
Recettes, cuisson par prise parallèle, soleil sud cuit, densité 8 max, 4 vues : tout existe. Une recette neuve
suit le modèle le plus proche ; aucun nouvel outil de cuisson sauf manque avéré (l'écrire).

## A. Pièces du ciel (encart, densité 8, affichées ×4 dans l'encart)
Recettes neuves (noms libres, préfixe `ciel_`) : **3-4 nuages** de formes distinctes (cumulus bombé, banc étiré,
lambeau), **astre** (disque) et **halo** (anneau voilé), **bande de brume**. Une seule vue (l'encart ne tourne
pas avec D35) ; cuites au soleil cohérent avec le ciel (lumière d'en haut). Elles doivent pouvoir être
**teintées à l'exécution** (gris couvert → plomb) sans recuisson : vérifier comment la palette indexée
(`palette_indexee.gdshader`, ton 0-4 + matériau) le permet, et choisir un matériau « nuage » existant ou neuf
en conséquence. Taille : remplir un encart de 60×38 pixels d'art (240×152 écran) — un nuage ≈ 12-25 px d'art.

## B. Coq girouette (sur la cheminée)
Recette `girouette_coq` : coq de profil en métal sombre sur une flèche, monté sur un axe et une croix
cardinale discrète. **16 lacets × 4 vues** (le coq pointe dans 16 directions monde ; la vue o lit `_o<o>`,
lacet à l'écran comme `LacetEcran`). Échelle réelle : ~40 cm de long sur une maison de 8 m (lire l'échelle de
`maison_cheminee`). Paliers comme la maison (×0,5 → ×8, densité max 8). Vérifier la cohérence d'échelle sur une
planche avec la cheminée (`planche_soleil.js` ou contrôle maison).

## C. Anémomètre (devant la porte)
Recette `anemometre` : mât fin (~1,5 m), croisillon à 3 coupelles hémisphériques. **Quelques poses de rotation**
(ex. 4 : la rotation des coupelles se lit par alternance de poses ; un tiers de tour suffit par symétrie)
× 4 vues. Échelle vs `maison_porte`.

## D. Contrôle
Planche PNG de contrôle (ciel : les pièces sur fond ciel clair et plomb ; coq : 16 lacets × 4 vues ; anémomètre :
poses × vues) sous `sprints/joueur/interface/sprint_fenetre_meteo_rose/planche/`, lue par toi avant de conclure.
Poids disque ajouté (Mo) et temps CPU de cuisson, avec leur limite dans le libellé.

## Ne PAS faire
- Recuire les familles existantes. Changer densité / soleil / palette globale.
- Écrire la vue C# (⑤⑥). Toucher `data/code/`. Lancer `test_epaisseur_500ans`.

## Fin de tronçon
`00_etat.md` : ligne du tableau, noms des recettes/fichiers produits, matériau de teinte choisi, poids, chemins
des planches. `tools/splat/README.md` : une ligne par recette au tableau des fichiers. Golden intact. Commit
(assets compris, `.import` exclus si la règle du dépôt les exclut — vérifier `.gitignore`).
