import os,re,json
from pathlib import Path
r=Path(os.environ['R'])
reasons={'use-natspec':'Informational | Missing or incomplete interface documentation.','one-contract-per-file':'Informational | The related verifier interfaces and adapters share one source file.','immutable-vars-naming':'Informational | Identifier style only.','const-name-snakecase':'Informational | Identifier style only.','func-visibility':'False positive | Solidity 0.8.28 constructors omit visibility.','gas-strict-inequalities':'Informational | These comparisons express inclusive field boundaries.','gas-indexed-events':'Informational | Topic selection is an event API choice.','gas-increment-by-one':'Informational | Increment style suggestion only.'}
rows=[]
for line in (r/'lint').read_text().splitlines():
 if line.startswith('contracts/'): file=line
 if ' warning ' in line:
  parts=line.split()
  rows.append(f'|{file}:{parts[0]}|{" ".join(parts[2:-1])}|{parts[-1]}|{reasons[parts[-1]]}|')
assert len(rows)==149
(r/'triage.md').write_text('|Location|Message|Rule|Classification|Reason|\n|---|---|---|---|---|\n'+'\n'.join(rows)+'\n')
for d in [8,12,16,20]:
 builds=[json.loads((r/f'build{i}/build-{d}.json').read_text()) for i in (1,2)]
 assert builds[0]==builds[1]
 print(d,builds[0]['counts']['Constraints'],*(builds[0]['sha256']['main.'+k] for k in ['r1cs','wasm']),'MATCH')
 p=Path((r/f'build1/compile-{d}.log').read_text().split()[1]).parent
 cs=json.loads((p/'constraints.json').read_text())['constraints']
 for i in range(1,8):
  rows=[j for j,c in enumerate(cs) if any(str(i) in side for side in c)]
  assert rows
  print('wire',i,'rows',rows)
 for wire,name in [('6','recipientSquare'),('7','contextSquare')]:
  out=next(x.split(',')[1] for x in (p/'main.sym').read_text().splitlines() if x.endswith('.'+name))
  print(name,[(j,c) for j,c in enumerate(cs) if wire in c[0] and wire in c[1] and out in c[2]])
