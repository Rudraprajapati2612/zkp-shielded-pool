from pathlib import Path
import sys,json,shutil,hashlib,subprocess
sys.path.insert(0,'scripts')
import proving_stage as p
n=Path(sys.argv[1])
r=Path(sys.argv[2])
c=Path((r/'circuit').read_text())
b=Path('artifacts/build')/c.name
prev=Path((r/'proving').read_text())
a=Path('artifacts/build')/prev.name
assert p.read(c/'status.json')['status']=='passed'
for d in p.DEPTHS:
 h=p.read(c/f'build-{d}.json')
 assert '--O2' in (c/f'compile-{d}.log').read_text()
 for name,digest in h['sha256'].items():
  target=b/str(d)/('main_js/main.wasm' if name=='main.wasm' else name)
  assert p.digest(target)==digest
 results=[json.loads(line) for line in (c/f'tests-{d}.log').read_text().splitlines() if line.startswith('{"depth"')]
 assert len(results)==22 and all(x['result']=='pass' for x in results)
 print(d,h['counts'],'4 hashes matched',len(results),'checks',flush=True)
tau=a/'shared.ptau'
rec=p.read(Path('../zkp-shielded-pool/artifacts/MANIFEST.json'))['ptau']
assert p.digest(tau)==rec['sha256']
print('transcript matched',rec['sha256'])
for f in sorted(prev.glob('*-verify.json')):
 assert p.read(f)['returncode']==0
 print(f.name,f.with_suffix('.log').read_text().strip())
doc=Path('docs/VERIFICATION_REPORT.md')
shutil.copyfile(doc,n/'previous.md')
recovery=f"""# Verification recovery • --O2

Original checkout zkp-shielded-pool is on main at a6def43 with 230 staged paths. Worktree zkp-shielded-verification is on verification at b93b589. Only the three recovered raw directories were untracked. [Previous report](VERIFICATION_REPORT_O0.md) covers the earlier build.

## Recovery audit

- [Circuit logs](../{c}) and matching R1CS, WASM, wrapper and symbol hashes at 8, 12, 16, 20. Existing suite recorded 22 successes per depth. This is the prior run of scripts/circuit_stage.py with --O2 selected in memory. The checked-in default remains --O0.
- [Partial proof logs](../{prev}) show depth-8 Groth16 transfer and withdrawal plus PLONK transfer verified with all seven public-vector checks. The depth-8 PLONK withdrawal log was empty, with no associated exit record or proof. No diagnosis of the interruption is possible from it.
- [Partial comparison](../{r}/public/) has seven --O1 public files. No comparison.txt, baseline.log, new manifest or --O2 integration status existed. Despite zero exit markers, all those outcomes were UNVERIFIED. The three markers did not establish completion.
- test/proof-signals.mjs already checked seven individual changes at proving. Integration had no IC check or binding step. No additional --O2 analysis, expanded witness matrix or mutation runs were found.
- Socket inspection first returned "Operation not permitted" and then "no server running on {Path.cwd()}/.cache/verification/tmux.sock". See [inspection](../{n}/inspection.log) and [recovery output](../{n}/recovery.log).

```text
$ cat {c}/status.json
{(c/'status.json').read_text().strip()}
$ grep -c '"result":"pass"' {c}/tests-*.log
{chr(10).join(subprocess.check_output(['grep','-c','"result":"pass"',*map(str,sorted(c.glob('tests-*.log')))],text=True).splitlines())}
```
"""
with Path('docs/VERIFICATION_REPORT_O0.md').open('x') as f:f.write(doc.read_text())
doc.write_text(recovery)
(n/'report-recovery.md').write_text(recovery)
class Resume(p.Run):
 def command(self,name,*args):
  meta=prev/(name+'.json')
  if name.startswith('8-') and meta.is_file() and not name.endswith('-verify'):
   old=p.read(meta)
   assert old['returncode']==0 and old['argv']==[str(v).replace(str(self.out),str(a)) for v in args],name
   for arg in args:
    target=Path(str(arg))
    if target.is_relative_to(self.out) and not target.exists():
     source=a/target.relative_to(self.out)
     assert source.is_file() and source.stat().st_size>0
     shutil.copyfile(source,target)
   print('Recovered',name,flush=True)
   return
  print('Running',name,flush=True)
  super().command(name,*args)
run=Resume()
(n/'proving').write_text(str(run.raw))
manifest={'run':run.raw.name,'circuit_run':c.name,'circuit_environment':p.read(c/'environment.json'),'environment':run.env,'ptau':{**rec,**p.artifact(tau)},'depths':{},'usage':'DEV-ONLY; recovered local artifacts'}
# Reuse completed depth-8 artifacts, writing only missing outputs into the new run.
for depth in [8,20,12,16]:
 if depth==8:
  assert not (a/'8/plonk/withdrawal-proof.json').exists()
 entry=p.prove_depth(run,depth,b,tau)
 manifest['depths'][str(depth)]=entry
 p.save(run.raw/f'artifacts-{depth}.json',entry)
p.save(run.raw/'MANIFEST.json',manifest)
p.save(run.raw/'status.json',{'status':'passed'})
p.save(Path('artifacts/MANIFEST.json'),manifest)
