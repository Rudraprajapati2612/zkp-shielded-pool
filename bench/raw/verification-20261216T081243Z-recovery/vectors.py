import json,subprocess,sys,hashlib,shlex
from pathlib import Path
r=Path(sys.argv[2])
n=Path(sys.argv[3])
base=Path('../zkp-shielded-pool')
old=json.loads((base/'artifacts/MANIFEST.json').read_text())
b=Path('artifacts/build')/Path((r/'circuit').read_text()).name
o1=Path('artifacts/build')/(r.name+'-O1')
tau=Path('artifacts/build')/Path((r/'proving').read_text()).name/'shared.ptau'
snark='node_modules/.bin/snarkjs'
def run(*args):
 print(shlex.join(map(str,args)),flush=True)
 subprocess.run(args,check=True)
def checked(root,record):
 data=(root/record['path']).read_bytes()
 assert hashlib.sha256(data).hexdigest()==record['sha256']
 return data
for d in ['8','12','16','20']:
 raw=n/'public'/d; raw.mkdir(parents=True,exist_ok=True)
 dst=Path('artifacts/build')/(n.name+'-O1')/d; dst.mkdir(parents=True,exist_ok=True)
 src=b/d
 if sys.argv[1]=='build' and d in ['16','20']:
  run('.tools/bin/circom',src/'main.circom','-l','circuits','-l','node_modules','--O1','--r1cs','--wasm','-o',dst)
  for mode in ('transfer','withdrawal'):
   fixture=checked(base,old['depths'][d]['inputs'][mode]['fixture'])
   assert fixture==(src/(mode+'.json')).read_bytes()
   (raw/(mode+'.json')).write_bytes(fixture)
   run(snark,'wtns','calculate',dst/'main_js/main.wasm',src/(mode+'.json'),dst/(mode+'.wtns'))
 for backend in ['groth16','plonk']:
  if sys.argv[1]=='build' and d in ['16','20']:
   key=dst/(backend+'.zkey')
   run(snark,backend,'setup',dst/'main.r1cs',tau,key)
   if backend=='groth16':
    run(snark,'zkey','contribute',key,dst/'dev.zkey','--name=DEV-ONLY','-e=stage-two')
    key=dst/'dev.zkey'
  for mode in ['transfer','withdrawal']:
   name=backend+'-'+mode+'.json'
   if sys.argv[1]=='build':
    (raw/('O0-'+name)).write_bytes(checked(base,old['depths'][d]['backends'][backend][mode]['public']))
    existing=r/'public'/d/('O1-'+name)
    fixture=checked(base,old['depths'][d]['inputs'][mode]['fixture'])
    assert fixture==(src/(mode+'.json')).read_bytes()
    if existing.is_file():
     assert (existing.parent/(mode+'.json')).read_bytes()==fixture
     (raw/('O1-'+name)).write_bytes(existing.read_bytes())
     print('Reused',existing)
    elif d=='12':
     assert backend=='plonk' and mode=='withdrawal'
     run(snark,backend,'prove',o1/d/'plonk.zkey',o1/d/'withdrawal.wtns',dst/name,raw/('O1-'+name))
    else:
     assert d in ('16','20')
     run(snark,backend,'prove',key,dst/(mode+'.wtns'),dst/name,raw/('O1-'+name))
   else:
    new=json.loads(Path('artifacts/MANIFEST.json').read_text())
    (raw/('O2-'+name)).write_bytes(checked(Path('.'),new['depths'][d]['backends'][backend][mode]['public']))
    values=[(raw/(f'O{i}-'+name)).read_bytes() for i in range(3)]
    assert len(json.loads(values[0]))==7
    print(d,backend,mode,'MATCH' if len(set(values))==1 else 'DIFFERENT',*[hashlib.sha256(v).hexdigest() for v in values])
    assert len(set(values))==1

