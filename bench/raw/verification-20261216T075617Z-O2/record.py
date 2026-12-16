from pathlib import Path
import json,sys,re,hashlib
r=Path(__file__).resolve().parent
doc=Path('docs/VERIFICATION_REPORT.md')
def load(path):
 return json.loads(path.read_text())
def cmd(command,out):
 return '\n\n```text\n$ '+command+'\n'+out.strip()+'\n```\n'
def inventory(log):
 run=Path((r/log).read_text().strip().splitlines()[-1].split()[0])
 assert load(run/'status.json')['status']=='passed'
 rows=[]
 for backend in ['groth16','plonk']:
  checks=[json.loads(l) for l in (run/(backend+'.log')).read_text().splitlines() if l.startswith('{"backend":')]
  assert len(checks)==len(set(c['test'] for c in checks))==26
  assert all(c['result']=='passed' for c in checks)
  rows.append(checks)
 assert [x['test'] for x in rows[0]]==[x['test'] for x in rows[1]]
 return run,rows
def save(body,stage):
 (r/f'report-{stage}.md').write_text(body)
 doc.write_text(body)
 print('Recorded',stage,doc,flush=True)
if __name__=='__main__':
 assert (r/'step1.exit').read_text().strip()=='0'
 assert (r/'compare.exit').read_text().strip()=='0'
 run,rows=inventory('baseline.log')
 circuit=Path((r/'circuit').read_text())
 proving=Path((r/'proving').read_text())
 vectors=(r/'comparison.txt').read_text().strip().splitlines()
 assert len(vectors)==16 and all(' MATCH ' in x for x in vectors)
 old=Path('docs/VERIFICATION_REPORT_O0.md')
 if not old.exists():old.write_bytes(doc.read_bytes())
 report=f"""|Section|Items checked|PASS|FAIL|UNVERIFIED|
|---|---|---:|---:|---:|
|1 • A|Integration checks, 26 per backend|52|0|0|
|1 • A|Public vectors across three flags|16|0|0|

## Findings

- **Low V01** The generic modified-proof test in test/integration.mjs:218 accepts a call exception without matching an error selector at lines 148–150. The success below establishes rejection and rollback only. [Documentation proposal](proposed-fixes/inventory.diff).
- **Info V02** At b93b589, scripts/circuit_stage.py:37 and SPEC.md:45 specify --O0. This run selected --O2 in the verification wrapper only. Running make circuit-test alone still selects --O0. See [rebuild.py](../{r.relative_to(Path.cwd())}/rebuild.py) and the compiler output below. The verification override is intentional.
- **Info V03** Only depths 8 and 20 have on-chain suites (test/integration.mjs:190,257,262). The final-slot check uses the harness at test/contracts/IntegrationFixtures.sol:29–36. [Documentation proposal](proposed-fixes/inventory.diff).

## A. Rebuild and comparison

This update covers the requested verification items. The [previous report](VERIFICATION_REPORT_O0.md) retains prior measurements and limits. [New raw evidence](../{r.relative_to(Path.cwd())}/) includes run scripts, logs, report snapshots and the public files. Circom 2.2.2, snarkjs 0.7.5 and Node 22.22.2. Git start revision b93b589. Fixture seed stage-two. Transfer and withdrawal use the same fixture bytes across optimization flags. Setup and proof randomness are native to snarkjs.

The tmux rebuild called the repository circuit stage with the flag overridden in memory. It used the checked SHA-256 of the existing power-17 development transcript and fresh keys for --O2. The separate --O1 comparison generated fresh keys and proofs. --O0 files came from the existing manifest and were checked against its hashes. No change to main. This is local development evidence.

[Compiler logs](../{circuit}/) · [Proving logs](../{proving}/) · [Baseline logs](../{run}/)

"""
 report+=cmd('make integration-test',(r/'baseline.log').read_text())
 report+=cmd('grep "modified proof" '+str(run)+'/groth16.log',next(l for l in (run/'groth16.log').read_text().splitlines() if 'modified proof' in l))
 report+=cmd('head -n1 '+str(circuit)+'/compile-8.log',(circuit/'compile-8.log').read_text().splitlines()[0])
 report+='\n|Depth|Constraints|Wires|Public inputs|\n|---:|---:|---:|---:|\n'
 for d in (8,12,16,20):
  c=load(circuit/f'build-{d}.json')['counts']
  report+=f"|{d}|{c['Constraints']}|{c['Wires']}|{c['Public Inputs']}|\n"
 report+='\nBoth backends logged 26 successes, zero failures and zero skips each. Of those checks, 23 are on-chain at depth 8, one stops at proving and two are on-chain at depth 20. The diagnostic is separate.\n\n|Test|Depth|Scope|Groth16|PLONK|\n|---|---:|---|---|---|\n'
 for i,(x,y) in enumerate(zip(*rows)):
  report+=f"|{x['test']}|{8 if i<24 else 20}|{'proving' if i==17 else 'chain'}|{x['result']}|{y['result']}|\n"
 report+='\nAll 16 comparisons were byte-identical across --O0, --O1 and --O2. Each comparison covered seven public signals. The three SHA-256 columns in [comparison.txt](../'+str(r.relative_to(Path.cwd()))+'/comparison.txt) follow that flag order.'
 report+=cmd('python3 "$R/compare.py" check',vectors[0]+'\n…\n'+vectors[-1])
 save(report,1)

