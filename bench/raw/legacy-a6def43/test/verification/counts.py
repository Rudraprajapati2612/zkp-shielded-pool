import hashlib, os, re, subprocess
from pathlib import Path
r=Path(os.environ['RAW'])
for opt in ('O0','O1','O2'):
 for label,template in [('hash2','Poseidon(2)'),('hash3','Poseidon(3)'),('hash4','Poseidon(4)'),('bits64','Num2Bits(64)'),('bits160','Num2Bits(160)'),('iszero','IsZero()'),('note','NoteCommitment()'),('level','Membership(1)'),('empty','Membership(0)'),('fixed','Transact(0)'),('d8','Transact(8)'),('d20','Transact(20)')]:
  path=r/opt/label
  path.mkdir(parents=True,exist_ok=True)
  src=path/'main.circom'
  public='{public [root,nullifier,outCommitment1,outCommitment2,publicOut,recipient,poolContext]}' if template.startswith('Transact') else ''
  src.write_text('pragma circom 2.2.2;\ninclude "transact.circom";\ncomponent main '+public+' = '+template+';\n')
  args=['.tools/bin/circom',str(src),'-l','circuits','-l','node_modules','--'+opt,'--r1cs','--wasm','-o',str(path)]
  res=subprocess.run(args,capture_output=True,text=True)
  (path/'compiler.log').write_text(' '.join(args)+'\n'+res.stdout+res.stderr)
  res.check_returncode()
  non,lin=[int(re.search(s+r' constraints: (\d+)',res.stdout,re.M)[1]) for s in ['^non-linear','^linear']]
  print(opt,label,non,lin,non+lin,flush=True)
