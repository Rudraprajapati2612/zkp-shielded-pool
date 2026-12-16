from pathlib import Path
import subprocess,re,os
p=Path('artifacts/build/counts')
p.mkdir(exist_ok=True)
for flag in range(3):
 for expr in ['Poseidon(2)','Poseidon(3)','Poseidon(4)','Num2Bits(64)','Num2Bits(160)','IsZero()','NoteCommitment()','Membership(1)','Membership(2)','Transact(8)','Transact(20)']:
    label=re.sub(r'\W','',expr)
    f=p/(label+'.circom')
    public='{public [root,nullifier,outCommitment1,outCommitment2,publicOut,recipient,poolContext]}' if expr.startswith('Transact') else ''
    f.write_text('pragma circom 2.2.2;\ninclude "transact.circom";\ncomponent main '+public+' = '+expr+';\n')
    cmd=['.tools/bin/circom',str(f),'-l','circuits','-l','node_modules','--O'+str(flag),'--r1cs','-o',str(p)]
    if not flag and expr.startswith('Poseidon'): cmd.append('--wasm')
    print(*cmd)
    s=subprocess.check_output(cmd,text=True,stderr=subprocess.STDOUT)
    print(s)
    a,b=map(int,re.findall(r'linear constraints: (\d+)',s))
    print('COUNT',flag,expr,a,b,a+b,flush=True)
