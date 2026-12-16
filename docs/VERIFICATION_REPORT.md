|Section|Items checked|PASS|FAIL|UNVERIFIED|
|---|---|---:|---:|---:|
|A|Named integration results|52|0|0|
|A|Three-flag public file comparisons|16|0|0|
|B|Recovered --O2 builds and digests|4|0|0|
|Binding|Nontrivial Groth16 public IC points, four keys|28|0|0|
|Binding|Original proofs, both operations and backends|16|0|0|
|Binding|One-word changes rejected, seven per proof|112|0|0|
|C|Solhint and three excluded analysis categories|1|0|3|
|D|Existing circuit assertions, zero fixture, remaining case matrix|89|0|1|
|G|Requested mutation runs|0|0|21|

## Findings

- **Low V01** The modified-proof case uses a generic call exception at test/integration.mjs:148–150,218. The logged rejection and rollback leave the selector unverified. [Documentation proposal](proposed-fixes/inventory.diff).
- **Info V02** The verification wrapper selected --O2. The default at scripts/circuit_stage.py:37 and SPEC.md:45 remains --O0. The difference is intentional for this run. No default change proposed.
- **Info V03** Only 8 and 20 had on-chain tests. The final-slot case uses LastSlotPool (test/integration.mjs:257–264 and test/contracts/IntegrationFixtures.sol:29–36). [Documentation proposal](proposed-fixes/inventory.diff).

## Verification recovery • --O2

Original checkout zkp-shielded-pool is on main at a6def43 with 230 staged paths. Worktree zkp-shielded-verification is on verification at b93b589. Only the three recovered raw directories were untracked. [Previous report](VERIFICATION_REPORT_O0.md) covers the earlier build.

## Recovery audit

- [Circuit logs](../bench/raw/circuit-2026-12-16T07-56-51.814398+00-00) and matching R1CS, WASM, wrapper and symbol hashes at 8, 12, 16, 20. Existing suite recorded 22 successes per depth. This is the prior run of scripts/circuit_stage.py with --O2 selected in memory. The checked-in default remains --O0.
- [Partial proof logs](../bench/raw/proving-2026-12-16T07-57-22.844105+00-00) show depth-8 Groth16 transfer and withdrawal plus PLONK transfer verified with all seven public-vector checks. The depth-8 PLONK withdrawal log was empty, with no associated exit record or proof. No diagnosis of the interruption is possible from it.
- [Partial comparison](../bench/raw/verification-20261216T075617Z-O2/public/) has seven --O1 public files. No comparison.txt, baseline.log, new manifest or --O2 integration status existed. Despite zero exit markers, all those outcomes were UNVERIFIED. The three markers did not establish completion.
- test/proof-signals.mjs already checked seven individual changes at proving. Integration had no IC check or binding step. No additional --O2 analysis, expanded witness matrix or mutation runs were found.
- Socket inspection first returned "Operation not permitted" and then "no server running on /home/rudra2612/ZKP-Paper/zkp-shielded-verification/.cache/verification/tmux.sock". See [inspection](../bench/raw/verification-20261216T081243Z-recovery/inspection.log) and [recovery output](../bench/raw/verification-20261216T081243Z-recovery/recovery.log).

```text
$ cat bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/status.json
{"status":"passed"}
$ grep -c '"result":"pass"' bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-*.log
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-12.log:22
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-16.log:22
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-20.log:22
bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/tests-8.log:22
```

## A. Recovered integration and comparison

[New proof logs](../bench/raw/proving-2026-12-16T08-16-19.830148+00-00/) · [Integration logs](../bench/raw/integration-2026-12-16T08-27-04.737747+00-00/) · [Comparison hashes](../bench/raw/verification-20261216T081243Z-recovery/comparison.txt) · [Recovery scripts](../bench/raw/verification-20261216T081243Z-recovery/)

The resumed run used the prior --O2 artifacts. The existing depth-8 keys and three complete proofs were reused and their public bindings rechecked. Only missing proofs and setups were generated. The development transcript matched its manifest SHA-256. Fixture seed stage-two, with native setup and proof randomness. The --O0 files came from the existing manifest. Seven --O1 public files were recovered and nine newly generated. All 16 three-way comparisons were byte-identical for the same inputs, four depths, both backends and both operations. No observed public-signal difference.

```text
$ python3 "$N/vectors.py" check "$R" "$N"
8 groth16 transfer MATCH 39d805a97ffbb5763f1cc363562bfef7a1f3d833584555115cddcdfe9521ea8a 39d805a97ffbb5763f1cc363562bfef7a1f3d833584555115cddcdfe9521ea8a 39d805a97ffbb5763f1cc363562bfef7a1f3d833584555115cddcdfe9521ea8a
…
20 plonk withdrawal MATCH 35229f9d95f6daeccd97bd90a426c719bbdf15d7f89c62fa8f3bc7f0e29992f8 35229f9d95f6daeccd97bd90a426c719bbdf15d7f89c62fa8f3bc7f0e29992f8 35229f9d95f6daeccd97bd90a426c719bbdf15d7f89c62fa8f3bc7f0e29992f8
```

```text
$ make integration-test
PYTHONDONTWRITEBYTECODE=1 python3 scripts/integration_stage.py
bench/raw/integration-2026-12-16T08-27-04.737747+00-00 {'diagnostic': 'passed', 'groth16': 'passed', 'plonk': 'passed'}
```

```text
$ grep "modified proof" bench/raw/integration-2026-12-16T08-27-04.737747+00-00/groth16.log
{"backend":"groth16","test":"modified proof","tx":"0x1f35dba85f8263672e945aac64f69d494d861c2e3b6ad51ce414aa9dcfdf9165","checkedNullifiers":["10508686131255265339201673221504403571945008930789719459797677895509211618088"],"checkedRecipients":[],"result":"passed"}
```

For each backend, 26 recorded successes, zero failures, zero skips. Of these, 23 ran on-chain at depth 8, two on-chain at 20 and one during proving at 8. The diagnostic is separate. The final-slot deposit has no proof. The matching hashes arise on independent deterministic local chains with matching transaction inputs. No signed envelope was captured independently.

|Test|Depth|Scope|Groth16|PLONK|
|---|---:|---|---|---|
|public deposit|8|chain|passed|passed|
|unknown root|8|chain|passed|passed|
|noncanonical word 0|8|chain|passed|passed|
|noncanonical word 1|8|chain|passed|passed|
|noncanonical word 2|8|chain|passed|passed|
|noncanonical word 3|8|chain|passed|passed|
|noncanonical word 4|8|chain|passed|passed|
|noncanonical word 5|8|chain|passed|passed|
|noncanonical word 6|8|chain|passed|passed|
|foreign pool context|8|chain|passed|passed|
|unexpected transfer recipient|8|chain|passed|passed|
|valid proof replayed at another pool|8|chain|passed|passed|
|modified proof|8|chain|passed|passed|
|modified output commitment|8|chain|passed|passed|
|internal transfer after concurrent deposit|8|chain|passed|passed|
|double spend|8|chain|passed|passed|
|swapped withdrawal recipient|8|chain|passed|passed|
|excess payout rejected during proving|8|proving|passed|passed|
|failed ETH payout rolls back effects|8|chain|passed|passed|
|withdrawal to public recipient|8|chain|passed|passed|
|single guarded callback payout|8|chain|passed|passed|
|expired history root|8|chain|passed|passed|
|one free slot rejects two outputs|8|chain|passed|passed|
|full tree rejects deposit|8|chain|passed|passed|
|maximum depth membership and settlement|20|chain|passed|passed|
|constructed maximum-depth final slot|20|chain|passed|passed|

## B. Recovered R1CS counts

```text
$ head -1 bench/raw/circuit-2026-12-16T07-56-51.814398+00-00/compile-8.log
/home/rudra2612/ZKP-Paper/zkp-shielded-verification/.tools/bin/circom artifacts/build/circuit-2026-12-16T07-56-51.814398+00-00/8/main.circom -l circuits -l node_modules --O2 --r1cs --wasm --sym -o artifacts/build/circuit-2026-12-16T07-56-51.814398+00-00/8
```

|Depth|Constraints|Wires|Public inputs|
|---:|---:|---:|---:|
|8|3736|3750|7|
|12|4704|4722|7|
|16|5672|5694|7|
|20|6640|6666|7|

R1CS counts and PLONK gate counts use different units. At depth 8 the setup logs show 46,790 PLONK constraints for --O2 and 10,094 for --O1. Neither count measures proving performance.

```text
$ grep "Plonk constraints" bench/raw/verification-20261216T075617Z-O2/compare.log bench/raw/proving-2026-12-16T07-57-22.844105+00-00/8-plonk-setup.log
[INFO]  snarkJS: Plonk constraints: 10094
[INFO]  snarkJS: Plonk constraints: 46790
```

## Permanent binding checks

Makefile makes binding-test a prerequisite of integration-test. test/verification/bindings.mjs checks the SHA-256 of every verification key, fixture, signal file and proof it reads. test/proof-signals.mjs checks the public order, protocol, input count and Groth16 IC length. It requires normalized finite points for positions 1–7 and verifies the original before changing each word by one modulo the scalar field with the proof held fixed. The existing CLI uses this same function.

All four keys have eight IC entries including the constant. Both operations were checked on both backends at each depth. These are native verification checks, separate from on-chain settlement. The unchanged settlement recipe ran in item 1. The new prerequisite ran separately against that manifest. The dry run below checks the dependency order only. Invoking scripts/integration_stage.py directly bypasses the Make prerequisite.

[Full binding output](../bench/raw/verification-20261216T081243Z-recovery/bindings.log)

```text
$ make -n integration-test
node test/verification/bindings.mjs
PYTHONDONTWRITEBYTECODE=1 python3 scripts/integration_stage.py
```

```text
$ make binding-test
node test/verification/bindings.mjs
{"run":"proving-2026-12-16T08-16-19.830148+00-00","depth":8,"mode":"transfer","backend":"groth16","verified":true,"order":["root","nullifier","outCommitment1","outCommitment2","publicOut","recipient","poolContext"],"rejectedMutations":["root","nullifier","outCommitment1","outCommitment2","publicOut","recipient","poolContext"],"finiteIC":7}
…
{"run":"proving-2026-12-16T08-16-19.830148+00-00","depth":20,"mode":"withdrawal","backend":"plonk","verified":true,"order":["root","nullifier","outCommitment1","outCommitment2","publicOut","recipient","poolContext"],"rejectedMutations":["root","nullifier","outCommitment1","outCommitment2","publicOut","recipient","poolContext"]}
```

```text
$ node test/proof-signals.mjs groth16 artifacts/build/circuit-2026-12-16T07-56-51.814398+00-00/8/transfer.json artifacts/build/proving-2026-12-16T08-16-19.830148+00-00/8/groth16/{transfer-public,vkey,transfer-proof}.json
{"backend":"groth16","verified":true,"order":["root","nullifier","outCommitment1","outCommitment2","publicOut","recipient","poolContext"],"rejectedMutations":["root","nullifier","outCommitment1","outCommitment2","publicOut","recipient","poolContext"],"finiteIC":7}
```

[Artifact digest list](../bench/raw/verification-20261216T081243Z-recovery/sha256.txt) covers all 81 manifest records. The final audit also checked their byte lengths and every IC point, including each constant. See [audit output](../bench/raw/verification-20261216T081243Z-recovery/review.log).

## C. Defensive checks

[Individual triage](../bench/raw/verification-20261216T081243Z-recovery/triage.md) covers every Solhint 6.2.5 message. 143 informational, 6 constructor visibility false positives and zero identified implementation defects from this lint run. This row counts delivery of the lint result and triage. It does not imply warning-free code.

Slither, Circomspect and underconstraint solvers remain UNVERIFIED under the defensive existing-test scope. No vulnerability discovery run or installation attempt was made for them. There is no installation error to report. The prior line coverage is historical only.

```text
$ .tools/verification-lint/node_modules/.bin/solhint "contracts/**/*.sol"
✖ 149 problems (0 errors, 149 warnings)
```

Compiler messages from the integration logs were also reviewed. Each of the three suggestions to use view on VerifierGasProbe.sol:11,16,20 is informational because these are transaction probes. Both generated PLONK Verifier.sol:133 unused-parameter warnings at depths 8 and 20 are informational because assembly reads calldata directly (line 213). The isolated lint installation reported a glob@13.0.7 deprecation. This is tooling maintenance, with no runtime impact established here.

## D. Existing --O2 witness cases

The existing test/transact.mjs suite ran against separate copies of digest-checked artifacts. Each depth yielded the same 22 case names. Fixture seed stage-two. [Depth 8](../bench/raw/verification-20261216T081243Z-recovery/cases-8.log) · [12](../bench/raw/verification-20261216T081243Z-recovery/cases-12.log) · [16](../bench/raw/verification-20261216T081243Z-recovery/cases-16.log) · [20](../bench/raw/verification-20261216T081243Z-recovery/cases-20.log).

Positive fixtures check the witness and public order. The fixed-wire changes require R1CS rejection with the internal wires held fixed. The negative group in test/transact.mjs:68–89 expects a witness assertion or constraint error. The noncanonical encoding case tests a JavaScript guard. The depth-8 all-zero transfer uses seed zero-01 and a populated tree. A zero amount does not demonstrate an empty leaf preimage.

```text
$ node --experimental-strip-types test/transact.mjs "$D" 8
{"depth":8,"test":"transfer and public order","result":"pass"}
{"depth":8,"test":"withdrawal and public order","result":"pass"}
{"depth":8,"test":"fixed witness changed recipient","result":"pass"}
{"depth":8,"test":"fixed witness changed poolContext","result":"pass"}
{"depth":8,"test":"uint64 maximum","result":"pass"}
{"depth":8,"test":"wrong sk","result":"pass"}
{"depth":8,"test":"wrong path","result":"pass"}
{"depth":8,"test":"reversed branch","result":"pass"}
{"depth":8,"test":"nonbit branch","result":"pass"}
{"depth":8,"test":"wrong root","result":"pass"}
{"depth":8,"test":"wrong nullifier","result":"pass"}
{"depth":8,"test":"wrong first commitment","result":"pass"}
{"depth":8,"test":"wrong second commitment","result":"pass"}
{"depth":8,"test":"nonconservation with consistent hashes","result":"pass"}
{"depth":8,"test":"missing withdrawal recipient","result":"pass"}
{"depth":8,"test":"unexpected transfer recipient","result":"pass"}
{"depth":8,"test":"oversized address","result":"pass"}
{"depth":8,"test":"input overflow","result":"pass"}
{"depth":8,"test":"first output wraps field","result":"pass"}
{"depth":8,"test":"second output wraps field","result":"pass"}
{"depth":8,"test":"public payout wraps field","result":"pass"}
{"depth":8,"test":"noncanonical encoding","result":"pass"}
```

```text
$ node --experimental-strip-types test/verification/zero.mjs "$D"
zero-01: depth 8 all values zero, witness check true
```

The existing nonbit index case uses 2. The wrong sibling is at level zero. The suite checks 2^64 input overflow, field-balanced wrap cases for both private outputs and the public payout, an incorrect key, root and nullifier, and a one-unit imbalance. UNVERIFIED beyond those cases are alternate invalid indices, different paths and root sources, domain and rho variations, the rest of the value-boundary matrix, empty-leaf satisfiability and griefing behavior. A second input in one proof is inapplicable to the single-input relation.

## E. Public signals

Section A checks public file equality.

## F. Settlement

The earlier hash and stateful experiments are retained in the previous report and are not counted as --O2 reruns. The integration log covers only existing cases.

## G. Mutation inventory

Only existing defensive cases were used. No security-bypass mutants or new killing tests were created. No run means no CAUGHT or NOT CAUGHT determination. There was no command error for an unattempted operation.

|ID|Edited location|Requested change|Failing tests|Result|
|---|---|---|---|---|
| M1 | No edited line | Nullifier check | No run | UNVERIFIED |
| M2 | No edited line | History membership | No run | UNVERIFIED |
| M3 | No edited line | Canonical inputs | No run | UNVERIFIED |
| M4 | No edited line | Recipient forwarding | No run | UNVERIFIED |
| M5 | No edited line | Signal order | No run | UNVERIFIED |
| M6 | No edited line | Payout order | No run | UNVERIFIED |
| M7 | No edited line | Shared guard | No run | UNVERIFIED |
| M8 | No edited line | Output count | No run | UNVERIFIED |
| M9 | No edited line | Spent state | No run | UNVERIFIED |
| M10 | No edited line | History boundary | No run | UNVERIFIED |
| M11 | No edited line | Context | No run | UNVERIFIED |
| M12 | No edited line | Deposit commitment | No run | UNVERIFIED |
| C1 | No edited line | Conservation | No run | UNVERIFIED |
| C2 | No edited line | First output range | No run | UNVERIFIED |
| C3 | No edited line | Input range | No run | UNVERIFIED |
| C4 | No edited line | Path indices | No run | UNVERIFIED |
| C5 | No edited line | Nullifier | No run | UNVERIFIED |
| C6 | No edited line | Key derivation | No run | UNVERIFIED |
| C7 | No edited line | Domain | No run | UNVERIFIED |
| C8 | No edited line | Recipient square | No run | UNVERIFIED |
| C9 | No edited line | Root equality | No run | UNVERIFIED |

The first report validator raised AssertionError because it required unpadded mutation IDs. [Initial validation](../bench/raw/verification-20261216T081243Z-recovery/finalize.log) was retained. The corrected check counts all 21 rows with optional spaces.

## H. Reproduction

The [recovery directory](../bench/raw/verification-20261216T081243Z-recovery/) contains separate scripts and logs for each stage. These scripts preserve the original runs and assume the specific recovered paths. Use the saved verification manifest and its local artifact tree in this checkout to repeat the checks below.

## I. Limits

Fresh development keys and proof bytes need not match. This evidence does not establish formal soundness, production privacy or a secure setup.

## Unverified items and why

Security-sensitive work stayed within existing defensive cases, leaving the additional tools, uncovered witness variants and all mutation outcomes open. The binding prerequisite and settlement recipe were exercised in separate invocations. Depths 12 and 16 have native proof evidence only.

## Commands to reproduce the checks

```bash
cd ~/ZKP-Paper/zkp-shielded-verification
export PATH="$HOME/.nvm/versions/node/v22.22.2/bin:$PWD/.tools/bin:$PATH"
make integration-test
.tools/verification-lint/node_modules/.bin/solhint 'contracts/**/*.sol'
```
