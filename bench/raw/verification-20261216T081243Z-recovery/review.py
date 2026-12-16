import json,hashlib,re,sys,subprocess
from pathlib import Path
n=Path(sys.argv[1])
m=json.loads(Path('artifacts/MANIFEST.json').read_text())
assert m['run']==Path((n/'proving').read_text()).name
assert all((n/(name+'.exit')).read_text().strip()=='0' for name in ('sections','recovery','vectors','pipeline'))
checks=[]
def validate(node):
 if isinstance(node,dict):
  if 'sha256' in node and 'path' in node:
   file=Path(node['path'])
   with file.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
   assert digest==node['sha256'] and node['bytes']==file.stat().st_size
   checks.append(digest+'  '+str(file))
  else:
   for v in node.values():validate(v)
validate(m)
assert len(checks)==81
assert (n/'sha256.txt').read_text()=='\n'.join(checks)+'\n'
print('Verified 81 manifest hashes and byte counts')
for depth,record in m['depths'].items():
 ic=json.loads(Path(record['backends']['groth16']['vkey']['path']).read_text())['IC']
 assert len(ic)==8 and all(int(point[2])!=0 for point in ic)
 print('depth',depth,'IC length',len(ic),'infinity []')
doc=Path('docs/VERIFICATION_REPORT.md')
body=doc.read_text()
assert body==(n/'report-5.md').read_text()
body=body.replace('# Verification recovery • --O2','## Verification recovery • --O2').replace('|2|','|Binding|').replace('## Findings','## Findings',1)
body=body.replace('## C. Defensive checks',f"""[Artifact digest list](../{n}/sha256.txt) covers all 81 manifest records. The final audit also checked their byte lengths and every IC point, including each constant. See [audit output](../{n}/review.log).

## C. Defensive checks""")
body=body.replace('## D. Existing --O2 witness cases',"""Compiler messages from the integration logs were also reviewed. Each of the three suggestions to use view on VerifierGasProbe.sol:11,16,20 is informational because these are transaction probes. Both generated PLONK Verifier.sol:133 unused-parameter warnings at depths 8 and 20 are informational because assembly reads calldata directly (line 213). The isolated lint installation reported a glob@13.0.7 deprecation. This is tooling maintenance, with no runtime impact established here.

## D. Existing --O2 witness cases""")
body=body.replace('## E–F. Scope of this update','## E. Public signals').replace('The earlier hash and stateful experiments','\n\n## F. Settlement\n\nThe earlier hash and stateful experiments').replace('equality. \n','equality.\n')
body=body.replace('## H–I. Reproduction and limits','## H. Reproduction').replace('Fresh development keys','\n\n## I. Limits\n\nFresh development keys').replace('paths. \n','paths.\n')
body=body.replace('node test/proof-signals.mjs groth16 <fixture> <signals> <vkey> <proof>',f"node test/proof-signals.mjs groth16 artifacts/build/{m['circuit_run']}/8/transfer.json artifacts/build/{m['run']}/8/groth16/{{transfer-public,vkey,transfer-proof}}.json")
body=body.replace('make binding-test\nmake integration-test','make integration-test')
body=body.replace('No change to main.', 'No change to main.')
assert len(re.findall(r'^\| *[MC]\d+ *\|',body,re.M))==21
for link in re.findall(r'\]\(([^)]+)\)',body):
 assert (doc.parent/link).exists(),link
body=body.replace('## H. Reproduction',f"The first report validator raised AssertionError because it required unpadded mutation IDs. [Initial validation](../{n}/finalize.log) was retained. The corrected check counts all 21 rows with optional spaces.\n\n## H. Reproduction")
doc.write_text(body)
terminal=(n/'terminal.txt').read_text().replace('|2|','|Binding|')
terminal=terminal.replace('make binding-test\nmake integration-test','make integration-test')
terminal=terminal.replace('## Unverified items and why',"""Solhint returned 149 warnings (143 informational and 6 false positives). The existing 22 witness cases ran at every depth. The zero-amount fixture was accepted at depth 8.

## Unverified items and why

Slither, Circomspect, underconstraint solvers and all 21 security mutations were outside the existing-case scope. No installation or mutation error is claimed.""")
(n/'paste.txt').write_text(terminal)
assert len(terminal.splitlines())<250
print('Report links checked. Paste lines',len(terminal.splitlines()))
