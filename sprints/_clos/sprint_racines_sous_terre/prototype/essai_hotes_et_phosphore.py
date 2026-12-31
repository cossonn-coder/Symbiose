import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from proto_myco import *
quoi,s=sys.argv[1],int(sys.argv[2])
f=lambda *s:(lambda an:list(s))
if quoi=="G":
    pl={"nu":f(),"moutarde":f("Moutarde"),"bourse":f("Bourse-à-pasteur"),"ble":f("Blé"),"trefle":f("Trèfle"),"mout+trefle":f("Moutarde","Trèfle")}
    o=run(pl,s,2)
    print("G",s,{k:(round(v[51]['m'],2),round(v[103]['m'],2),"n",v[15]['n']) for k,v in o.items()})
else:
    pr_={"p0.2":.2,"p0.5":.5,"p1":1.,"p1.5":1.5,"p2":2.}
    pl={k:f(quoi) for k in pr_}
    o=run(pl,s,2,pr_=pr_,npk=True)
    MODE["actif"]=False; z=run(pl,s,2,pr_=pr_,npk=True)
    for k,v in o.items():
        print(quoi[:9],s,k,"réseau",round(v[103]['m'],2),"paie",round(moy(v,'suc',1),3),"net",round(moy(v,'net',1),3),"net_avant",round(moy(z[k],'net',1),3),"n",round(moy(v,'n',1),1),round(moy(z[k],'n',1),1))
