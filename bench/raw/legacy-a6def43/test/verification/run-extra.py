import os,subprocess,pathlib,sys
P=pathlib.Path
raw=P(os.environ['RAW'])
build=P(os.environ['SUITE']).resolve().parent
src=P('test/integration.mjs').read_text().split('async function run() {')[0]+P('test/verification/stateful-body.js').read_text()
for backend in sys.argv[1:] or ['groth16','plonk']:
 with (raw/f'model-{backend}.log').open('a' if os.getenv('RESUME_SEQUENCE') else 'w') as out:
  subprocess.run(['node','--input-type=module','-',P.cwd(),build,backend],input=src,text=True,stdout=out,stderr=out,check=True)
