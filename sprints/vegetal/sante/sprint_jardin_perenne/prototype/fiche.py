import sys; sys.path.insert(0,'.')
from plants import PLANT_CATALOGUE, PERENNIAL_CATALOGUE
for e,c in {**PLANT_CATALOGUE,**PERENNIAL_CATALOGUE}.items():
    if c.life_cycle in('annual','biennial'): continue
    print(e, 'L',c.longevity(),'|', ' '.join(f"{k}={getattr(c,k)}" for k in ('archetype','clonal_mode','self_seeding','reseeds','reseed_rate','maturity_years','zoochore','dispersion','seed_weeds','ferale') if hasattr(c,k)))
