# Sprint RAPPORT DES GELS (D154) — état partagé

Conception **FIGÉE le 2026-12-15** : `docs/meta/outillage/conception_rapport_gels.md`. Pur outillage
(vue + pont). Golden **`bce813af…` intact** à tous les tronçons. Pas de DeepSeek.

## Décisions (Nico, 2026-12-15)
- D1 fenêtres « hors jeu » (focus perdu / réduite) exclues des stats, listées à part.
- D2 rendu Godot mesuré en permanence ; repli si > 1 ms/image au PC.
- D3-D5 attente du pont sur le fil principal, « reste » ventilé (pont / hors _Process / CPU vs mur),
  tick client ventilé (moteur / sérialisation / transport / parse / octets).
- D6 banc VM qui simule les gels et vérifie l'attribution.
- Ce sprint MESURE, ne corrige rien. Hypothèse à trancher : appels synchrones au pont depuis le fil
  principal (Observer, Palette, SaisirOutil…) bloqués par le step en vol.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_pont_serialisation.md` — chrono sérialisation + octets, pont 0.6.34 | à faire |
| ② | `02_fenetres_hors_jeu.md` — focus/réduite marqués et exclus | à faire |
| ③ | `03_ventilation_reste.md` — rendu permanent, attente pont, hors _Process, CPU, tick client | à faire |
| ④ | `04_banc_cloture.md` — banc VM gels simulés, coût mesure rendu, §F5, clôture | à faire |

## Mesures
(à remplir)

## F5
(à remplir au ④)

## REPRISE
Sprint figé, rien d'implémenté. Lancer `/sprint-auto sprint_rapport_gels` (commence au ①).
