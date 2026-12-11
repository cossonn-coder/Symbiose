# 2026-12-11 — F5 du sprint BEAU TEMPS & ANÉMOMÈTRE validé, sprint archivé

Nico a validé au F5 l'anémomètre sur le faîtage, la girouette et les deux liens des lettres de Gaston
(D150 a). Le sprint passe en `sprints/_clos/sprint_beau_temps_toit/`. D150 est fermée et archivée.

## Retours → D151 (à concevoir)
- **« Ciel dégagé » nomme deux ciels** : un ciel nu et un ciel avec quelques nuages. Il faut deux noms. Cause au code :
  le texte (`SkyPanel.SkyRead`, neb < 0,20) et le dessin (`SkyVignette`, charge neb + ½·conv < 0,18) n'ont
  pas les mêmes seuils.
- **Pas de texte sous la fenêtre météo** dans la version finale, au moins dans les premiers paliers : le
  joueur lit le ciel dessiné, sans aide textuelle. Cela remet en cause la ligne perceptive « toujours visible »
  (§5 de la conception de la fenêtre météo). À traiter avec D54 (a), le HUD diégétique.
