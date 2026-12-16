from common import *
doc=root/'docs/VERIFICATION_REPORT.md'
d=R/'M10'
control=root/'artifacts/build/integration-2026-12-16T08-27-04.737747+00-00'
assert (d/'clean.log').read_text().strip().endswith('exit=0')
for side,b in [('mutant',W/'M10'),('original',control)]:
 for mode in ('groth16','plonk'):
  out=d/side/(mode+'.log')
  status=command(out,['node','test/verification/settlement-order.mjs',b,mode,'history'],check=False)
  s=out.read_text()
  if side=='mutant':assert status==1 and 'AssertionError [ERR_ASSERTION]: history ignores uninitialized slots' in s, s
  else:assert status==0 and 'OK history ignores uninitialized slots' in s,s
line=next(l for l in doc.read_text().splitlines() if l.startswith('| M10 |'))
new=line.replace('[UNVERIFIED]', '[NOT CAUGHT → CAUGHT]').replace(' | — |',' | history ignores uninitialized slots |')
assert line!=new
doc.write_text(doc.read_text().replace(line,new))
with (R/'rows.log').open('a') as f:print(new,file=f)
print(new)
