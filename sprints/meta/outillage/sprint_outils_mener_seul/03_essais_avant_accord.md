# 03 — Essayer avant de demander l'accord (EX-33 ; D203 a, j)
Lire `00_etat.md`, la conception, et « Interfaces des outils » dans `epic_outils/02_exigences.md`.

## Pourquoi
La plus grosse part des arrêts de l'epic Sous-sol venait d'exigences imprécises, vues seulement en les jouant, après l'accord.

## À faire
1. **Champ `Essayé`** dans chaque exigence de preuve machine ou image : ce qu'on a mesuré et quand, ou `impossible avant le code, <raison>`. Pour une nouveauté, l'essai se fait sur un prototype hors dépôt, ou au moins sur le jeu actuel : la mesure existe-t-elle, le seuil est-il hors du bruit ?
2. **`controle.py essais <epic>`**, contrôle neuf : refuse une exigence sans ce champ, un champ sans chiffre ni raison, et un epic où plus d'un tiers des nouveautés sont « impossibles » [seuil choisi, à revoir après deux epics]. Il nomme chaque exigence fautive. `exigences` ne change pas : les epics déjà accordés restent conformes.
3. Gabarit `02_exigences.md` : le champ, avec un exemple de chaque sorte.
4. Deux règles de l'audit, en avertissement et non en refus : une nouveauté jugée sur un banc ou un temps imposé sans jumelle dans un jardin ordinaire ; une part comptée sur un petit nombre de plantes sans minimum écrit. `avertissement : …`, la sortie ne change pas. Jamais pour une exigence « sans monde » : le test d'EX-33 veut que seules les fautives soient nommées.

## Critères
EX-33 sur deux faux epics. L'epic outils, accordé avant ce contrôle, n'a pas à y passer : le dire dans la docstring. `EX-33.patch` : le champ n'est plus exigé.
