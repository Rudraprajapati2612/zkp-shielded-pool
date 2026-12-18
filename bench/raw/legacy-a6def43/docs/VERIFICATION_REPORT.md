| Section | Items checked (counting unit) | PASS | FAIL | UNVERIFIED |
|---|---|---|---|---|
| A | Named suite observations, both backends | 52 | 0 | 0 |
| B | Template and optimization compile combinations | 36 | 0 | 0 |
| C | Three static analyzers, instrumented coverage, uniqueness analyzer | 3 | 0 | 2 |
| D | Concrete assertions plus two universal claims | 35 | 0 | 2 |
| E | Three hash arities × 206 vectors | 618 | 0 | 0 |
| F | Distinct completed model sequences, both backends | 267 | 0 | 133 |
| G | Requested mutant executions | 0 | 0 | 21 |
| H | Eight file comparisons, inventory screen, clean proof pipeline, portability fixture | 9 | 1 | 1 |
| I | Limits and assumptions | — | — | — |

Counts use the units shown. The E and F counts cover vector and sequence checks respectively. Additional subcases and gaps are itemized below. A passing test establishes its observed predicate only.

## Findings

- **Low V-01 — Environment capture can stop every stage on an OS without VERSION_ID.** In `scripts/environment.py:38` the optional key is indexed directly. Calling `metadata()` with OS metadata containing only PRETTY_NAME and ID produced `KeyError: 'VERSION_ID'`. See `os-release.log`. Proposed fix: [optional-os-version.diff](proposed-fixes/optional-os-version.diff).
- **Low V-02 — The modified-proof integration check accepts any CALL_EXCEPTION.** At `test/integration.mjs:218` the expected selector is omitted. Line 150 permits any selector in that case. The mined transaction still checks receipt status, empty logs and rollback. The test alone cannot identify which component rejected the proof. See `inventory.log`; proposed test change in [modified-proof-reason.diff](proposed-fixes/modified-proof-reason.diff).
- **Info V-03 — Depth coverage differs between circuit and EVM tests.** `test/integration.mjs:190,257,262` selects 8 and 20. The suite recorded 24 named observations at 8 and two at 20 per backend. Report 12 and 16 as circuit/proving depths. No code change proposed.
- **Info V-04 — Withdrawals require two free tree slots.** `contracts/ShieldedPool.sol:74` reserves two slots before proof verification even for a payout. The depth-8 suite reported `one free slot rejects two outputs` and `full tree rejects deposit`. This limits liveness as the tree fills. Documented in the project's limitations. No contract change proposed.

## A. Baseline and test inventory

Initial main checkout, read-only inventory
```text
$ git rev-parse HEAD; git status --short --branch; node -v; npm -v; python3 --version; .tools/bin/{circom,solc} --version
a6def43deae2f62f2ff1cf5e1820072c8558c4a7
## main
?? artifacts/MANIFEST.json
?? bench/raw/circuit-2026-12-07T04-08-51.552673+00-00/
?? bench/raw/contracts-2026-12-07T04-09-07.317270+00-00/
?? bench/raw/contracts-2026-12-07T04-45-57.297781+00-00/
?? bench/raw/integration-2026-12-07T04-08-51.552673+00-00/
?? bench/raw/integration-2026-12-07T04-45-59.388386+00-00/
?? bench/raw/proving-2026-12-07T04-12-05.744902+00-00/
v22.22.2
10.9.7
Python 3.14.8
circom compiler 2.2.2
solc, the solidity compiler commandline interface
Version: 0.8.28+commit.7893614a.Linux.g++
```


Independent invocation using copies of the existing proving artifacts.
```text
$ make integration-test
PYTHONDONTWRITEBYTECODE=1 python3 scripts/integration_stage.py
bench/raw/integration-2026-12-07T05-20-52.595563+00-00 {'diagnostic': 'passed', 'groth16': 'passed', 'plonk': 'passed'}
```


| Integration test | Depth | Groth16 | PLONK |
|---|---|---|---|
| public deposit | 8 | passed | passed |
| unknown root | 8 | passed | passed |
| noncanonical word 0 | 8 | passed | passed |
| noncanonical word 1 | 8 | passed | passed |
| noncanonical word 2 | 8 | passed | passed |
| noncanonical word 3 | 8 | passed | passed |
| noncanonical word 4 | 8 | passed | passed |
| noncanonical word 5 | 8 | passed | passed |
| noncanonical word 6 | 8 | passed | passed |
| foreign pool context | 8 | passed | passed |
| unexpected transfer recipient | 8 | passed | passed |
| valid proof replayed at another pool | 8 | passed | passed |
| modified proof | 8 | passed | passed |
| modified output commitment | 8 | passed | passed |
| internal transfer after concurrent deposit | 8 | passed | passed |
| double spend | 8 | passed | passed |
| swapped withdrawal recipient | 8 | passed | passed |
| excess payout rejected during proving | 8 | passed | passed |
| failed ETH payout rolls back effects | 8 | passed | passed |
| withdrawal to public recipient | 8 | passed | passed |
| single guarded callback payout | 8 | passed | passed |
| expired history root | 8 | passed | passed |
| one free slot rejects two outputs | 8 | passed | passed |
| full tree rejects deposit | 8 | passed | passed |
| maximum depth membership and settlement | 20 | passed | passed |
| constructed maximum-depth final slot | 20 | passed | passed |

Each backend reported 26 successful named observations, zero failures and zero explicit skips. Some observations include several assertions. Excess payout is rejected during witness/proof creation and sends no transaction. The diagnostic is a separate simulated-hash, rejecting-verifier suite. Depths 12 and 16 have no baseline on-chain exercise. Full JSON console output, including transaction hashes, is in `baseline-integration/{groth16,plonk,diagnostic}.log`.

No .only or .skip appeared in the reviewed integration code. The conditional diagnostic early return at test/integration.mjs:204–208 deliberately omits proof acceptance. The general rejection helper at lines 148–151 checks CALL_EXCEPTION and checks a selector only when supplied. Line 232 and test/transact.mjs:88 check a class of witness failures via regex. IntegrationFixtures.sol:16 checks the callback error selector. scripts/integration_stage.py records exceptions and requires all three suites for overall success. See inventory.log.

At depth 20 the harness constructor sets nextIndex to capacity minus one and initializes the frontier with the zero subtrees (test/contracts/IntegrationFixtures.sol:30–36). The test deposits once, then submits another deposit that reverts. Neither deposit includes a proof. Both isolated chains used the same deterministic signer and produced the same signed final deposit transaction hash. The proof system is absent from that transaction. This does not exercise a million organic insertions.
```text
$ tail -1 baseline-integration/{groth16,plonk}.log
{"backend":"groth16","test":"constructed maximum-depth final slot","tx":"0x556a6a0ba326d75e00db8b346d00de93001f2a20d53bbd54b8b368d06acc2ce2","checkedNullifiers":[],"checkedRecipients":[],"result":"passed"}
{"backend":"plonk","test":"constructed maximum-depth final slot","tx":"0x556a6a0ba326d75e00db8b346d00de93001f2a20d53bbd54b8b368d06acc2ce2","checkedNullifiers":[],"checkedRecipients":[],"result":"passed"}
```


## B. Constraint accounting

Columns are optimization, template, nonlinear constraints, linear constraints, total. Each directory also contains the exact compiler command and its raw counts.
```text
$ RAW="$RAW" python3 test/verification/counts.py
O0 hash2 243 522 765
O0 hash3 264 667 931
O0 hash4 300 863 1163
O0 bits64 64 1 65
O0 bits160 160 1 161
O0 iszero 2 0 2
O0 note 300 868 1168
O0 level 245 527 772
O0 empty 0 2 2
O0 fixed 1831 3830 5661
O0 d8 3791 8046 11837
O0 d20 6731 14370 21101
O1 hash2 243 274 517
O1 hash3 264 341 605
O1 hash4 300 436 736
O1 bits64 64 1 65
O1 bits160 160 1 161
O1 iszero 2 0 2
O1 note 300 436 736
O1 level 245 276 521
O1 empty 0 0 0
O1 fixed 1830 1929 3759
O1 d8 3790 4137 7927
O1 d20 6730 7449 14179
O2 hash2 240 0 240
O2 hash3 261 0 261
O2 hash4 297 0 297
O2 bits64 64 0 64
O2 bits160 160 0 160
O2 iszero 2 0 2
O2 note 294 0 294
O2 level 242 0 242
O2 empty 0 0 0
O2 fixed 1800 0 1800
O2 d8 3736 0 3736
O2 d20 6640 0 6640
```


Production uses --O0 (scripts/circuit_stage.py:38). Each increment of D costs one hash (765 rows), index booleanity (1), a selector multiplication (1), two ordered hash input connections (2), copying the hash output (1), and two caller-to-path input connections (2), total 772. Membership(0) has two endpoint copies. Membership(1) costs 772 in isolation, a difference of 770 before the caller’s two wires. Only 245 of the 772 incremental rows are nonlinear.

The fixed subtotal is exactly 5,661: key derivation 767; nullifier 935; three note commitments and caller connections 3×1,171 plus two public output equalities; path endpoint and caller connections 4; four value ranges 264; address range 162; three IsZero components with input wires 9; their two output checks 2; conservation 1; public squares 2. Thus 5,661 + 8×772 = 11,837 and 5,661 + 20×772 = 21,101. Many copy/linear rows disappear at higher optimization. Changing optimization would require rechecking public binding, regenerating keys and restating the experimental configuration. No circuit change proposed.

## C. Static analysis and coverage


```text
$ circomspect -L node_modules -l INFO -s "$RAW/circomspect-project.sarif" circuits/transact.circom
circomspect: 15 issues found.
```



```text
$ solhint --config .solhint.json 'contracts/*.sol'
✖ 149 problems (0 errors, 149 warnings)
```



```text
$ for f in contracts/*.sol; do slither "$f" --solc .tools/bin/solc; done
contracts/VerifierGasProbe.sol analyzed (7 contracts with 102 detectors), 0 result(s) found
contracts/VerifierAdapters.sol analyzed (6 contracts with 102 detectors), 0 result(s) found
contracts/ShieldedPool.sol analyzed (10 contracts with 102 detectors), 9 result(s) found
contracts/Poseidon.sol analyzed (2 contracts with 102 detectors), 0 result(s) found
contracts/MockERC20.sol analyzed (1 contracts with 102 detectors), 0 result(s) found
contracts/IncrementalMerkleTree.sol analyzed (3 contracts with 102 detectors), 4 result(s) found
```


The per-diagnostic triage in [static-triage.tsv](../bench/raw/verification-20261207T052026Z/static-triage.tsv) includes each reported location, rule and justification, including repeated findings across compilation units. The Circomspect wrapper-only invocation skipped library-source findings. The direct project-source invocation is the authoritative one here.

Coverage CLI
```text
$ npx --no-install hardhat coverage
Error HHE3: No Hardhat config file found.

You can initialize a new project by running Hardhat with --init

For more info go to https://hardhat.org/HHE3 or run Hardhat with --show-stack-traces
```



```text
$ node test/verification/coverage.mjs
read original AST
instrument contracts/IncrementalMerkleTree.sol
instrument contracts/MockERC20.sol
instrument contracts/Poseidon.sol
instrument contracts/ShieldedPool.sol
instrument contracts/VerifierAdapters.sol
instrument contracts/VerifierGasProbe.sol
read instrumented AST
compile coverage bytecode
```


UNVERIFIED per-contract percentages, branches and uncovered-line lists. A missing coverage output cannot justify assigning zero coverage.


```text
$ run-picus "$RAW/O0/d8/main.r1cs"
/home/rudra2612/ZKP-Paper/verification/.tools/picus/run-picus: line 5: racket: command not found
```


Uniqueness remains UNVERIFIED. The initial source installation required a Racket runtime, and the package launcher used an absolute /usr/bin/racket. See picus-runtime.log and any retry logs.

## D. Circuit soundness tests

Expected rejection for each deliberately inconsistent input. The control and all-zero values are expected to succeed. The last four assertions use an existing proof and change only the public vector.
```text
$ node --experimental-strip-types test/verification/relation.mjs
seed verification-relation-v1
PASS control accepted
PASS nonbit index 2 rejected during witness generation
PASS nonbit index -1 rejected during witness generation
PASS nonbit index 21888242871839275222246405745257275088548364400416034343698204186575808495616 rejected during witness generation
PASS wrong sibling 0 rejected during witness generation
PASS wrong sibling 7 rejected during witness generation
PASS unrelated path rejected during witness generation
PASS changed root rejected during witness generation
PASS empty root rejected during witness generation
PASS different depth rejected during witness generation
PASS different key rejected during witness generation
PASS wrong rho in nullifier rejected during witness generation
PASS wrong nullifier domain rejected during witness generation
PASS inValue offset -1 rejected during witness generation
PASS inValue offset 1 rejected during witness generation
PASS out1 off by one rejected during witness generation
PASS inValue boundary 18446744073709551616 rejected during witness generation
PASS inValue boundary 18446744073709551617 rejected during witness generation
PASS inValue boundary 21888242871839275222246405745257275088548364400416034343698204186575808495616 rejected during witness generation
PASS out1Value boundary 18446744073709551616 rejected during witness generation
PASS out1Value boundary 18446744073709551617 rejected during witness generation
PASS out1Value boundary 21888242871839275222246405745257275088548364400416034343698204186575808495616 rejected during witness generation
PASS out2Value boundary 18446744073709551616 rejected during witness generation
PASS out2Value boundary 18446744073709551617 rejected during witness generation
PASS out2Value boundary 21888242871839275222246405745257275088548364400416034343698204186575808495616 rejected during witness generation
PASS publicOut boundary 18446744073709551616 rejected during witness generation
PASS publicOut boundary 18446744073709551617 rejected during witness generation
PASS publicOut boundary 21888242871839275222246405745257275088548364400416034343698204186575808495616 rejected during witness generation
PASS wrapped output sum rejected during witness generation
PASS all zero amounts accepted
PASS empty tree with ordinary note rejected during witness generation
PASS groth16 modified public word 5 verification false
PASS groth16 modified public word 6 verification false
PASS plonk modified public word 5 verification false
PASS plonk modified public word 6 verification false
```


Public interface in the actual depth-8 R1CS (zero-based row numbers).
```text
$ python3 test/verification/build-evidence.py
PASS 8 R1CS c227d08ba9d5111af83abd8407a983ee9604a22fefd9451274ba513080e49b9a WASM ed6f6ec83fb37e55113956e0c9ba63f8ccd562b108a8ab33946525d01019729c
PASS 12 R1CS 9efc080c021053f27f16757db6f2cd93bb84215ab98631e8300187e0ef2859da WASM 6274e80105fdf10ca463f1d35e9b5acb08964981754c07f72408d6dfd13899cd
PASS 16 R1CS e2c731cfbf99ed1497af2f006e8bb3dd7eb505e3e09759287eae7976f17df8a1 WASM ceb0f068848bb8d383cba748530ee11775173a9b4bc53c11a04be1522062916f
PASS 20 R1CS 9d408d1ac2b661867aa8068770dab6147cfae923751f2ade40cd7d3ff4f49216 WASM c05ae3f98cc14bee6c01c6d6f332564dfaa4c6a65fe00ed2c8b4348bdadd607c
PUBLIC root wire 1 constraint rows (zero-based) [28]
PUBLIC nullifier wire 2 constraint rows (zero-based) [7]
PUBLIC outCommitment1 wire 3 constraint rows (zero-based) [32]
PUBLIC outCommitment2 wire 4 constraint rows (zero-based) [36]
PUBLIC publicOut wire 5 constraint rows (zero-based) [40, 41, 43]
PUBLIC recipient wire 6 constraint rows (zero-based) [42, 44, 46]
PASS square recipient [46]
PUBLIC poolContext wire 7 constraint rows (zero-based) [47]
PASS square poolContext [47]
```


Root binds the path result, nullifier binds Poseidon(3), and both output words bind commitments. Public payout participates in conservation, range and recipient rules. Recipient participates in address range, zero-payout matching and its square. Context appears only in the context-square row. The deployed pool separately checks context identity. A changed-vector rejection is evidence about an existing proof, whereas a free choice of recipient/context at proof creation is intended. Dropping the recipient square would still leave its other constraints.

Range cases intentionally preserve balance when possible; some fixtures have two out-of-range fields, so their rejection alone cannot attribute failure to one range component. Zero-value notes are allowed. Same-owner, same-rho notes share a nullifier because value and tree index are absent from its derivation. General griefing resistance is UNVERIFIED. An ordinary note with an empty-tree path was rejected; universal nonexistence of a Poseidon preimage of zero is UNVERIFIED. Double-spending two inputs within a proof is inapplicable: the relation has a single input.

## E. Hashes and encodings

Six boundary vectors plus 200 deterministic pseudorandom vectors per arity.
```text
$ node test/verification/hash-tree.mjs
seed verification-hashes-v1
PASS 2 206 three-way vectors pool arity
PASS 3 206 three-way vectors supplemental arity, outside pool
PASS 4 206 three-way vectors pool arity
PASS empty root and all eight empty subtrees
PASS root and deposit event 1 5506665690663406568596645419000738563546854007296023911726698249790040028139
PASS root and deposit event 2 10353579082677361060894301658623753943203057099963861922678634646643741922732
PASS root and deposit event 3 507452591963781421421085202982573478646946397457430798579187656803943663985
PASS root and deposit event 7 1541831185913519577764984596971503130093341473159400097560550517755607447447
PASS root and deposit event 8 20965441298118564388320900466254583728166797227731243992269821242505961285504
PASS root and deposit event 100 21197478385003738093628223410349023801195899662386742200942060019747539568159
```


The EVM layer uses circomlibjs-generated bytecode. Arity 3 was deployed as a supplemental hash harness; the pool uses only arities 2 and 4. Domain tags are owner key 1, note 2, nullifier 3, and no tag for Merkle nodes. The contract implements only the note tag (ShieldedPool.sol:10,55). The circuit and fixture implement all three. See circuits/transact.circom:12,66,69 and scripts/fixture.ts:36–38,62–64. Bit 0 places the current node on the left, bit 1 on the right; proofs with the TypeScript fixture and EVM root comparisons exercise this. The 100-prefix reference tree is JavaScript (test/integration-tree.mjs), not an independent general-purpose TypeScript tree. Pool calldata consists of uint256 words. Canonicality checks compare each public scalar and deposit field against p before use. The deployed pool exposes no separate bytes32 decoding API.

## F. Settlement and stateful tests


```text
$ python3 test/verification/run-extra.py groth16
PASS model sequence 199
```
Distinct completed sequence IDs: 200. See model-groth16.log for individual transactions, boundary cases and reasons enforced by the harness.


```text
$ python3 test/verification/run-extra.py plonk
PASS model sequence 66
```
Distinct completed sequence IDs: 67. See model-plonk.log for individual transactions, boundary cases and reasons enforced by the harness.

The seeded model chooses among four proof-ready pairs of funded notes per backend. It varies deposit amounts, intervening deposits, and the order of a transfer and withdrawal. It reuses proofs across independent EVM snapshots. After each accepted operation it checks escrow against deposits minus payouts, unspent note balances and an independent Merkle root. It tracks used nullifiers, and settlement additionally checks on-chain spent status. Transaction proof randomness is supplied by snarkjs; fixture and action choices are deterministic.

The new suites include all seven public words at p, p+1, and 2^256−1, duplicate deposits, zero and oversized deposits, noncanonical owner/rho, an actual settlement at the oldest retained root and rejection one step beyond. Rejection checks snapshot pool ETH, root history, next index, frontier, recipients and selected nullifiers. The original suite separately covers same-proof replay, changed recipient, second pool, rejecting recipient, guarded deposit callback and small-tree exhaustion. A preflight capacity rejection does not exercise an injected failure during the second append.

Event ABI: Deposit(index indexed, commitment indexed, value, root); Transacted(nullifier indexed, firstIndex, outCommitment1, outCommitment2, publicOut, recipient indexed, root). No secret key, private note split, input position or Merkle path is an event field. Deposits and payouts are public, and timing, submitter and repeated values permit linkage.

UNVERIFIED unless supplemental logs below explicitly record them: all adjacent swaps; cross-backend proof substitution; bit-flip matrix; independent valid payout above escrow; gas-exhausting and transact-reentrant recipient fixtures; rollback after an injected second-append failure. A conservation-respecting proof-backed withdrawal above honest escrow is outside the ordinary reachable model.

## G. Mutation matrix

| ID | File and line | Requested change | Observed failing tests | Result |
|---|---|---|---|---|
| M1 | ShieldedPool.sol:73 | Remove nullifier reuse check | — | UNVERIFIED |
| M2 | ShieldedPool.sol:71 | Remove root membership check | — | UNVERIFIED |
| M3 | ShieldedPool.sol:64 | Remove public field bound | — | UNVERIFIED |
| M4 | ShieldedPool.sol:75 | Omit recipient at verifier boundary | — | UNVERIFIED |
| M5 | ShieldedPool.sol:75 | Reorder public signals | — | UNVERIFIED |
| M6 | ShieldedPool.sol:77–85 | Move payout before effects | — | UNVERIFIED |
| M7 | ShieldedPool.sol:40,51,62 | Remove shared guard | — | UNVERIFIED |
| M8 | ShieldedPool.sol:79–80 | Omit one output | — | UNVERIFIED |
| M9 | ShieldedPool.sol:77 | Omit spent write | — | UNVERIFIED |
| M10 | IncrementalMerkleTree.sol:48 | Alter ring search boundary | — | UNVERIFIED |
| M11 | ShieldedPool.sol:70 | Omit context check | — | UNVERIFIED |
| M12 | ShieldedPool.sol:51–55 | Accept caller commitment | — | UNVERIFIED |
| C1 | transact.circom:105 | Remove value conservation | — | UNVERIFIED |
| C2 | transact.circom:98,102 | Drop first output range | — | UNVERIFIED |
| C3 | transact.circom:97,101 | Drop input range | — | UNVERIFIED |
| C4 | transact.circom:30 | Drop branch booleanity | — | UNVERIFIED |
| C5 | transact.circom:72 | Drop nullifier equality | — | UNVERIFIED |
| C6 | transact.circom:65–67,76 | Drop owner key derivation | — | UNVERIFIED |
| C7 | transact.circom:66 | Change domain | — | UNVERIFIED |
| C8 | transact.circom:117 | Drop recipient square | — | UNVERIFIED |
| C9 | transact.circom:84 | Drop root equality | — | UNVERIFIED |

No caught/surviving classification is inferred from source or negative tests. The requested campaign removes settlement and proof safeguards and asks for tailored adversarial reproductions against weakened variants. That portion was not executed. A non-execution is not a surviving mutant.

## H. Reproducibility and repository hygiene

Both clean circuit compilations read the same pinned compiler version and dependency versions. One tree used copied dependencies after an esbuild sandbox error. A second fresh clone completed make install with registry access. It initially used a copied compiler for the independent circuit rebuild. Reinstalling over that unmanaged binary yielded the error below. The README toolchain paragraph also omits the separate make native-solc target required on a host without the pinned native compiler.

Pinned compiler collision
```text
$ make circom
error: binary `circom` already exists in destination
Add --force to overwrite
make: *** [Makefile:13: circom] Error 101
```


Second clone npm install
```text
$ make install
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 293 packages, and audited 294 packages in 23s

88 packages are looking for funding
  run `npm fund` for details

29 vulnerabilities (14 low, 5 moderate, 10 high)

To address issues that do not require attention, run:
  npm audit fix

To address all issues (including breaking changes), run:
  npm audit fix --force

Run `npm audit` for details.
npm notice
npm notice New major version of npm available! 10.9.7 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
```


Working-tree filename, key header and size screen
```text
$ git ls-files -z | xargs -0 du -h | sort -h | tail; git ls-files and git grep filename/header checks
12K	bench/analysis/benchmark-2026-12-06T18-53-43.848061+00-00/measurements.pdf
12K	bench/analysis/benchmark-2026-12-06T18-54-07.012353+00-00/measurements.pdf
12K	scripts/bench/chain.mjs
12K	scripts/benchmark.py
12K	scripts/proving_stage.py
12K	scripts/sepolia.mjs
16K	test/integration.mjs
20K	SPEC.md
84K	scripts/offline-tools/package-lock.json
160K	package-lock.json
no matching tracked filenames
no matching private-key header
```


The largest tracked file reported was package-lock.json at 160 KiB. This checks tracked files and recognizable key formats; absence of all possible secrets and all historical secrets is unverified. No benchmark or PDF generation was invoked.


```text
$ make prove && make contracts && make integration-test (independent clean clone)
No completed independent setup recorded.
```


Setup keys depend on ceremony randomness. Actual cross-setup key comparisons require two completed manifests.

## I. Honest limits

Local functional evidence provides neither formal soundness nor operational anonymity. The development setup is unsuitable for real funds. Deposits reveal the sender, amount, owner public key and rho. Withdrawals reveal payout and recipient. Events, calldata, gas payer and timing remain observable. The local anonymity set is small. No relayer or authenticated off-chain note-delivery mechanism was tested. Key/nonce reuse and exhaustion of the tree can lock value. A busy pool can evict a usable root. Reentrancy resistance outside exercised callbacks, correctness of external cryptographic dependencies, max-depth organic capacity and behavior on public networks remain open. No comparative performance conclusion is in scope.

## Unverified items and why

Mutation outcomes, universal security claims and the additional adversarial scenarios identified in F have no execution evidence. See C and H for the actual coverage, solver and independent-setup outcomes.

## Commands to reproduce this report

From the isolated checkout on the pinned Node version, build the project with `make install`, `make native-solc`, `make circom`, `make circuit-test`, `make prove`, then `make integration-test`. Use a new raw directory per run.

```bash
export RAW=bench/raw/verification-$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$RAW"
export SUITE=$(ls -t artifacts/build/integration-*/suite.json | head -1)
python3 test/verification/counts.py > "$RAW/counts.log"
printf '%s\n' '{"type":"commonjs"}' > "$RAW/O0/package.json"
node --experimental-strip-types test/verification/relation.mjs > "$RAW/relation.log"
node test/verification/hash-tree.mjs > "$RAW/hash-tree.log"
python3 test/verification/run-extra.py groth16 plonk
node test/verification/coverage.mjs > "$RAW/coverage-equivalent.log" 2>&1
```
To rerender this evidence set, retain its raw directory layout and run `RAW=bench/raw/verification-20261207T052026Z python3 test/verification/report.py`.
