from pathlib import Path
import subprocess, hashlib, shutil, collections
root = Path(__file__).parent
old = Path('../verification')
def git(*args, cwd='.'):
    return subprocess.check_output(['git',*args],cwd=cwd,text=True).splitlines()
history = {line.split()[0] for line in git('rev-list','--objects','--all')}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
current = {}
for repo in [Path('.'),Path('../zkp-shielded-verification')]:
    for f in git('ls-files','--cached','--others','--exclude-standard',cwd=repo):
        if f.startswith(str(root)) or f.startswith('bench/raw/legacy-'): continue
        p=repo/f
        if p.is_file(): current.setdefault(digest(p),str(p))
counts=collections.Counter()
with (root/'legacy.tsv').open('x') as out:
    print('sha256','legacy_path','status','match_or_copy',sep='\t',file=out)
    for f in git('ls-files','--cached','--others','--exclude-standard',cwd=old):
        p=old/f
        assert p.is_file() and not p.is_symlink()
        sha=digest(p)
        blob=git('hash-object',str(p))[0]
        if sha in current: status,dest='current',current[sha]
        elif blob in history: status,dest='history',blob
        else:
            dest=Path('bench/raw/legacy-a6def43')/f
            dest.parent.mkdir(parents=True,exist_ok=True)
            assert not dest.exists()
            shutil.copy2(p,dest)
            assert digest(dest)==sha
            status='ignored-build' if dest.suffix in ['.r1cs','.sym','.wasm'] else 'archive'
        counts[status]+=1
        print(sha,f,status,dest,sep='\t',file=out)
print('Legacy tracked and nonignored untracked files:',sum(counts.values()),dict(counts))
print('PASS legacy comparison and copied-file SHA-256 checks')
