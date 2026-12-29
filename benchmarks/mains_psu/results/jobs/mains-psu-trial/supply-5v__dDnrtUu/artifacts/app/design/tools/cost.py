import sys,csv,time,json; sys.path.insert(0,'/app/design'); from jlc import q
B=list(csv.DictReader(open('/app/output/bom.csv'))); U={}
for r in B: U.setdefault(r['lcsc'],[]).append(r['ref'])
tot=0; ext=0
for c,refs in U.items():
    x=next(i for i in q(c)['data']['componentPageInfo']['list'] if i['componentCode']==c); need=50*len(refs); p=[y['productPrice'] for y in x['componentPrices'] if y['startNumber']<=need][-1]
    e=x['componentLibraryType']!='base' and not x.get('preferredComponentFlag'); ext+=e; tot+=p*len(refs); print(c,x['componentModelEn'],refs,x['componentLibraryType'],'stock',x['stockCount'],'$%.4f'%p,flush=True); time.sleep(2)
print('parts/supply $%.3f'%tot,'extended',ext)
