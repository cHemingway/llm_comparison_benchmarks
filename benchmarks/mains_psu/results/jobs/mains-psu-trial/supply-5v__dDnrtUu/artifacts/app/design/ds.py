import sys,re,json,urllib.request,subprocess
H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
for c in sys.argv[1:]:
    try:
        r=json.loads(g(f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={c}"))['result']
        json.dump(r,open(f"ds/{c}.json","w"))
        print(c,r['productModel'],r['pdfUrl'],r['stockNumber'],[(p['ladder'],p['usdPrice']) for p in r['productPriceList']][:4])
        d=g(r['pdfUrl'])
        if d[:4]!=b'%PDF':
            m=re.search(rb'https?://[^"\']+?\.pdf[^"\']*',d); print('html',m and m.group(0))
            m=re.findall(rb'(?:src|href|url)[=:]\s*"([^"]+pdf[^"]*)"',d); print(m[:5])
        else:
            open(f"ds/{c}.pdf","wb").write(d); subprocess.run(["pdftotext","-layout",f"ds/{c}.pdf"]); print(' ok',len(d))
    except Exception as e: print(c,'ERR',e)
