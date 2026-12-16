import sys,json,re
from pathlib import Path
n=Path(sys.argv[1])
r=Path('bench/raw/verification-20261216T075617Z-O2')
c=Path((r/'circuit').read_text())
p=Path((n/'proving').read_text())
doc=Path('docs/VERIFICATION_REPORT.md')
names=['root','nullifier','outCommitment1','outCommitment2','publicOut','recipient','poolContext']
def code(command,output):
 return '\n```text\n$ '+command+'\n'+output.strip()+'\n```\n'
def load(path):
 return json.loads(path.read_text())
def integration(log):
 lines=(n/log).read_text().strip().splitlines()
 raw=Path(lines[-1].split()[0])
 s=load(raw/'status.json')
 assert s['status']=='passed' and s['proving_run']==p.name
 assert all(s['checks'][m]=='passed' for m in ['diagnostic','groth16','plonk'])
 cases=[]
 for backend in ['groth16','plonk']:
  rows=[json.loads(l) for l in (raw/(backend+'.log')).read_text().splitlines() if l.startswith('{"backend"')]
  assert len(rows)==len({x['test'] for x in rows})==26
  assert all(x['backend']==backend and x['result']=='passed' for x in rows)
  cases.append(rows)
 assert [x['test'] for x in cases[0]]==[x['test'] for x in cases[1]]
 return raw,cases,code('make integration-test','\n'.join(lines))
def save(label,text):
 with (n/f'report-{label}.md').open('x') as f:f.write(text)
 doc.write_text(text)
 print('Updated',doc,label,flush=True)
if sys.argv[2]=='1':
 raw,cases,evidence=integration('baseline.log')
 v=(n/'comparison.txt').read_text().splitlines()
 assert len(v)==16 and all(' MATCH ' in x and len(set(x.split()[4:]))==1 for x in v)
 assert len({tuple(x.split()[:3]) for x in v})==16
 for d in (8,12,16,20):
  for m in ('transfer','withdrawal'):
   for b in ('groth16','plonk'):
    assert load(p/f'{d}-{b}-{m}-verify.json')['returncode']==0
    assert load(p/f'{d}-{b}-{m}-verify.log')['rejectedMutations']==names
 summary="""|Section|Items checked|PASS|FAIL|UNVERIFIED|
|---|---|---:|---:|---:|
|A|Named integration results|52|0|0|
|A|Three-flag public file comparisons|16|0|0|
|B|Recovered --O2 builds and digests|4|0|0|
"""
 findings="""## Findings

- **Low V01** The modified-proof case uses a generic call exception at test/integration.mjs:148–150,218. The logged rejection and rollback leave the selector unverified. [Documentation proposal](proposed-fixes/inventory.diff).
- **Info V02** The verification wrapper selected --O2. The default at scripts/circuit_stage.py:37 and SPEC.md:45 remains --O0. The difference is intentional for this run. No default change proposed.
- **Info V03** Only 8 and 20 had on-chain tests. The final-slot case uses LastSlotPool (test/integration.mjs:257–264 and test/contracts/IntegrationFixtures.sol:29–36). [Documentation proposal](proposed-fixes/inventory.diff).
"""
 (n/'summary-1').write_text(summary)
 (n/'findings-1').write_text(findings)
 body=(n/'report-recovery.md').read_text()
 body+=f"""
## A. Recovered integration and comparison

[New proof logs](../{p}/) · [Integration logs](../{raw}/) · [Comparison hashes](../{n}/comparison.txt) · [Recovery scripts](../{n}/)

The resumed run used the prior --O2 artifacts. The existing depth-8 keys and three complete proofs were reused and their public bindings rechecked. Only missing proofs and setups were generated. The development transcript matched its manifest SHA-256. Fixture seed stage-two, with native setup and proof randomness. The --O0 files came from the existing manifest. Seven --O1 public files were recovered and nine newly generated. All 16 three-way comparisons were byte-identical for the same inputs, four depths, both backends and both operations. No observed public-signal difference.
"""
 body+=code('python3 "$N/vectors.py" check "$R" "$N"',v[0]+'\n…\n'+v[-1])
 body+=evidence+code('grep "modified proof" '+str(raw)+'/groth16.log',next(l for l in (raw/'groth16.log').read_text().splitlines() if 'modified proof' in l))
 body+='\nFor each backend, 26 recorded successes, zero failures, zero skips. Of these, 23 ran on-chain at depth 8, two on-chain at 20 and one during proving at 8. The diagnostic is separate. The final-slot deposit has no proof. The matching hashes arise on independent deterministic local chains with matching transaction inputs. No signed envelope was captured independently.\n\n|Test|Depth|Scope|Groth16|PLONK|\n|---|---:|---|---|---|\n'
 for i,(x,y) in enumerate(zip(*cases)):
  body+=f"|{x['test']}|{8 if i<24 else 20}|{'proving' if i==17 else 'chain'}|{x['result']}|{y['result']}|\n"
 body+='\n## B. Recovered R1CS counts\n'+code('head -1 '+str(c)+'/compile-8.log',(c/'compile-8.log').read_text().splitlines()[0])
 body+='\n|Depth|Constraints|Wires|Public inputs|\n|---:|---:|---:|---:|\n'
 for d in (8,12,16,20):
  stats=load(c/f'build-{d}.json')['counts']
  body+=f"|{d}|{stats['Constraints']}|{stats['Wires']}|{stats['Public Inputs']}|\n"
 body+='\nR1CS counts and PLONK gate counts use different units. At depth 8 the setup logs show 46,790 PLONK constraints for --O2 and 10,094 for --O1. Neither count measures proving performance.\n'
 body+=code('grep "Plonk constraints" '+str(r)+'/compare.log '+(r/'proving').read_text()+'/8-plonk-setup.log','\n'.join(re.sub(r'\x1b\[[0-9;]*m','',next(l for l in file.read_text().splitlines() if 'Plonk constraints' in l)) for file in (r/'compare.log',Path((r/'proving').read_text())/'8-plonk-setup.log')))
 (n/'body-1').write_text(body)
 save(1,summary+'\n'+findings+'\n'+body)
if sys.argv[2]=='2':
 data=[json.loads(l) for l in (n/'bindings.log').read_text().splitlines() if l.startswith('{')]
 assert len(data)==16
 assert {(x['depth'],x['backend'],x['mode']) for x in data}=={(d,b,m) for d in [8,12,16,20] for b in ['groth16','plonk'] for m in ['transfer','withdrawal']}
 assert all(x['run']==p.name and x['verified'] and x['order']==x['rejectedMutations']==names for x in data)
 assert all(x['finiteIC']==7 for x in data if x['backend']=='groth16')
 table=(n/'summary-1').read_text()+"""|2|Nontrivial Groth16 public IC points, four keys|28|0|0|
|2|Original proofs, both operations and backends|16|0|0|
|2|One-word changes rejected, seven per proof|112|0|0|
"""
 text=(n/'body-1').read_text()+f"""
## Permanent binding checks

Makefile makes binding-test a prerequisite of integration-test. test/verification/bindings.mjs checks the SHA-256 of every verification key, fixture, signal file and proof it reads. test/proof-signals.mjs checks the public order, protocol, input count and Groth16 IC length. It requires normalized finite points for positions 1–7 and verifies the original before changing each word by one modulo the scalar field with the proof held fixed. The existing CLI uses this same function.

All four keys have eight IC entries including the constant. Both operations were checked on both backends at each depth. These are native verification checks, separate from on-chain settlement. The unchanged settlement recipe ran in item 1. The new prerequisite ran separately against that manifest. The dry run below checks the dependency order only. Invoking scripts/integration_stage.py directly bypasses the Make prerequisite.

[Full binding output](../{n}/bindings.log)
"""
 text+=code('make -n integration-test',(n/'make-plan.log').read_text())
 lines=(n/'bindings.log').read_text().splitlines()
 text+=code('make binding-test','\n'.join(lines[:2]+['…',lines[-1]]))
 text+=code('node test/proof-signals.mjs groth16 <fixture> <signals> <vkey> <proof>',(n/'cli.log').read_text())
 (n/'summary-2').write_text(table)
 (n/'body-2').write_text(text)
 save(2,table+'\n'+(n/'findings-1').read_text()+'\n'+text)
