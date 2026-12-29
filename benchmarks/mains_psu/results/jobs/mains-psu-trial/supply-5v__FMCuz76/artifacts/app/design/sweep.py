import subprocess,re,concurrent.futures,itertools,os,csv
def test(p):
 esr,c,l,case=p
 s=open('surge.cir').read().replace('el 3\n',f'el {esr}\n').replace('0 35n',f'0 {c}n').replace('0 70n',f'0 {c*2}n').replace('bus 1m',f'bus {l}m')
 if case=='step':s=s.replace('358','0').replace('1000*1.037*(exp(-time/68.22u)-exp(-time/.405u))','358*(1-exp(-time/.1u))').replace('500u','5m').replace('.02u','.25u')
 a=subprocess.run(['ngspice','-b'],input=s,text=True,capture_output=True)
 return [*p,*[round(float(x),4) for x in re.findall(r'^(?:maxel|maxraw|maxbus|maxac|maxrf|e1|e2)\s+=\s+(\S+)',a.stdout,re.M)]]
with concurrent.futures.ThreadPoolExecutor(6) as ex:
 rows=list(ex.map(test,itertools.product([.1,3,6,10,20,30],[20,50,110],[.05,1.2],['pulse','step'])))
with open('sweep.csv','w') as f:
 w=csv.writer(f);w.writerow('ESR,CnF,LmH,case,EL,RAW,BUS,AC,I,E1,E2'.split(','));w.writerows(rows)
for i in [.1,3,6,10,20,30]:
 for c in ['pulse','step']:print(i,c,[max(q) for q in list(zip(*[p for p in rows if p[0]==i and p[3]==c]))[4:]])
