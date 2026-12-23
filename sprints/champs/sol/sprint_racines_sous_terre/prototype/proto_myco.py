"""Prototype HORS DÉPÔT : réseau mycorhizien payé en sucres (G : non-hôtes, H : sol riche en P).
Le champ `myc` remplace `eco.mycelium` pour les seules lectures côté plante."""
import sys, statistics as st
from sim.engine import Engine
import sim.bilan as B
from sim.engine.croissance import CroissanceMixin as C
from plants.base.instance import PlantInstance
from plants.physiologie import parametres_bilan
from fields import GridField
from fields.ecofields.nutriments import equilibre_roche
from bancs.base import build_banc_tile
from plants.catalogue import PLANT_CATALOGUE as CAT
N={c.name:c for c in CAT.values()}
NON_HOTES={"Brassicaceae"}
GAIN,DECL,SPORE=0.10,0.03,0.01          # placeholders
PART=0.5                                # moitié de X = réseau, moitié = exsudats
MODE={"actif":True}
hote=lambda p: p.plant_class.family not in NON_HOTES
_g=PlantInstance.gene
PlantInstance.gene=lambda s,n: 0.0 if (n=="mycorhization" and MODE["actif"] and not hote(s)) else _g(s,n)
def roots(p,e): return [(r,c) for r,c in p.root_plots if 0<=r<e.rows and 0<=c<e.cols] or [p.position]
def regul(p,e):
    eq=equilibre_roche(e.soil_type)[1]; R=roots(p,e)
    x=sum(e.p.at_plot(*q) for q in R)/len(R)/eq
    return max(0.1,1-0.9*max(0,x-1)/1.0)  # plein jusqu'à l'équilibre, 10 % à 2 x l'équilibre
_pr=B.part_racinaire
def pr(plant,p):
    if not MODE["actif"]: return _pr(plant,p)
    base=B.K_EXSUD*p
    e=plant._e; R=roots(plant,e)
    m=sum(e._myc.at_plot(*q) for q in R)/len(R)
    plant._sucre = base*PART*_g(plant,"mycorhization")*regul(plant,e)*min(1,m/0.2) if hote(plant) else 0.0
    return base*(1-PART)+plant._sucre
B.part_racinaire=pr
_ph,_up,_ex,_av=C._update_physiology,C._apply_uptake,C._apply_exudates,C._avancer_stades
def swap(f):
    def g(self,tile,eco,*a,**k):
        if not MODE["actif"]: return f(self,tile,eco,*a,**k)
        for p in tile.plants: p._e=eco
        old=eco.mycelium; eco.mycelium=eco._myc
        try: return f(self,tile,eco,*a,**k)
        finally: eco.mycelium=old
    return g
C._apply_uptake=swap(_up); C._avancer_stades=swap(_av)
_ph2=swap(_ph)
def phys(self,tile,eco,*a,**k):
    r=_ph2(self,tile,eco,*a,**k)
    if MODE["actif"]:
        inp={}
        for p in tile.plants:
            if not p.is_alive or not hote(p): continue
            s=getattr(p,"_sucre",0)/(B.K_EXSUD*PART*parametres_bilan(p.plant_class)["photo_max"])
            for q in roots(p,eco): inp[q]=inp.get(q,0)+s
        for r_ in range(eco.rows):
            for c in range(eco.cols):
                m=eco._myc.at_plot(r_,c); s=min(1,inp.get((r_,c),0))
                hum=min(1,eco.humidite.at_plot(r_,c)/1.0)
                hasroot=any(True for _ in ()) 
                sp=SPORE if (r_,c) in inp else 0
                eco._myc.set(r_,c, m+GAIN*s*hum*(1-m)*(m+0.1)/1.1*2+sp*0.2-DECL*m*(1-s))
    return r
C._update_physiology=phys
def ex(self,tile,eco):   # le microbiome ne reçoit que la part exsudats (ramenée au régime d'avant)
    if not MODE["actif"]: return _ex(self,tile,eco)
    sv=[(p,p.part_racinaire) for p in tile.plants]
    for p,v in sv: p.part_racinaire=(v-getattr(p,"_sucre",0))/(1-PART)
    try: return _ex(self,tile,eco)
    finally:
        for p,v in sv: p.part_racinaire=v
C._apply_exudates=ex

def monde(pl, seed, myc0=0.3, p_ratio=None):
    """pl: {nom_tuile: fonction(annee)->liste d'espèces en damier}. Peuplement entretenu mars-juin."""
    tiles=[];ecos={}
    for i,nom in enumerate(pl):
        t,e=build_banc_tile(nom,"terre",6,6,i*400.0,0.0,humidite=1.5,fertilite=1.0,microbiome=0.3)
        e._myc=GridField(6,6,max_val=1.0); e._myc.fill(myc0)
        e.seed_bank.germination_candidates=lambda *a,**k:[]
        e.category_density=lambda *a:0.0
        tiles.append(t);ecos[t.tile_id]=e
    return Engine({"tiles":tiles,"eco":ecos,"seed":seed})
def run(pl,seed,ans,myc0=0.3,pr_=None,npk=False):
    en=monde(pl,seed,myc0); eqs=equilibre_roche("terre"); out={k:[] for k in pl}
    for w in range(52*ans):
        wiy,an=w%52+1,w//52
        for t in en.tiles:
            e=en._eco(t)
            sp=pl[t.tile_id](an)
            if wiy==1 or 1<wiy<14:
                if wiy==1: t.plants[:]=[p for p in t.plants if p.plant_class.name in sp]
                occ={p.position for p in t.plants if p.is_alive}
                k=0
                for r in range(0,6,2):
                    for c in range(0,6,2):
                        if sp and (r,c) not in occ: t.add_plant(N[sp[k%len(sp)]],r,c)
                        k+=1
            if npk: e.n.fill(eqs[0]);e.k.fill(eqs[2])
            if pr_ and t.tile_id in pr_: e.p.fill(pr_[t.tile_id]*eqs[1])
        en.tick_semaine()
        for t in en.tiles:
            e=en._eco(t); L=[p for p in t.plants if p.is_alive]
            out[t.tile_id].append(dict(wiy=wiy,an=an,n=len(L),
              m=sum(map(sum,e._myc.data))/36,
              net=st.mean([p.bilan_net for p in L]) if L else 0,
              suc=st.mean([getattr(p,"_sucre",0) for p in L]) if L else 0,
              vit=st.mean([p.vitalite for p in L]) if L else 0,
              pl=sum(p.size if hasattr(p,'size') else p.growth_factor for p in L)))
    return out
def moy(o,k,an,a=8,b=24): return st.mean(x[k] for x in o if x['an']==an and a<=x['wiy']<=b)
