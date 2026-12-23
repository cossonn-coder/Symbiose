import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from proto_myco import *
s=int(sys.argv[1]); R=lambda a:(lambda an:[a] if an==0 else ["Haricot"])
pl={"ble>har":R("Blé"),"mout>har":R("Moutarde"),"nu>har":(lambda an:[] if an==0 else ["Haricot"])}
for lib,pv in (("P pauvre",.2),("P normal",1.)):
    o=run(pl,s,2,pr_={k:pv for k in pl},npk=True)
    print("ROT",s,lib,{k:("m printemps",round(v[59]['m'],2),"net",round(moy(v,'net',1),3),"vit",round(moy(v,'vit',1),2),"n",round(moy(v,'n',1),1)) for k,v in o.items()})
