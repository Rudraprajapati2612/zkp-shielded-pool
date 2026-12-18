from pathlib import Path as P
import subprocess,os
r=P(os.environ['RAW'])
source=P('test/integration.mjs').read_text().split('async function run() {')[0]+P('test/verification/encoding-body.js').read_text()
for mode in ('generate','check'):
 for b in ['groth16','plonk']:
  with (r/f'encoding-{mode}-{b}.log').open('w') as fp:
   subprocess.run(['node','--input-type=module','-',P.cwd(),P(os.environ['SUITE']).resolve().parent,b],input=source,text=True,stdout=fp,stderr=fp,env={**os.environ,'ACTION':mode},check=True)
