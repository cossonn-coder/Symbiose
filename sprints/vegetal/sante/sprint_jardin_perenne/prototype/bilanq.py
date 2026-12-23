import sys,pickle; from collections import Counter
S=sys.argv[1]; E='achillee thym lavande menthe consoude fraisier ortie myrtille framboisier violette lierre jasmin armoise sphaigne drosera bambou'.split()
D={r:pickle.load(open(f'{S}/out/{r}.pkl','rb')) for r in ('ref42b','q42','q7','q2026')}
print('vivants à 10 ans (levées)',*D)
for e in E: print(f'{e:12}',*[f"{sum(x[0]==e for x in d['fin'])}({sum(x[1]==e for x in d['levees'])})" for d in D.values()])
for r,d in D.items():
    n=[sum(t[k][5] for t in d['tuiles'].values()) for k in range(51,511,52)]
    print(r,'plantes/an',n,'espèces fin',len({x[0] for x in d['fin']}),'top',Counter(x[0] for x in d['fin']).most_common(4))
