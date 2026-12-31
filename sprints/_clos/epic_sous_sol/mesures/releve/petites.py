# Pourquoi thym, lavande, menthe, fraisier, violette, myrtille disparaissent : bilan par saison (hors dépôt)
import re; src=open(__file__.replace('petites','rossolis')).read()
src=src.replace("t=next(t for t in g[\"tiles\"] if t.tile_id==\"NE\"); f=[p for p in t.plants if _cle(p) in('drosera','sphaigne')]",
 "f=[p for t in g['tiles'] for p in t.plants if _cle(p) in('thym','lavande','menthe','fraisier','violette','myrtille','framboisier','lierre')]; tu={id(p):t.tile_id for t in g['tiles'] for p in t.plants}")
src=src.replace("p not in t.plants and id(p) not in mort","not p.is_alive and id(p) not in mort")
src=src.replace("print(_cle(p),p.position,","print(_cle(p),tu[id(p)],p.position,")
if 'nv' in __import__('sys').argv:
    src=src.replace("s=SimServer();","""import sim.monde_complet as MC
NV=dict(violette=("N",6,1),menthe=("N",8,15),consoude=("N",3,3),framboisier=("N",1,13),myrtille=("SO",7,0),thym=("S",10,13))
MC.PLACEMENTS=[(x[0],)+NV.get(x[0],tuple(x[1:])) for x in MC.PLACEMENTS]
s=SimServer();""",1)
exec(compile(src,'petites','exec'))
