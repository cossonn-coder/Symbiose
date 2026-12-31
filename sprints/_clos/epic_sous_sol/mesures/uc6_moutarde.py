"""UC-6 : un an de moutarde ou de blé, puis du plantain. Réutilise le prototype du sprint racines (monkeypatch, HORS moteur).
Échange renforcé (1,5) + paie selon le besoin. N et K tenus, P tenu à `pv` fois l'équilibre. Usage, depuis data/code : uc6_moutarde.py <graine>"""
import sys, os
sys.path.insert(0, "."); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../sprint_racines_sous_terre/prototype"))
sys.argv = [sys.argv[0], sys.argv[1]]
import proto_myco as M
from proto_myco import *
import sim.nutrition_plante as NP, fields.ecofields.uptake as UP
NP.MYCO_P_BONUS = UP.MYCO_P_BONUS = 1.5
def besoin(p, e):
    eq = equilibre_roche(e.soil_type)[1]; R = roots(p, e)
    x = sum(e.p.at_plot(*q) for q in R) / len(R) / eq
    return max(0.1, 1 - 0.9 * max(0, x - 0.3) / 0.3)
M.regul = besoin
s = int(sys.argv[1]); suite = lambda a: (lambda an: [a] if an == 0 else ["Plantain lancéolé"])
pl = {"ble": suite("Blé"), "moutarde": suite("Moutarde")}
for pv in (0.2, 0.45):
    o = run(pl, s, 2, pr_={k: pv for k in pl}, npk=True)
    f = lambda k, champ, a, b: moy(o[k], champ, 1, a, b)
    print(f"graine {s} P {pv} | réseau au 1er printemps : blé {o['ble'][52+3]['m']:.2f}, moutarde {o['moutarde'][52+3]['m']:.2f}"
          f" | fin d'an 2 : {o['ble'][103]['m']:.2f} / {o['moutarde'][103]['m']:.2f}"
          f" | plantain, bilan net semaines 4-13 : écart {100*(f('moutarde','net',4,13)/f('ble','net',4,13)-1):+.0f} %, semaines 14-26 : {100*(f('moutarde','net',14,26)/f('ble','net',14,26)-1):+.0f} %"
          f" | taille en semaine 13 : {100*(o['moutarde'][52+12]['pl']/max(1e-9,o['ble'][52+12]['pl'])-1):+.0f} %", flush=True)
