import sys,json,urllib.request
def q(kw,n=25,page=1,**kwargs):
    b=dict(keyword=kw,currentPage=page,pageSize=n,searchSource="search",**kwargs)
    r=urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2",json.dumps(b).encode(),{"Content-Type":"application/json","User-Agent":"Mozilla/5.0"})
    d=json.load(urllib.request.urlopen(r,timeout=40))
    return d
if __name__=="__main__":
    for kw in sys.argv[1:]:
        print("##",kw)
        d=q(kw)
        try: L=d['data']['componentPageInfo']['list'] or []
        except Exception: print(str(d)[:500]); continue
        for c in L:
            pr=c.get('componentPrices') or []
            p=[(x['startNumber'],x['productPrice']) for x in pr][:3]
            print(c['componentCode'],c['componentModelEn'],c['componentBrandEn'],c['componentSpecificationEn'],c['stockCount'],(c["componentLibraryType"]+("*P" if c.get("preferredComponentFlag") else "")),p,(c.get('describe')or'')[:110],sep=' | ')
