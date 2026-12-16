"""Run verification in isolation using the existing dev transcript."""
import sys,shutil,json,subprocess
from pathlib import Path
sys.path.insert(0,'scripts')
import proving_stage as p
r=Path(__file__).resolve().parent
src=Path('scripts/circuit_stage.py')
code=src.read_text()
assert code.count('"--O0"')==1
exec(compile(code.replace('"--O0"','"--O2"'),str(src),'exec'),{'__name__':'__main__'})
raw,build=p.select_build(None)
(r/'circuit').write_text(str(raw))
assert all('--O2' in (raw/f'compile-{d}.log').read_text() for d in p.DEPTHS)
assert p.shared_power(raw,build)>0
run=p.Run()
(r/'proving').write_text(str(run.raw))
source=Path(sys.argv[1])
rec=p.read(source/'artifacts/MANIFEST.json')['ptau']
tau=run.out/'shared.ptau'
shutil.copyfile(source/rec['path'],tau)
assert p.digest(tau)==rec['sha256']
manifest={'run':run.raw.name,'circuit_run':raw.name,'circuit_environment':p.read(raw/'environment.json'),'environment':run.env,'ptau':{**rec,**p.artifact(tau)},'depths':{},'usage':'DEV-ONLY; local Groth16 phase two'}
for d in (8,20,12,16):
 print('Rebuilding',d,flush=True)
 entry=p.prove_depth(run,d,build,tau)
 manifest['depths'][str(d)]=entry
 p.save(run.raw/f'artifacts-{d}.json',entry)
p.save(run.raw/'MANIFEST.json',manifest)
p.save(run.raw/'status.json',{'status':'passed'})
shutil.copyfile(run.raw/'MANIFEST.json',Path('artifacts/MANIFEST.json'))
