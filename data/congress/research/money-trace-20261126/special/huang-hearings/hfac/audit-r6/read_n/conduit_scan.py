import csv,subprocess,sys,os,concurrent.futures as cf
M='/mnt/data/projects/anthropic/congress/research/money-trace-20261126'
O=os.path.dirname(os.path.abspath(__file__))+'/conduit'
files=['1909062','1953256','1949164','1955709','2034257','2034260','2034262','2034264','2034267','2034271','2033365','2038132','1945557','1942656','1965426','2002713','2026143','2038450']
idx={}
for r in csv.DictReader(open(M+'/fec-efile-bulk/index.tsv'),delimiter='\t'):
    if r['file_number'] in files and r['file_number'] not in idx: idx[r['file_number']]=r
pat='C00430991|C00833319|C00377143|C00632257|C00583161|C00583153'
def run(fn):
    out=f'{O}/{fn}.txt'
    if os.path.exists(out+'.done'): return fn,'skip'
    r=idx[fn]
    cmd=f"unzip -p {M}/fec-efile-bulk/{r['day']}.zip {r['member']} | LC_ALL=C grep -a -E '{pat}' > {out}.tmp"
    p=subprocess.run(['bash','-o','pipefail','-c',cmd])
    if p.returncode not in (0,1): return fn,f'rc{p.returncode}'
    os.replace(out+'.tmp',out); open(out+'.done','w').close(); return fn,'ok'
with cf.ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 6) as ex:
    for res in ex.map(run,files): print(*res,flush=True)
