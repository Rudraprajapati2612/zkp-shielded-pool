from pathlib import Path
import sys,os,re,json,hashlib,subprocess as sp
r=Path(os.environ['R'])
w=Path(os.environ['W'])
doc=Path('docs/VERIFICATION_REPORT.md')
base=Path('artifacts/build')/json.loads(Path('artifacts/MANIFEST.json').read_text())['circuit_run']/'8'
def content(f):return f.read_text().strip()
def assert_exit(f,code):
 s=content(f)
 assert s.endswith('exit='+str(code)),f
 return s
def passed(s):return [json.loads(l)['test'] for l in s.splitlines() if l.startswith('{"backend":')]
def excerpt(path,token):
 s=content(path).splitlines()
 return '$ '+s[0]+'\n'+'\n'.join(l for l in s if token in l or l.startswith('exit='))
for name in ['baseline','controls','continued']:
 assert content(r/(name+'.exit'))=='0'
for mode in ['groth16','plonk']:
 assert len(set(passed(assert_exit(r/'baseline'/(mode+'.log'),0))))==26
check=content(r/'controls.log')
assert check.count('OK history ignores uninitialized slots')==2 and check.count('OK callback observes committed outputs')==2
assert 'OK path indices are boolean' in check and 'OK derived key feeds spent note' in check
rows=list({l.split('|')[1].strip():l for l in content(r/'rows.log').splitlines()}.values())
ids=['M'+str(i) for i in range(1,13)]+['C'+str(i) for i in range(1,10)]
assert [l.split('|')[1].strip() for l in rows]==ids
survivors=[]
samples=[]
for i,line in zip(ids,rows):
 d=r/i
 assert line in doc.read_text()
 assert_exit(d/'restore.log',0)
 assert_exit(d/'clean.log',0)
 assert not (d/'error.log').exists() or (i=='M10' and 'FileExistsError' in content(d/'error.log'))
 assert 'UNVERIFIED' not in line
 missed='NOT CAUGHT' in line
 if missed:survivors.append(i)
 if i.startswith('M'):
  assert_exit(d/'solc.log',0)
  for mode in ['groth16','plonk']:
   log=assert_exit(d/(mode+'.log'),0 if missed else 1)
   if missed: assert len(passed(log))==26
   else: assert re.findall('^CASE (.+)$',log,re.M)[-1] in line
 else:
  assert '--O2' in assert_exit(d/'compile.log',0)
  for b in ['groth16','plonk']:
   assert_exit(d/(b+'-setup.log'),0)
   assert_exit(d/(b+'-vk.log'),0)
  assert_exit(d/'contribute.log',0)
  rows_seen=[json.loads(x)['test'] for x in content(d/'witness.log').splitlines() if x.startswith('{"depth"')]
  if missed:assert len(rows_seen)==22 and content(d/'binding.log').endswith('OK')
  elif len(rows_seen)==22:assert 'recipientSquare' in content(d/'binding.log')
  else:assert_exit(d/'witness.log',1)
 if missed:
  label=line.split('|')[-2].strip()
  for f in (['groth16.log','plonk.log'] if i.startswith('M') else ['relation.log']):
   path=d/'mutant'/f
   ctrl=d/'original'/f
   assert label in assert_exit(path,1) and label in assert_exit(ctrl,0)
   samples.append('### '+i+' • '+f[:-4]+'\n\n```text\n'+excerpt(path,'AssertionError')+'\n'+excerpt(ctrl,'OK '+label)+'\n```\n')
 print(i,'control matched, mutant rejected' if missed else 'existing check failed','checkout clean')
for cwd in [Path.cwd(),w/'src']:
 sp.run(['git','diff','--exit-code','ff86da4','--','circuits','contracts'],cwd=cwd,check=True)
assert len(set(content(r/i/'source.sha256') for i in ids))==21
print('Original survivors:',survivors)
text=doc.read_text()
table=text[text.index('| ID | File and original line'):].rstrip()
assert len(table.splitlines())==23
text=text[:text.index('## G. Local mutation results')].rstrip()+'\n'
initial=21-len(survivors)
text=text.replace('|G|Requested mutation runs|0|0|21|',f'|G|Existing checks detected a seeded fault|{initial}|{len(survivors)}|0|\n|G|Detection after supplemental tests|21|0|0|')
text=text.replace('## Findings','The two G rows score the same 21 cases before and after adding controls. FAIL in the first row counts undetected test faults, not defects demonstrated on the original.\n\n## Findings')
find={
'M6':('Payout observation','The existing suite checks balances after the call and the shared lock. It did not detect a stale tree during an otherwise successful callback. The new read-only observer checks both the index and root at callback time.','test/verification/settlement-order.mjs'),
'M10':('Root history bounds','The old suite checked real roots at eviction but missed one extra uninitialized slot. The new test checks that zero is unknown when only the nonzero genesis root is published.','test/verification/settlement-order.mjs'),
'C4':('Path-bit row coverage','A changed path index can also invalidate the reconstructed root. The existing case did not isolate booleanity. The new check searches for a scaled bit polynomial for each direction wire in the exported R1CS.','test/verification/relation_checks.py'),
'C6':('Key-to-note linkage','The ordinary witness calculator still assigns the intended owner. The new check requires an R1CS row linking the derived public-key output to the input commitment hash.','test/verification/relation_checks.py')}
new=[]
for k in survivors:
 title,why,test=find[k]
 new.append(f'- **Low G-{k}** {title}. {why} [Regression](../{test}) · [Logs](../{r}/{k}/)')
text=text.replace('- **Info V02**','\n'.join(new)+'\n- **Info V02**')
notes=f"""## G. Mutation testing

**{initial}/21 detected by the prior checks. All 21 detected after adding the regressions.** Initial survivors were {', '.join(survivors)}. These are gaps in the tested suite. The deliberately changed copies were local, with one fault per checkout. [Evidence](../{r}/) · [Live row journal](../{r}/rows.log) · [Independent run on the original](../{r}/controls.log).

{table}

### Procedure

- Baseline ff86da4 on verification. The manifest identifies the --O2 build. The mutation checkout was a disposable local clone under the verification worktree. The runner checked the changed file, used git checkout after each case, checked it against the original and required a clean diff before writing the row. Only a completed control comparison counted as a new detection.
- Contract tests used native solc 0.8.28, Cancun and both local Hardhat backends. The two control suites generated fresh proofs. Unchanged positive proofs were reused only on exact matches of the backend, depth and full witness input. The deployed verifier still ran for the tested transactions. The runner added case labels in memory. The existing suite stops at the first failure. Both backends agreed on the first failing name. No inference is made about later cases.
- M4 kept the fixed seven-word ABI and put zero in the recipient position of the forwarded vector. M5 exchanged output positions 2 and 3. M10 translated the requested inclusive comparison to the actual loop, changing i < count to i <= count. M12 used the first existing argument as the caller-supplied leaf so the deposit ABI stayed unchanged.
- Each circuit was compiled independently at depth 8 with --O2 and fresh Groth16 and PLONK setups from the manifest's existing power-17 development transcript. The synthetic contribution argument was mutation-suite-01. The fixture seed was stage-two. The checks were the existing compiled-interface and square checks from scripts/circuit_stage.py and test/transact.mjs. Circuit results concern the exported R1CS or witness generation. They do not establish proof-level rejection of a mutant. C6 retained normal witness calculation and removed enforcement of the key-to-owner assignment. C8 is credited to the compiled-square check only. Its 22 witness checks completed. The existing build code raised KeyError for main.recipientSquare while resolving symbols. Counting behavioral cases alone would give 16/21 initially, before the new regressions.
- The supplemental contract tests are behavioral. The two R1CS tests are structural and intentionally specific to the current circuit, compiler and simplification settings. Shared row participation is a regression signal, not a proof of unique ownership. Neither structural check establishes soundness on all possible inputs.
- The initial M10 supplemental run stopped with FileExistsError because its build path collided with a prior test build. The runner restored the file and temporarily marked M10 unverified. I kept the original [error log](../{r}/M10/error.log) and journal entry, then tested the saved M10 bytecode against its clean counterpart. The M10 row reflects the completed pair.
- The source, test, compiler and restoration logs are linked per row. Mutable builds and caches are isolated from the production artifact tree. Reuse of setup randomness is unsuitable for live funds.

### Paired regression evidence

The excerpts below retain the failed mutant assertion and the restored control result. Each log records the working command and exit code.

"""+'\n'.join(samples)
text=text.replace('## H. Reproduction',notes+'\n## H. Reproduction')
text=text.replace('Security-sensitive work stayed within existing defensive cases, leaving the additional tools, uncovered witness variants open outside the requested mutation assessment.', 'Slither, Circomspect, solver analysis and additional witness variants from the earlier plan remain unverified. No new scope was inferred from mutation coverage.')
text=text.replace('make integration-test\n.tools/verification-lint','make integration-test\nbash test/verification/run-regressions.sh\n.tools/verification-lint')
text=text.replace('The first report validator raised AssertionError because it required unpadded mutation IDs.', 'The earlier recovery validator raised AssertionError because it required unpadded mutation IDs.')
text=text.replace('The corrected check counts all 21 rows with optional spaces.', 'The earlier recovery check counted all 21 placeholders. Section G now reports actual executions.')
text=text.replace('The source, test, compiler and restoration logs','The source digests, test, compiler and restoration logs')
with (r/'final-report.md').open('x') as f:f.write(text)
assert len(re.findall(r'^\| [MC]\d+ \|',text,re.M))==21
for link in re.findall(r'\]\(([^)]+)\)',text):assert (doc.parent/link).exists(),link
doc.write_text(text)
summary=text.split('## Verification recovery')[0]+table+'\n\n'+text[text.index('## Unverified items and why'):]
assert len(summary.splitlines())<250
(r/'paste.txt').write_text(summary)
print('Recorded final results', initial, len(survivors), 21)

