# 03 — La page (EX-24)
Lire `00_etat.md`, la conception, « Interfaces des outils ». Vue C#.

1. **Un onglet « Journal des plantes »** dans `ConsultationPanel`, présent seulement pendant la vision. Il s'ouvre de lui-même à la première semaine de vision, une seule fois. Liste à faire défiler, lisible, fond uni. Avec l'état de chacun, un mot pour la gravité, pas de chiffre ni de barre.
2. **Cliquer une ligne** amène la caméra sur la plante.
3. **« Copier »** : le texte de la réponse dans le presse-papiers.
4. **« Envoyer à Claude »** : écrire `journal_<date>.txt` dans `captures_jeu/` et l'envoyer par le chemin de la touche S. Sortir de `WorldView.PhotoEcran.cs` une classe à part qui envoie un fichier quel qu'il soit : les essais s'en serviront. Elle ne range et n'efface aujourd'hui que `photo_*.png` ; l'étendre. Jeu empaqueté : copie sur le disque, pas de git.
5. **`tools/lire_photos.sh`** liste aussi les journaux. Il supprime la branche après lecture : tout fichier qu'il ne nomme pas serait perdu. Il doit donc nommer tout ce qu'il a sorti.
6. L'info-bulle garde ses phrases. Les phrases qui se chevauchent à l'overdose (D213 a) restent : le journal les remplace pour lire. Le dire dans la dette.
7. **Point pour la recette** dans `00_epic.md`, avec la façon d'avoir un psilocybe tout de suite (`debug`, `carpophore`).

## Critères
Build vert. Captures regardées : la page en monde `full`, en haut et en bas de liste. L'envoi est essayé sur un dépôt jetable, jamais sur le vrai `origin`. `DETTE.md` : D213, D201 (c) fermées avec leur preuve.
