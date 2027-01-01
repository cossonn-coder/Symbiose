# 03 — Écrire une lettre
Lire `00_etat.md`, la conception, les comptes rendus des 01 et 02. Vue C#.

1. **La feuille** : deux pouces, une zone de texte, la photo en petit avec une case pour ne pas la joindre, « envoyer », « laisser tomber ». Le jeu se met en pause. Papier et écriture du Courrier (`CourrierPanel.cs`), déjà dans le jeu.
2. **La photo** se prend AVANT d'ouvrir la feuille : sinon on photographie la feuille.
3. **Ouvrir** : touche N (libre le 2027-01-01, à revérifier), ou « écrire » dans le panneau qui s'ouvre en cliquant la boîte aux lettres. Dans la zone de texte, aucune touche ne déclenche un raccourci du jeu.
4. **Ce que le jeu ajoute** : champs de la lettre dans « Interfaces des outils ». L'endroit = la parcelle au centre de l'écran.
5. **Envoi** : par la classe sortie de `PhotoEcran.cs` au sprint du journal. Sans réseau, la lettre reste sur le disque et repart avec la suivante ; le jeu le dit. Pouce seul, sans un mot : permis.
6. **Le journal** : pendant une vision, une case « joindre la page du journal ».
7. Aide à l'écran et option de capture.

## Critères
Build vert. Captures regardées. Une lettre écrite par la vue, dans un dépôt jetable, passe `avis.py ranger` sans rien perdre, accents compris.
