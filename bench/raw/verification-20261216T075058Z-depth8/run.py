import json,subprocess as sp,hashlib,shlex,tempfile,sys,os,re
from pathlib import Path
r=Path(__file__).resolve().parent
root=Path.cwd()
assert sp.check_output(['git','branch','--show-current'],text=True).strip()=='verification'
m=Path(sys.argv[1]).resolve()
record=json.loads(m.read_text())['ptau']
tau=m.parent.parent/record['path']
digest=hashlib.file_digest(tau.open('rb'),'sha256').hexdigest()
assert digest==record['sha256']
tmp=Path(tempfile.mkdtemp(prefix='depth8-',dir='artifacts/build'))
print('ptau',tau,digest,'build',tmp,flush=True)
snark='node_modules/.bin/snarkjs'
circom='.tools/bin/circom'
def run(file,*cmd,verify=False):
    print(shlex.join(map(str,cmd)),flush=True)
    p=sp.run(cmd,stdout=sp.PIPE,stderr=sp.STDOUT)
    file.write_bytes(p.stdout)
    print(file,p.returncode,flush=True)
    if not verify: p.check_returncode()
    return p.returncode,re.sub(r'\x1b\[[0-9;]*m','',p.stdout.decode())
run(r/'help.log',circom,'--help')
run(r/'node.log','node','-v')
run(r/'revision.log','git','rev-parse','HEAD')
run(r/'fixture.json','node','--experimental-strip-types','--disable-warning=ExperimentalWarning','scripts/fixture.ts','8','withdrawal','binding-depth8-v1')
names=['root','nullifier','outCommitment1','outCommitment2','publicOut','recipient','poolContext']
fixture=json.loads((r/'fixture.json').read_text())
summary={}
for flag in ['O0','O1','O2']:
    d=tmp/flag; d.mkdir()
    a=r/flag; a.mkdir()
    f=d/'main.circom'
    f.write_text('pragma circom 2.2.2;\ninclude "transact.circom";\ncomponent main {public ['+','.join(names)+']} = Transact(8);\n')
    (a/'main.circom').write_bytes(f.read_bytes())
    run(a/'compile.log',circom,f,'-l','circuits','-l','node_modules','--'+flag,'--r1cs','--wasm','--sym','-o',d)
    rel=d/'main.r1cs'
    _,info=run(a/'info.log',snark,'r1cs','info',rel)
    s=summary[flag]={name:int(re.search('# of '+name+r':\s*(\d+)',info).group(1)) for name in ('Constraints','Wires','Public Inputs')}
    run(a/'export.log',snark,'r1cs','export','json',rel,d/'relation.json')
    rows=json.loads((d/'relation.json').read_text())['constraints']
    sym=[line for line in (d/'main.sym').read_text().splitlines() if line.split(',')[-1] in ['main.'+x for x in names+['recipientSquare','contextSquare']]]
    (a/'symbols.log').write_text('\n'.join(sym)+'\n')
    wires={l.split(',')[-1].split('.')[1]:l.split(',')[1] for l in sym}
    assert [wires[k] for k in names]==list(map(str,range(1,8)))
    refs={}
    for field,out in [('recipient','recipientSquare'),('poolContext','contextSquare')]:
        wire=wires[field]
        refs[field]={i:c for i,c in enumerate(rows) if any(wire in part for part in c)}
        s[field]=[i for i,(A,B,C) in refs[field].items() if set(A)==set(B)=={wire} and set(C)=={wires.get(out)}]
    (a/'constraints.json').write_text(json.dumps(refs,indent=2)+'\n')
    print(flag,s,flush=True)
    run(a/'witness.log',snark,'wtns','calculate',d/'main_js/main.wasm',r/'fixture.json',d/'w.wtns')
    run(a/'check.log',snark,'wtns','check',rel,d/'w.wtns')
    (r/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
for backend in ('groth16','plonk'):
 for flag,s in summary.items():
    d=tmp/flag; a=r/flag/backend; a.mkdir()
    key=d/(backend+'.zkey'); vk=a/'vkey.json'; proof=a/'proof.json'; pub=a/'public.json'
    initial=d/'initial.zkey' if backend=='groth16' else key
    run(a/'setup.log',snark,backend,'setup',d/'main.r1cs',tau,initial)
    if backend=='groth16':
        run(a/'contribute.log',snark,'zkey','contribute',initial,key,'--name=DEV-ONLY','-e=binding-depth8-v1')
    run(a/'export.log',snark,'zkey','export','verificationkey',key,vk)
    v=json.loads(vk.read_text())
    if backend=='groth16':
        s['IC']=len(v['IC'])
        s['infinity']=[i for i,point in enumerate(v['IC']) if int(point[2])==0]
        print(flag,'IC',s['IC'],'infinity',s['infinity'],flush=True)
    run(a/'prove.log',snark,backend,'prove',key,d/'w.wtns',proof,pub)
    values=json.loads(pub.read_text())
    assert values==[fixture[n] for n in names]
    s[backend]={}
    for case in ['original','recipient','poolContext']:
        path=pub
        if case!='original':
            changed=values.copy(); i=names.index(case)
            changed[i]=str(int(changed[i])+1)
            path=a/(case+'.json')
            path.write_text(json.dumps(changed,indent=2)+'\n')
        rc,msg=run(a/(case+'.log'),snark,backend,'verify',vk,path,proof,verify=True)
        result='ACCEPT' if rc==0 and 'OK!' in msg else 'REJECT' if rc!=0 and 'invalid proof' in msg.lower() else 'UNVERIFIED'
        print(flag,backend,case,rc,msg,flush=True)
        s[backend][case]=result
    (r/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')

