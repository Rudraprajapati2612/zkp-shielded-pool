import os,json,re
from pathlib import Path
r=Path(os.environ['R'])
def read(p):return (r/p).read_text().strip()
def raw(cmd,log):return '\n```text\n$ '+cmd+'\n'+log+'\n```\n'
def results(mode):return [json.loads(l) for l in read('suite/'+mode+'.log').splitlines() if l.startswith('{"backend"')]
a,b=map(results,['groth16','plonk'])
assert len(a)==len(b)==26 and all(x['test']==y['test'] and x['result']==y['result']=='passed' for x,y in zip(a,b))
assert all(read('state-'+m).endswith('COMPLETE '+m+' 200') for m in ('groth16','plonk'))
summary="""| Section | Items checked | PASS | FAIL | UNVERIFIED |
|---|---|---:|---:|---:|
| A | Named integration results | 52 | 0 | 0 |
| B | Four totals and two endpoint reconciliations | 6 | 0 | 0 |
| C | Solhint, lines, branches, Circomspect, Slither, solver | 2 | 0 | 4 |
| D | 22 existing depth-8 checks, zero fixture, public rows, expanded matrix | 24 | 0 | 1 |
| E | Three arities, domains, two trees, ordering, encoding generality | 7 | 0 | 1 |
| F | Two sequence runs, event checks, expanded negative suite | 3 | 0 | 1 |
| G | Mutation executions | 0 | 0 | 21 |
| H | Eight file comparisons, inventory, fresh setup, key comparison | 9 | 0 | 2 |
| I | Scope review | 1 | 0 | 0 |"""
findings="""## Findings

- **Low V01** The modified-proof check accepts any call exception. See test/integration.mjs:149–150,218. The recorded success below establishes rejection and rollback only. Documented in [inventory.diff](proposed-fixes/inventory.diff). A specific selector still needs independent confirmation.
- **Low V02** The manual setup guide omits the native compiler target. README.md:9,29 and Makefile:42,51. The clone used the worktree solc from PATH. See [inventory.diff](proposed-fixes/inventory.diff).
- **Info V03** Coverage by depth is uneven. test/integration.mjs:190–191,257–264 and scripts/integration_stage.py:74–80 select 8 and 20. The last check uses a harness. See [inventory.diff](proposed-fixes/inventory.diff).
- **Info V04** The constrained zero-value fixture is satisfiable. circuits/transact.circom:97–105. No demonstrated defect or proposed change.
- **Info V05** Dependency installation reported an aggregate advisory count. package.json:7–18 and package-lock.json:1. Project exposure remains UNVERIFIED. No dependency patch proposed.

Evidence for V01–V05 follows. Commands are shown with trimmed raw output."""
findings+=raw('make integration-test',read('integration')+'\n'+'\n'.join(line for m in ['groth16','plonk'] for line in read('suite/'+m+'.log').splitlines() if '"test":"modified proof"' in line or '"test":"constructed maximum' in line))
findings+=raw('grep -n native-solc Makefile','42:native-solc:\n51:\t$(MAKE) native-solc')+raw('node --experimental-strip-types test/verification/zero.mjs "$C/8"',read('zero'))+raw('make install',next(x for x in read('install.retry').splitlines() if x.startswith('29 ')))
inventory='| Check | Depth | Scope | Groth16 | PLONK |\n|---|---:|---|---|---|\n'+'\n'.join(f"| {x['test']} | {8 if i<24 else 20} | {'proving' if i==17 else 'chain'} | {x['result']} | {y['result']} |" for i,(x,y) in enumerate(zip(a,b)))
mutations='| ID | Target | Requested change | Failing tests | Result |\n|---|---|---|---|---|\n'
for name,labels in [('M','Nullifier check|History membership|Canonical inputs|Recipient forwarding|Signal order|Payout order|Shared guard|Output count|Spent state|History boundary|Context|Deposit commitment'),('C','Conservation|First output range|Input range|Path indices|Nullifier|Key derivation|Domain|Recipient square|Root equality')]:
 for i,desc in enumerate(labels.split('|'),1):mutations+=f'| {name}{i} | No edited line | {desc} | No run | UNVERIFIED |\n'
report=summary+'\n\n'+findings+f"""
## A. Baseline and integration inventory

Revision `{read('env').splitlines()[0]}` on verification. Raw evidence lives in [this run](../bench/raw/{r.name}/). Summary units vary by row. PASS denotes the recorded check or completed measurement. The totals overlap. UNVERIFIED groups are detailed below. No correctness conclusion follows for omitted work.

Main had existing untracked data. See main.before and main.after. The worktree used copies of the installed tools, modules and generated artifacts for baseline integration.
"""+raw('git rev-parse HEAD; git status; node -v; npm -v; circom --version; solc --version; python3 -V; npm ls --depth=0',read('env'))+"""
`make integration-test` produced **26 named checks per backend**. Groth16 and PLONK each recorded 26 successes, 0 failures and 0 skips. Per backend, 23 on-chain checks ran at depth 8 and two at 20. One additional depth-8 check stops at proof generation. Both backends use the same test names. The diagnostic is excluded. Raw JSON lines are in suite/groth16.log and suite/plonk.log. Depth follows the active start() call in test/integration.mjs, since rows omit depth.

"""+inventory+"""

Depths 12 and 16 have circuit builds and manifest entries only in this review. No on-chain settlement evidence at either depth. Existing script inspection found no .skip, .only or swallowed integration failure. test/integration.mjs:266–270 closes the network in finally. test/contracts/IntegrationFixtures.sol:14–18 checks a caught selector. scripts/integration_stage.py:59,82,84 logs exceptions and line 91 exits nonzero on incomplete status. V01 is the generic revert. The excess-payout case uses a broad assertion regex at test/integration.mjs:231–232.

The depth-20 settlement at lines 257–261 includes a proof. The next case deploys LastSlotPool (test/contracts/IntegrationFixtures.sol:29–36) with nextIndex set to capacity minus one and a zero frontier. One deposit fills that simulated slot. The logged transaction is the next deposit, which reverts. Neither deposit contains a proof. Both local chains reset to the same chain ID, signer and deployment order. The same sender nonce, destination, value, calldata and fee envelope can yield an identical signed transaction. A hash identifies that envelope, not the verifier code or resulting state. Only the matching hashes and setup were checked here, without independent signed-envelope capture.

## B. Constraint accounting

scripts/circuit_stage.py:34–38 uses --O0 as required by SPEC.md:45. In the following output columns are flag number, template, nonlinear, linear and total.
"""+raw('python3 test/verification/count.py','\n'.join(l for l in read('count').splitlines() if l.startswith('COUNT')))+raw('python3 test/verification/fixed.py','\n'.join(l for l in read('fixed').splitlines() if re.fullmatch('[a-z]+ [0-9]+',l)))+"""
Each additional level at --O0 costs one Poseidon(2) with 243 nonlinear and 522 linear rows, one bit check, one shared swap product, two hash argument assignments, one result assignment and two parent path connections. Thus 765 + 2 + 3 + 2 = 772. No second hash or second mux. Membership(1) also happens to cost 772 because it includes two endpoint copies. Membership(2) minus Membership(1) is 770 before the two parent connections. See circuits/transact.circom:20–39,78–84.

| Fixed block | Rows |
|---|---:|
| Nonzero secret and key |771|
| Input commitment with three arguments |1171|
| Nullifier with equality |935|
| Two output commitments with equalities |2344|
| Four wired uint64 checks |264|
| Conservation |1|
| Recipient range, zero agreement and both squares |171|
| Path endpoints including leaf and root connections |4|
| Total |5661|

8 levels give 5661 + 6176 = 11837. 20 give 5661 + 15440 = 21101. The other builds give 14925 and 18013. Optimizers remove many linear rows. They change the measured relation representation, and equivalence and public binding under those flags are UNVERIFIED. No redundant hash was measured. Keeping --O0 follows the experiment specification, so no circuit patch is proposed.
"""
report+="""
## C. Static checks and coverage

Solhint 6.2.5 was installed separately in .tools/lint after registry DNS failure. The ordinary contracts stage does not search that location. See lint-install, lint-retry, lint and [all 149 individual classifications](../bench/raw/"""+r.name+"""/triage.md). Six constructor visibility warnings are false positives. The other 143 are informational (119 NatSpec, ten naming, one file organization, nine event indexing, three inclusive comparisons, one increment). The instrumented compiler's three view suggestions on VerifierGasProbe.sol:11,16,20 are informational for each probe, since these are transaction entry points. Circomspect, Slither and underconstraint solvers were outside the permitted vulnerability-discovery scope. No installation failure is claimed.
"""+raw(".tools/lint/node_modules/.bin/solhint 'contracts/**/*.sol'",next(l for l in read('lint').splitlines() if '149 problems' in l))+raw('npx hardhat coverage',read('coverage'))+"""
Fallback uses the pinned Hardhat EDR statement instrumentation and Hardhat line processor on a separate in-memory compiler input. The following union includes the two instrumented integration runs only. Coverage is by source file. A partially hit line may be listed as uncovered. Interface declarations have no meaningful percentage. See lines, cov-groth16 and cov-plonk. Hardhat coverage-manager.js:171 explicitly says EDR lacks branch data.

| Source | Lines | Branches | Uncovered lines |
|---|---:|---|---|
"""
for row in read('lines').splitlines():
 file,s=row.split(' ',1)
 if not s.startswith('{'):
  report+=f'|{file}|N/A|N/A|None executable|\n'
  continue
 stats=json.loads(s)
 n=len(stats['executed'])
 miss=stats['unexecuted']
 total=n+len(miss)
 report+=f"|{file}|{n}/{total} ({100*n/total:.2f}%)|UNVERIFIED|{', '.join(map(str,miss))}|\n"
report+="""
## D. Existing circuit evidence

Seed stage-two. The existing depth-8 assertions are shown below. For the first two rows and uint64 maximum, success means witness generation and R1CS acceptance. The two fixed-witness checks require R1CS rejection after changing a public wire while retaining internal wires. The negative group expects witness-generation rejection. The final encoding check is a JavaScript guard. See test/transact.mjs:12–92. These observations do not imply proof rejection for every modified signal.
"""+raw('make circuit-test; grep result "$R/build1/tests-8.log"',read('circuit1')+'\n'+read('build1/status.json')+'\n'+'\n'.join(l for l in read('build1/tests-8.log').splitlines() if '"result"' in l))+"""
| Requested group | Observed behavior | Remaining UNVERIFIED |
|---|---|---|
|1|Index 2 rejected|−1 and p−1|
|2|First sibling increment and reversed direction rejected|Top sibling, another path|
|3|Root increment rejected|Empty and other-depth roots|
|4|Changed sk and incremented nullifier rejected|Separate rho and domain cases|
|5|Balanced hashes for 100 versus 30 + 71 rejected|Other direction and independent input changes|
|6|Input 2^64 rejected. Each output and payout at p−1 rejected in field-balanced cases|Remaining per-value matrix|
|7|Fixed-wire checks above, swapped recipient rejected in integration|Independent proof verification on both edited vectors|
|8|All-zero amounts accepted with a populated fixture, seed zero-01. Max test also permits one zero output|Griefing consequences|
|9|Zero amount does not establish an empty commitment|Empty-leaf satisfiability|
|10|Single input per relation (circuits/transact.circom:50–55,74–84)|Two inputs in one proof inapplicable|

All seven public wires appear in the exported depth-8 --O0 R1CS. Row numbers are zero based. See hashes for all depths and signed coefficients.

|Wire|Signal|circuits/transact.circom lines|Rows|Use|
|---|---|---|---|---|
|1|root|84|28|Membership result|
|2|nullifier|72|7|Hash equality|
|3|outCommitment1|90|32|First leaf|
|4|outCommitment2|95|36|Second leaf|
|5|publicOut|104–105,111|40,41,43|Range, balance, zero test|
|6|recipient|108,112,117|42,44,46|Address range, zero test, square|
|7|poolContext|118|47|Square only|

Neither square determines the intended external value. The pool separately checks its context (ShieldedPool.sol:70). No public wire is absent.
"""+raw('python3 test/verification/audit.py','\n'.join(read('hashes').splitlines()[1:10]))+"""
## E. Hashes, domains and encoding

Seed zkp-verify-01. Each arity uses 200 random vectors, six boundary vectors and 200 domain-prefixed vectors. Boundaries include 0, 1, p−1 and 2^64 with its immediate neighbors. compare2 records every input and all three outputs. No mismatch observed. The deployed bytecode comes from circomlibjs, so the EVM implementation shares provenance with the JS reference. Arity three is a test-only deployment. Production uses two and four. The initial CommonJS loader error in compare was resolved by scoping generated calculators as CommonJS.
"""+raw('node --experimental-strip-types test/verification/compare.mjs "$B"','\n'.join(l for l in read('compare2').splitlines() if l.startswith('MATCH')))+"""
Key = 1, note = 2, nullifier = 3 (circuits/transact.circom:13,66,69 and scripts/fixture.ts:34–35,43–44,59–61). Only note = 2 appears on-chain (ShieldedPool.sol:10,55). Context is keccak256 of ABI-encoded chain ID and address reduced modulo FIELD. The fixture uses a synthetic address.

Both depth-8 pools matched all eight zero subtrees and every root from 0 through 100 including 1, 2, 3, 7 and 8. The independent reference is **JavaScript** (test/integration-tree.mjs), while the TS fixture uses the same paired order at scripts/fixture.ts:47–54. Direction 0 means current node on left, 1 on right. See circuits/transact.circom:30–36, IncrementalMerkleTree.sol:62–71 and the accepted index-one fixture. A standalone 100-insertion TS run is UNVERIFIED.

The entry point takes uint256[7]. There is no separate bytes32 argument there. ShieldedPool.sol:52,63–65 checks field bounds. The baseline exercised p at each public position. General alias rejection beyond these cases is UNVERIFIED.

## F. Contract behavior

New tests in test/verification/state.mjs use seed settlement-01. Each backend runs 200 five-step sequences from reset snapshots. Two seeded deposits fund two independent spends. A third deposit with a fresh random amount is shuffled with the transfer and withdrawal. The same two valid proofs per backend are reused after reset. This samples order and deposit amounts, with fixed spend amounts and no claim of 200 independent proof pairs. Proof-system blinding remains native. For each step the test checks the current root against the reference, root membership, index, pool balance against net deposits and unspent notes, accumulated spent flags and one event with exact arguments and topics. Each spend checks its prior root and nullifier too.
"""+''.join(raw('bash test/verification/state.sh "$B" '+m,'\n'.join(read('state-'+m).splitlines()[-2:])) for m in ['groth16','plonk'])+"""
Deposit(index indexed, commitment indexed, value, root). Transacted(nullifier indexed, firstIndex, outCommitment1, outCommitment2, publicOut, recipient indexed, root). See ShieldedPool.sol:27–29. No explicit sk, rho, path or private output amount in either event. Amounts at the boundary, recipient, indices, commitments, roots and nullifiers are public. Calldata and correlations are outside that event check.

Existing tests cover the Section A cases, including reuse, a changed recipient, second pool, payout failure, callback deposit, ring membership at 31 publications and eviction at 32, full depth-8 capacity and preflight rejection with one slot. test/integration.mjs:120–129,144–159 compares pool balance, selected spent flags, frontier, history, index, root, recipients and empty logs on mined reverts. It does not enumerate the entire mapping. A preflight check does not demonstrate a partial write followed by rollback.

UNVERIFIED additions include the rest of F1–4, positive spend exactly on the history edge, additional payout and callback cases, deposit boundary/duplicate cases, forced second-write failure and an exhaustive event privacy property. No expanded adversarial suite was created.

## G. Mutation inventory

No mutant was created or executed. A missing run gives no survival or detection evidence. No edited file location or killing test exists. No production changes were applied.

"""+mutations+"""
## H. Reproducibility

Fresh local clone in /tmp/zkp-verification-clean with PDFs excluded from checkout. Baseline used copied dependencies. The clone's initial install logged an npm failure, then an approved network retry installed dependencies. Circom was built from the README target. Build 2 used the original tool binary on PATH while that install ran. Build 3 used the clone's freshly built compiler. All three output directories were new. Native solc 0.8.28 was supplied on PATH. Manual README instructions omit make native-solc. The integration and contracts stages used the existing development manifest and keys in the verification worktree. Fresh ceremony, proof artifact reproduction from scratch and zkey comparison are UNVERIFIED. Independent randomized contributions can change keys. No observed difference is claimed.
"""+raw('make install',read('install'))+raw('make circom; make env; make circuit-test',read('compiler').splitlines()[-1]+'\n'+read('env3')+'\n'+read('circuit3')+'\n'+read('build3/status.json'))+raw('make contracts',read('contracts-stage'))+"""
Columns are depth, constraints, SHA-256 R1CS, SHA-256 WASM, comparison. The final diff checks include both hashes.
"""+raw('python3 test/verification/audit.py | grep MATCH','\n'.join(l for l in read('hashes').splitlines() if ' MATCH' in l))+raw('for d in 8 12 16 20; do diff -s "$R/build1/build-$d.json" "$R/build3/build-$d.json"; done',read('clean-diff'))+raw('git ls-files | xargs du -h | sort -h | tail',read('sizes'))+"""
No matching tracked key, .env or proof artifact filenames and no hits for the limited private-key/token patterns (files, env-paths, secret-paths). Size inventory is filesystem allocation. No guarantee about other encodings, prior revisions or ignored files.

## I. Honest limits

These are local examples on a Cancun simulator with synthetic notes, tiny anonymity sets, deterministic fixture data and development-only setup. No formal soundness, completeness, cryptographic privacy, trustworthy ceremony, production security or universal accounting invariant is established. No relayer, private fee mechanism, off-chain note delivery, metadata or timing protection was verified. Deposit and withdrawal values are public. Transaction timing and address linkage may reveal associations. No real depth-20 fill, public network, reorg, censorship, chain-fork isolation or adversarial ordering study. Shared library lineage limits independence. No deployment recommendation follows.
"""
report=report.replace('A standalone 100-insertion TS run is UNVERIFIED.', 'An independent TypeScript rebuild from seed using fixture-style paired levels also matched the empty tree, all zero subtrees and all six requested checkpoints for each backend. See ts.').replace('Circomspect, Slither and underconstraint solvers','Generated PLONK Verifier.sol:133 at depths 8, 12, 16 and 20 has an informational unused parameter warning in each build. Assembly reads calldata directly, so the named proof parameter is unused by Solidity. Circomspect, Slither and underconstraint solvers')
report+=raw('git diff main --stat; diff -s "$R/main.before" "$R/main.after"',read('unchanged'))+'The tracked diff was empty before saving these additions. New docs, tests and raw evidence are separate. The main checkout and its pre-existing untracked paths were left in place.\n'
end="""
## Unverified items and why

- Expanded malicious-witness, attack, security mutation, solver and vulnerability discovery work was excluded. No CAUGHT or NOT CAUGHT verdict is available. Sections D–G specify remaining cases.
- The installed EDR reports lines only. Branch coverage is unavailable. No settlement test ran at 12 or 16. Hash agreement does not establish universal input canonicality.
- The fresh clone reproduced circuit artifacts. The proof runs used the provided development keys, so fresh setup and key comparisons remain open. npm advisory applicability and complete secret absence are unverified.

## Commands to reproduce this report

From the verification worktree with the original manifest and its referenced build directory available. These commands use Bash. Use a new output directory for new runs. The report generator reads the archived evidence. The original clone used git clone --no-checkout followed by git sparse-checkout set --no-cone '/*' '!*.pdf' and git checkout before the README steps. No benchmark target is needed.

```bash
cd /tmp/zkp-verification
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH"
export R="$PWD/bench/raw/verification-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir "$R"
make install
make native-solc
make circom
make env
make circuit-test | tee "$R/circuit1"
C=artifacts/build/$(basename "$(tail -1 "$R/circuit1")")
cp -r "$(tail -1 "$R/circuit1")" "$R/build1"
make contracts
make integration-test | tee "$R/integration"
B=artifacts/build/$(basename "$(tail -1 "$R/integration" | cut -d' ' -f1)")
python3 test/verification/count.py > "$R/count"
python3 test/verification/fixed.py > "$R/fixed"
echo '{"type":"commonjs"}' > artifacts/build/counts/package.json
node --experimental-strip-types test/verification/zero.mjs "$C/8"
node --experimental-strip-types test/verification/compare.mjs "$B" > "$R/compare2"
node --experimental-strip-types test/verification/tree.ts "$R/compare2"
npm install --prefix .tools/lint --no-audit --no-fund solhint@6.2.5
.tools/lint/node_modules/.bin/solhint 'contracts/**/*.sol' > "$R/lint" 2>&1
node test/verification/coverage.mjs "$B" compile
for b in groth16 plonk; do
  bash test/verification/state.sh "$B" "$b" > "$R/state-$b"
  bash test/verification/coverage.sh "$b" > "$R/cov-$b" 2>&1
done
node test/verification/coverage.mjs . report "$R"/{groth16,plonk}.hits
# Repeat make circuit-test in the clean clone and copy its printed raw directory to "$R/build2".
python3 test/verification/audit.py
git ls-files | xargs du -h | sort -h | tail
git diff main --stat -- circuits contracts scripts
# Re-render the original archived results
R="$PWD/bench/raw/ARCHIVE" python3 test/verification/report.py
```
""".replace('ARCHIVE',r.name)
Path('docs/VERIFICATION_REPORT.md').write_text(report+end)
print(summary,findings,'## G. Mutation inventory',mutations,'## A. Integration checks from make integration-test',inventory,end,sep='\n\n')

