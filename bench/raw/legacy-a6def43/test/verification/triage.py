import os,re,json,csv
from pathlib import Path
r=Path(os.environ['RAW'])
solhint={'one-contract-per-file':('Info','Colocating the interfaces and the two adapters is an organizational choice.'),'const-name-snakecase':('Info','Changing identifier style does not change the executed constraints or settlement checks.'),'func-visibility':('False positive','The indicated declaration is a constructor under Solidity 0.8.28.'),'gas-increment-by-one':('Info','The postincrement returns the old value used as the insertion index.'),'gas-indexed-events':('Info','Index selection is part of the public event ABI; Solidity also limits indexed topics.'),'gas-strict-inequalities':('Info','The comparisons encode inclusive field/range boundaries; preserve the exact accepted set.'),'immutable-vars-naming':('Info','Naming convention only.'),'use-natspec':('Info','Missing or incomplete descriptive tags affect documentation, not runtime validation.')}
sl={'arbitrary-send-eth':('False positive','A payout requires a verified statement bound to the recipient. State effects precede the guarded call.'),'uninitialized-local':('False positive','The specified empty leaf is zero and Solidity defaults the scalar to zero; checked against the empty-tree model.'),'dead-code':('False positive','The standalone abstract tree has no caller; ShieldedPool calls these internal functions.'),'missing-zero-check':('False positive','Line 68 enforces amount == 0 iff recipient == 0 before the conversion and payout.'),'calls-loop':('Info','The bounded supported depth controls calls to the immutable hash implementation; correctness trusts the deployed hasher.'),'low-level-calls':('Info','The payable recipient can be a contract. The guarded call checks its success and rolls back on failure.')}
records=[]
for line in (r/'solhint.log').read_text().splitlines():
 if line.startswith('contracts/'):f=line
 m=re.match(r'\s*(\d+):(\d+)\s+warning\s+(.+?)\s+(\S+)\s*$',line)
 if m:
  l,col,msg,key=m.groups();records.append(('Solhint',f,l,key,msg,*solhint[key]))
for p in sorted(r.glob('slither-*.json')):
 for d in json.loads(p.read_text())['results'].get('detectors',[]):
  records.append(('Slither',p.stem,'see description',d['check'],' '.join(d['description'].split()),*sl[d['check']]))
for x in json.loads((r/'circomspect-project.sarif').read_text())['runs'][0]['results']:
 line=x['locations'][0]['physicalLocation']['region']['startLine'];rule=x['ruleId']
 if rule=='CS0017':ans=('Info','Deliberate public binding wire with no downstream use. Real fixed-proof mutation checks cover recipient/context under O0.')
 elif line in (25,29,36,80):ans=('False positive','The generated circuit uses fixed dimensions 8/12/16/20 and bounded compile-time loop indices.')
 elif line in (30,32,34,35):ans=('False positive','The boolean polynomial and conditional child swap are intentionally over the scalar field.')
 elif line==105:ans=('False positive','All four values are 64-bit. The maximum integer sum of three outputs is below the modulus.')
 else:ans=('Info','The square is a field operation whose modular semantics are intended.')
 records.append(('Circomspect','circuits/transact.circom',line,rule,x['message']['text'],*ans))
with (r/'static-triage.tsv').open('w') as fp:
 w=csv.writer(fp,delimiter='\t');w.writerow(['tool','source','line','rule','finding','classification','reason']);w.writerows(records)
from collections import Counter
print(Counter(a[0] for a in records),Counter(a[-2] for a in records))
