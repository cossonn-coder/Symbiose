import pickle,sys
D=sys.path[0]
W0=lambda w:(w-1)%52
ETE=range(18,40)
for g in(42,7,2026):
  for v in'AB':
    nom,out,d=pickle.load(open(f'{D}/m_{g}_{v}.pkl','rb'))
    last={};res={'NE':[0,0,0],'x':[0,0,0]};mareweeks=0;lib=0
    for w,sem in out:
      wm=False
      for t,(l,m,q,li) in sem.items():
        k='NE' if t=='NE' else 'x'
        for r in range(len(l)):
          for c in range(len(l[0])):
            if l[r][c]>.1: last[t,r,c]=w
            if q[r][c]:
              a=w-last.get((t,r,c),-99); res[k][0 if a==0 else 1 if a<=3 else 2]+=1
              if k=='NE': wm=True
            if li[r][c] and k=='NE': lib+=1
      mareweeks+=wm
    print(g,v,'moustique parcelle×sem [eau, <=3 sem après, >3]: mare',res['NE'],'ailleurs',res['x'],'| semaines avec moust. à la mare',mareweeks,'libellule',lib,'droz',sum(x[2]=='Rossolis' for x in d))
  nom,out,d=pickle.load(open(f'{D}/m_{g}_A.pkl','rb'))
  R,C=len(out[0][1]['NE'][0]),len(out[0][1]['NE'][0][0])
  mare0={(r,c) for r in range(R) for c in range(C) if out[0][1]['NE'][1][r][c]>.5}
  # eau été mare
  print('  mare: lame>0.1 part des parcelles par sem de l’an 2, sem 14..44:',[round(sum(s['NE'][0][r][c]>.1 for r,c in mare0)/len(mare0),1) for w,s in out if 53+13<=w<53+44])
  # sem en eau par an hors mare
  import collections
  h=collections.Counter()
  for t in out[0][1]:
    for r in range(R):
      for c in range(C):
        if t=='NE': continue
        n=sum(s[t][0][r][c]>.1 for w,s in out if 53<=w<105)
        h['0' if n==0 else '1-12' if n<13 else '13-20' if n<21 else '21-26' if n<27 else '27+']+=1
  print('  parcelles hors NE selon sem en eau an2',dict(h),'mare', sorted(sum(s['NE'][0][r][c]>.1 for w,s in out if 53<=w<105) for r,c in mare0))
  for up,dn in((.05,.05),(.03,.05),(.02,.05),(.03,.1),(.05,.15),(.02,.02),(.015,.03)):
    mem={};ex=0;exs=0;mn=9;ete=0
    # deux cycles rejoués 5 fois (an 2) = 10 ans
    seq=[s for w,s in out]+[s for w,s in out if w>=53]*8
    for i,s in enumerate(seq):
      an_dernier=i>=len(seq)-52
      wk=(i+13)%52 if i<104 else None
      for t in s:
        for r in range(R):
          for c in range(C):
            m=mem.get((t,r,c),.85 if t=='NE' and (r,c) in mare0 else 0.)
            eau=s[t][0][r][c]>.1
            m+=( (1-m)*up if eau else -m*dn); mem[t,r,c]=m
            if an_dernier:
              if t=='NE' and (r,c) in mare0: mn=min(mn,m)
              elif t!='NE' and m>.3:
                 exs+=1; ete+= not eau
    print('   ',up,dn,'dixième an hors NE: tourbe parcelle×sem',exs,'dont sans eau',ete,'| mare min',round(mn,2))
