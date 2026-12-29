import json,sys,urllib.request,re
for c in sys.argv[1:]:
    r=urllib.request.Request(f"https://easyeda.com/api/products/{c}/components?version=6.4.19.5",headers={"User-Agent":"Mozilla/5.0"})
    d=json.load(urllib.request.urlopen(r,timeout=40))['result']
    json.dump(d,open(f'ds/{c}.ee.json','w'))
    p=d['packageDetail']['dataStr']; h=p['head']; x0,y0=float(h['x']),float(h['y'])
    print(c,d['title'],d['packageDetail']['title'])
    for s in p['shape']:
        t=s.split('~')
        if t[0]=='PAD': print('  pad',t[1],'num',t[8],'at %.2f %.2f size %.2f %.2f rot %s'%((float(t[2])-x0)*.254,-(float(t[3])-y0)*.254,float(t[4])*.254,float(t[5])*.254,t[11]))
