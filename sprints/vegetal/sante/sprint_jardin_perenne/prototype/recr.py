import sys,pickle; from collections import Counter
S=sys.argv[1]
for r in ('on42','off42','on7','drain42'):
    d=pickle.load(open(f'{S}/out/{r}.pkl','rb')); l=Counter(x[1] for x in d['levees']); f=Counter(x[0] for x in d['fin'])
    print(r,'levées/vivants fin:',{e:(l[e],f[e]) for e in ('achillee','lavande','thym','violette','menthe','consoude','ortie','fraisier','framboisier','myrtille','armoise','lierre','trefle','pissenlit','plantain','fetuque','dactyle','minette','paturin','bambou','sphaigne')})
