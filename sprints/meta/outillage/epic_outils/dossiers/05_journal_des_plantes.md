# Le journal des plantes
Manger un psilocybe ouvre un journal : qui parle, où, et ce qu'il ressent.

## La nature
- Une plante montre son état par ses feuilles et son port ; elle ne parle pas. Le psilocybe est un passage assumé vers l'imaginaire.

## Le jeu aujourd'hui
- Des phrases s'affichent au-dessus des êtres (`sim/vision.py`, `sim/voix_etres.py`).
- Elles se chevauchent et ne disent pas qui parle [deux photos de Nico, 31/12].

## Les options
- Un instantané de la semaine, ou le récit de plusieurs semaines.

## Effets sur les autres thèmes
- Les essais en jeu peuvent joindre ce journal à un « pas bon ».

## Le coût
- Non mesuré ; rien ne se calcule tant qu'on n'ouvre pas le journal.

## Le conseil
- L'instantané, trié par gravité, à copier d'un clic.

## Après la critique
- Corrigé avec le journal, sinon il ment : la bête « nourriture rare » qui dit se plaire, « Chêne me prend la lumière » sans « Le », la « soif » dite trop tard (D213, D201 c).

## Décisions
### DEC-11 — Le journal montre tout le jardin cette semaine, une ligne par plante
- **État** : prise le 2027-01-01
- **Détail** : nom, place, ressenti, depuis quand ; les plus mal en point d'abord ; un bouton pour copier, un pour envoyer la page à Claude.

### DEC-29 — Choix technique pris par Claude : « depuis quand » se note chaque semaine, sans chercher le coupable
- **État** : prise le 2027-01-01
- **Pourquoi** : faire parler tout le jardin coûte 31 à 41 ms pour une semaine de 505 à 525 ms [157, 160 et 155 plantes, graines 42, 7, 2026, une partie chacune, VM]. On note donc les seuls besoins ; le nom du voisin en cause se cherche à l'ouverture du journal. Si c'est encore trop, une plante sur quatre par semaine, et le journal écrit « depuis environ ».

### DEC-30 — Choix technique pris par Claude : une plante est « flétrie » dès que la vue le dessine
- **État** : prise le 2027-01-01
- **Pourquoi** : le signe `secheresse` change l'image dès 0,01 (`SeuilTeinte`, `visuals/PlantRenderer.cs`) [VM, n=1 plante témoin]. Le test compte déjà toute plante qui porte ce signe : c'est le choix le plus exigeant, aucun seuil n'est baissé. Un seuil plus haut (0,3) laisserait des plantes dessinées assoiffées sans le dire : 247 sur 593 [n=3 graines].
