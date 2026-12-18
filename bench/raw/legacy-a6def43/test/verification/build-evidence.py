import hashlib,json,os
from pathlib import Path
r=Path(os.environ['RAW'])
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for depth in [8,12,16,20]:
 rows=[]
 for i,base in enumerate([Path('.'),Path((r/'clean-path.log').read_text().strip())]):
  run=(r/f'rebuild-{i}.log').read_text().splitlines()[-1]
  s=json.loads((base/run/'status.json').read_text())
  assert s['status']=='passed',s
  d=base/'artifacts/build'/Path(run).name/str(depth)
  rows.append(tuple(digest(d/f) for f in ['main.r1cs','main_js/main.wasm']))
 assert rows[0]==rows[1]
 print('PASS',depth,'R1CS',rows[0][0],'WASM',rows[0][1])
d=Path('artifacts/build')/Path((r/'rebuild-0.log').read_text().splitlines()[-1]).name/'8'
m={name:int(wire) for _,wire,_,name in (l.split(',') for l in (d/'main.sym').read_text().splitlines())}
rows=json.loads((d/'constraints.json').read_text())['constraints']
for name in ['root','nullifier','outCommitment1','outCommitment2','publicOut','recipient','poolContext']:
 wire=str(m['main.'+name]);indices=[i for i,row in enumerate(rows) if any(wire in lc for lc in row)]
 assert indices
 print('PUBLIC',name,'wire',wire,'constraint rows (zero-based)',indices)
 if name in ['recipient','poolContext']:
  sq=str(m['main.recipientSquare' if name=='recipient' else 'main.contextSquare']); hits=[i for i,(a,b,c) in enumerate(rows) if wire in a and wire in b and sq in c]
  assert hits
  print('PASS square',name,hits)
