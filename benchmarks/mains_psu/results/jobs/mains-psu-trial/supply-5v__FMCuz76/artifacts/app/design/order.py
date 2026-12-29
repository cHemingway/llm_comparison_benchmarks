import csv,collections
r=collections.defaultdict(list)
for p in csv.DictReader(open('../output/bom.csv')):r[(p['value'],p['footprint'],p['lcsc'],p['mpn'])].append(p['ref'])
with open('jlc_bom.csv','w') as f:
 w=csv.writer(f);w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
 for (v,fp,c,m),refs in r.items():w.writerow([m,','.join(refs),fp,c])
print(len(r),'order lines')
