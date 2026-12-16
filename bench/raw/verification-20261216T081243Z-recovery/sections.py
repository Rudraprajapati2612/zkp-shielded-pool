from pathlib import Path
import sys,json,re,subprocess
n=Path(sys.argv[1])
stage=int(sys.argv[2])
summary=(n/f'summary-{stage-1}').read_text()
body=(n/f'body-{stage-1}').read_text()
findings=(n/'findings-1').read_text()
def block(cmd,s):
 return '\n```text\n$ '+cmd+'\n'+s.strip()+'\n```\n'
if stage==3:
 log=(n/'lint.log').read_text()
 rows=[]
 reasons={'use-natspec':'Informational|Incomplete interface documentation.','one-contract-per-file':'Informational|Related verifier interfaces and adapters are grouped together.','immutable-vars-naming':'Informational|Naming convention only.','const-name-snakecase':'Informational|Naming convention only.','func-visibility':'False positive|Solidity 0.8.28 constructor visibility is implicit.','gas-strict-inequalities':'Informational|Inclusive comparison expresses the field boundary.','gas-indexed-events':'Informational|Topic selection is part of the event API.','gas-increment-by-one':'Informational|Increment syntax recommendation only.'}
 for line in log.splitlines():
  if line.startswith('contracts/'):file=line
  if re.search(r'\d+:\d+\s+(warning|error)\s+',line):
   loc,severity,*msg,rule=line.split()
   if rule=='func-visibility':assert 'constructor(' in Path(file).read_text().splitlines()[int(loc.split(':')[0])-1]
   rows.append(f"|{file}:{loc}|{rule}|{' '.join(msg)}|{reasons[rule]}|")
 result=next(line for line in log.splitlines() if 'problems (' in line)
 assert f'{len(rows)} problems (0 errors' in result and len(rows)>0
 fp=sum('False positive' in row for row in rows)
 with (n/'triage.md').open('x') as f:
  f.write('|Location|Rule|Message|Classification|Reason|\n|---|---|---|---|---|\n'+'\n'.join(rows)+'\n')
 summary+='|C|Solhint and three excluded analysis categories|1|0|3|\n'
 body+=f"""
## C. Defensive checks

[Individual triage](../{n}/triage.md) covers every Solhint 6.2.5 message. {len(rows)-fp} informational, {fp} constructor visibility false positives and zero identified implementation defects from this lint run. This row counts delivery of the lint result and triage. It does not imply warning-free code.

Slither, Circomspect and underconstraint solvers remain UNVERIFIED under the defensive existing-test scope. No vulnerability discovery run or installation attempt was made for them. There is no installation error to report. The prior line coverage is historical only.
"""
 body+=block('.tools/verification-lint/node_modules/.bin/solhint "contracts/**/*.sol"',result)
elif stage==4:
 data={}
 for depth in [8,12,16,20]:
  lines=(n/f'cases-{depth}.log').read_text().splitlines()
  records=[json.loads(l) for l in lines if l.startswith('{"depth"')]
  assert len(records)==22 and all(x['depth']==depth and x['result']=='pass' for x in records)
  data[depth]=[x['test'] for x in records]
  assert data[8]==data[depth]
 zero=(n/'zero.log').read_text()
 assert 'witness check true' in zero
 summary+='|D|Existing circuit assertions, zero fixture, remaining case matrix|89|0|1|\n'
 body+=f"""
## D. Existing --O2 witness cases

The existing test/transact.mjs suite ran against separate copies of digest-checked artifacts. Each depth yielded the same 22 case names. Fixture seed stage-two. [Depth 8](../{n}/cases-8.log) · [12](../{n}/cases-12.log) · [16](../{n}/cases-16.log) · [20](../{n}/cases-20.log).

Positive fixtures check the witness and public order. The fixed-wire changes require R1CS rejection with the internal wires held fixed. The negative group in test/transact.mjs:68–89 expects a witness assertion or constraint error. The noncanonical encoding case tests a JavaScript guard. The depth-8 all-zero transfer uses seed zero-01 and a populated tree. A zero amount does not demonstrate an empty leaf preimage.
"""
 body+=block('node --experimental-strip-types test/transact.mjs "$D" 8','\n'.join(l for l in (n/'cases-8.log').read_text().splitlines() if l.startswith('{"depth"')))
 body+=block('node --experimental-strip-types test/verification/zero.mjs "$D"',zero)
 body+="""
The existing nonbit index case uses 2. The wrong sibling is at level zero. The suite checks 2^64 input overflow, field-balanced wrap cases for both private outputs and the public payout, an incorrect key, root and nullifier, and a one-unit imbalance. UNVERIFIED beyond those cases are alternate invalid indices, different paths and root sources, domain and rho variations, the rest of the value-boundary matrix, empty-leaf satisfiability and griefing behavior. A second input in one proof is inapplicable to the single-input relation.
"""
elif stage==5:
 summary+='|G|Requested mutation runs|0|0|21|\n'
 previous=(n/'previous.md').read_text()
 rows=[x for x in previous.splitlines() if re.match(r'^\| [MC]\d+ \|',x)]
 assert len(rows)==21 and all('UNVERIFIED' in x for x in rows)
 mutation='|ID|Edited location|Requested change|Failing tests|Result|\n|---|---|---|---|---|\n'+'\n'.join(rows)
 body+="""
## E–F. Scope of this update

Section A checks public file equality. The earlier hash and stateful experiments are retained in the previous report and are not counted as --O2 reruns. The integration log covers only existing cases.

## G. Mutation inventory

Only existing defensive cases were used. No security-bypass mutants or new killing tests were created. No run means no CAUGHT or NOT CAUGHT determination. There was no command error for an unattempted operation.

"""+mutation+f"""

## H–I. Reproduction and limits

The [recovery directory](../{n}/) contains separate scripts and logs for each stage. These scripts preserve the original runs and assume the specific recovered paths. Use the saved verification manifest and its local artifact tree in this checkout to repeat the checks below. Fresh development keys and proof bytes need not match. This evidence does not establish formal soundness, production privacy or a secure setup.

## Unverified items and why

Security-sensitive work stayed within existing defensive cases, leaving the additional tools, uncovered witness variants and all mutation outcomes open. The binding prerequisite and settlement recipe were exercised in separate invocations. Depths 12 and 16 have native proof evidence only.

## Commands to reproduce the checks

```bash
cd ~/ZKP-Paper/zkp-shielded-verification
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH"
make binding-test
make integration-test
.tools/verification-lint/node_modules/.bin/solhint 'contracts/**/*.sol'
```
"""
 terminal=summary+'\n'+findings+'\n## Mutation inventory\n\n'+mutation+'\n\n'
 terminal+=block('make integration-test',(n/'baseline.log').read_text())
 terminal+=block('make binding-test','\n'.join((n/'bindings.log').read_text().splitlines()[:2]+['…',(n/'bindings.log').read_text().splitlines()[-1]]))
 terminal+=body[body.index('## Unverified items and why'):]
 assert len(terminal.splitlines())<250
 (n/'terminal.txt').write_text(terminal)
else:raise ValueError(stage)
(n/f'summary-{stage}').write_text(summary)
(n/f'body-{stage}').write_text(body)
report=summary+'\n'+findings+'\n'+body
with (n/f'report-{stage}.md').open('x') as f:f.write(report)
Path('docs/VERIFICATION_REPORT.md').write_text(report)
print('Recorded',stage,flush=True)
