"""Paie selon le besoin (1 sous BAS, 10 % au-dessus de HAUT, en fraction de l'équilibre) + échange renforcé.
Usage : essai_paie_selon_besoin.py planche|full graine ancien|excedent|besoin"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import proto_myco as M
from proto_myco import *
import sim.nutrition_plante as NP, fields.ecofields.uptake as UP
import sim.engine.croissance as CR
quoi,s,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3]
BAS,HAUT=0.3,0.6
def besoin(p,e):
    eq=equilibre_roche(e.soil_type)[1]; R=roots(p,e)
    x=sum(e.p.at_plot(*q) for q in R)/len(R)/eq
    return max(0.1,1-0.9*max(0,x-BAS)/(HAUT-BAS))
if mode=="ancien": MODE["actif"]=False
else: NP.MYCO_P_BONUS=UP.MYCO_P_BONUS=1.5
if mode=="besoin": M.regul=besoin
if quoi=="planche":
    f=lambda a:(lambda an:[a]); pr_={k:k_ for k,k_ in (("0.2",.2),("0.45",.45),("0.6",.6),("1",1.),("2",2.))}
    for sp in ("Plantain lancéolé","Haricot","Trèfle"):
        a=run({k:f(sp) for k in pr_},s,1,myc0=.4,pr_=pr_,npk=True); z=run({k:f(sp) for k in pr_},s,1,myc0=0.,pr_=pr_,npk=True)
        print(sp[:8],s,mode,"écart % avec/sans réseau de départ",{k:(round(100*(moy(a[k],'net',0,8,30)/moy(z[k],'net',0,8,30)-1),1),"rés",round(a[k][51]['m'],2)) for k in pr_})
else:
    import time
    from collections import Counter
    from tools.profile_monde import _build_engine_full
    if hasattr(CR,"pression_parasite"):      # le parasite garde l'ancien champ, pas le réseau mycorhizien
        _pp=CR.pression_parasite
        def pp(plant,eco,*a):
            if not hasattr(eco,"_vieux"): return _pp(plant,eco,*a)
            c=eco.mycelium; eco.mycelium=eco._vieux
            try: return _pp(plant,eco,*a)
            finally: eco.mycelium=c
        CR.pression_parasite=pp
    en=_build_engine_full(s)
    for t in en.tiles:
        e=en._eco(t); e._vieux=e.mycelium; e._myc=GridField(e.rows,e.cols,max_val=1.0); e._myc.fill(.1)
    t0=time.process_time()
    for w in range(104):
        en.tick_semaine()
        if w+1 in (52,78,104):
            L=[(p,en._eco(t)) for t in en.tiles for p in t.plants if p.is_alive]
            champ="_myc" if MODE["actif"] else "mycelium"
            lim=Counter(NP.nutrition_plante(p,e)[1] for p,e in L)
            sous=[sum(getattr(e,champ).at_plot(*q) for q in roots(p,e))/len(roots(p,e)) for p,e in L]
            print("FULL",s,mode,"sem",w+1,"n",len(L),"espèces",len({p.plant_class.name for p,_ in L}),"vit",round(st.mean(p.vitalite for p,_ in L),3),"limité P",round(lim["P"]/len(L),2),"N",round(lim["N"]/len(L),2),"réseau sous racines",round(st.mean(sous),3),flush=True)
    print("CPU",round(time.process_time()-t0,1))
