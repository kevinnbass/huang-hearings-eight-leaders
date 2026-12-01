import sys,re,html
from bs4 import BeautifulSoup
for p in sys.argv[1:]:
    s=BeautifulSoup(open(p,'rb').read(),'html.parser')
    for t in s(['script','style','nav','footer','header','noscript']): t.decompose()
    tx=re.sub(r'\n\s*\n+','\n',s.get_text('\n'))
    open(p.rsplit('.',1)[0]+'.txt','w').write(tx)
    print(p,len(tx))
