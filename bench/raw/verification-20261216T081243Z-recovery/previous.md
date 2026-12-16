| Section | Items checked | PASS | FAIL | UNVERIFIED |
|---|---|---:|---:|---:|
| A | Named integration results | 52 | 0 | 0 |
| B | Four totals and two endpoint reconciliations | 6 | 0 | 0 |
| C | Solhint, lines, branches, Circomspect, Slither, solver | 2 | 0 | 4 |
| D | 22 existing depth-8 checks, zero fixture, public rows, expanded matrix | 24 | 0 | 1 |
| E | Three arities, domains, two trees, ordering, encoding generality | 7 | 0 | 1 |
| F | Two sequence runs, event checks, expanded negative suite | 3 | 0 | 1 |
| G | Mutation executions | 0 | 0 | 21 |
| H | Eight file comparisons, inventory, fresh setup, key comparison | 9 | 0 | 2 |
| I | Scope review | 1 | 0 | 0 |

## Findings

- **Low V01** The modified-proof check accepts any call exception. See test/integration.mjs:149–150,218. The recorded success below establishes rejection and rollback only. Documented in [inventory.diff](proposed-fixes/inventory.diff). A specific selector still needs independent confirmation.
- **Low V02** The manual setup guide omits the native compiler target. README.md:9,29 and Makefile:42,51. The clone used the worktree solc from PATH. See [inventory.diff](proposed-fixes/inventory.diff).
- **Info V03** Coverage by depth is uneven. test/integration.mjs:190–191,257–264 and scripts/integration_stage.py:74–80 select 8 and 20. The last check uses a harness. See [inventory.diff](proposed-fixes/inventory.diff).
- **Info V04** The constrained zero-value fixture is satisfiable. circuits/transact.circom:97–105. No demonstrated defect or proposed change.
- **Info V05** Dependency installation reported an aggregate advisory count. package.json:7–18 and package-lock.json:1. Project exposure remains UNVERIFIED. No dependency patch proposed.

Evidence for V01–V05 follows. Commands are shown with trimmed raw output.
```text
$ make integration-test
PYTHONDONTWRITEBYTECODE=1 python3 scripts/integration_stage.py
bench/raw/integration-2026-12-16T07-07-30.238998+00-00 {'diagnostic': 'passed', 'groth16': 'passed', 'plonk': 'passed'}
{"backend":"groth16","test":"modified proof","tx":"0xff71a5ee5cfba3ded5bbf5c39f45e44c52ff6156d2ee769ae9b4b5822796fe25","checkedNullifiers":["10508686131255265339201673221504403571945008930789719459797677895509211618088"],"checkedRecipients":[],"result":"passed"}
{"backend":"groth16","test":"constructed maximum-depth final slot","tx":"0x556a6a0ba326d75e00db8b346d00de93001f2a20d53bbd54b8b368d06acc2ce2","checkedNullifiers":[],"checkedRecipients":[],"result":"passed"}
{"backend":"plonk","test":"modified proof","tx":"0x8c0a6322f7a17b856ef8c83dea2a045cb6f0c44bcb817b84270d5c2c8cf23db2","checkedNullifiers":["10508686131255265339201673221504403571945008930789719459797677895509211618088"],"checkedRecipients":[],"result":"passed"}
{"backend":"plonk","test":"constructed maximum-depth final slot","tx":"0x556a6a0ba326d75e00db8b346d00de93001f2a20d53bbd54b8b368d06acc2ce2","checkedNullifiers":[],"checkedRecipients":[],"result":"passed"}
```

```text
$ grep -n native-solc Makefile
42:native-solc:
51:	$(MAKE) native-solc
```

```text
$ node --experimental-strip-types test/verification/zero.mjs "$C/8"
zero-01: depth 8 all values zero, witness check true
```

```text
$ make install
29 vulnerabilities (14 low, 5 moderate, 10 high)
```

## A. Baseline and integration inventory

Revision `a6def43deae2f62f2ff1cf5e1820072c8558c4a7` on verification. Raw evidence lives in [this run](../bench/raw/verification-20261216T070719Z/). Summary units vary by row. PASS denotes the recorded check or completed measurement. The totals overlap. UNVERIFIED groups are detailed below. No correctness conclusion follows for omitted work.

Main had existing untracked data. See main.before and main.after. The worktree used copies of the installed tools, modules and generated artifacts for baseline integration.

```text
$ git rev-parse HEAD; git status; node -v; npm -v; circom --version; solc --version; python3 -V; npm ls --depth=0
a6def43deae2f62f2ff1cf5e1820072c8558c4a7
On branch verification
Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.raw-path
	artifacts/MANIFEST.json
	bench/raw/verification-20261216T070719Z/

nothing added to commit but untracked files present (use "git add" to track)
v22.22.2
10.9.7
circom compiler 2.2.2
solc, the solidity compiler commandline interface
Version: 0.8.28+commit.7893614a.Linux.g++
Python 3.14.10
zkp-shielded-pool@ /tmp/zkp-verification
├── chai@6.2.2
├── circomlib@2.0.5
├── circomlibjs@0.1.7
├── ethers@6.16.0
├── hardhat@3.4.3
├── mocha@11.7.5
├── poseidon-solidity@0.0.5
├── snarkjs@0.7.5
└── solc@0.8.28
```

`make integration-test` produced **26 named checks per backend**. Groth16 and PLONK each recorded 26 successes, 0 failures and 0 skips. Per backend, 23 on-chain checks ran at depth 8 and two at 20. One additional depth-8 check stops at proof generation. Both backends use the same test names. The diagnostic is excluded. Raw JSON lines are in suite/groth16.log and suite/plonk.log. Depth follows the active start() call in test/integration.mjs, since rows omit depth.

| Check | Depth | Scope | Groth16 | PLONK |
|---|---:|---|---|---|
| public deposit | 8 | chain | passed | passed |
| unknown root | 8 | chain | passed | passed |
| noncanonical word 0 | 8 | chain | passed | passed |
| noncanonical word 1 | 8 | chain | passed | passed |
| noncanonical word 2 | 8 | chain | passed | passed |
| noncanonical word 3 | 8 | chain | passed | passed |
| noncanonical word 4 | 8 | chain | passed | passed |
| noncanonical word 5 | 8 | chain | passed | passed |
| noncanonical word 6 | 8 | chain | passed | passed |
| foreign pool context | 8 | chain | passed | passed |
| unexpected transfer recipient | 8 | chain | passed | passed |
| valid proof replayed at another pool | 8 | chain | passed | passed |
| modified proof | 8 | chain | passed | passed |
| modified output commitment | 8 | chain | passed | passed |
| internal transfer after concurrent deposit | 8 | chain | passed | passed |
| double spend | 8 | chain | passed | passed |
| swapped withdrawal recipient | 8 | chain | passed | passed |
| excess payout rejected during proving | 8 | proving | passed | passed |
| failed ETH payout rolls back effects | 8 | chain | passed | passed |
| withdrawal to public recipient | 8 | chain | passed | passed |
| single guarded callback payout | 8 | chain | passed | passed |
| expired history root | 8 | chain | passed | passed |
| one free slot rejects two outputs | 8 | chain | passed | passed |
| full tree rejects deposit | 8 | chain | passed | passed |
| maximum depth membership and settlement | 20 | chain | passed | passed |
| constructed maximum-depth final slot | 20 | chain | passed | passed |

Depths 12 and 16 have circuit builds and manifest entries only in this review. No on-chain settlement evidence at either depth. Existing script inspection found no .skip, .only or swallowed integration failure. test/integration.mjs:266–270 closes the network in finally. test/contracts/IntegrationFixtures.sol:14–18 checks a caught selector. scripts/integration_stage.py:59,82,84 logs exceptions and line 91 exits nonzero on incomplete status. V01 is the generic revert. The excess-payout case uses a broad assertion regex at test/integration.mjs:231–232.

The depth-20 settlement at lines 257–261 includes a proof. The next case deploys LastSlotPool (test/contracts/IntegrationFixtures.sol:29–36) with nextIndex set to capacity minus one and a zero frontier. One deposit fills that simulated slot. The logged transaction is the next deposit, which reverts. Neither deposit contains a proof. Both local chains reset to the same chain ID, signer and deployment order. The same sender nonce, destination, value, calldata and fee envelope can yield an identical signed transaction. A hash identifies that envelope, not the verifier code or resulting state. Only the matching hashes and setup were checked here, without independent signed-envelope capture.

## B. Constraint accounting

scripts/circuit_stage.py:34–38 uses --O0 as required by SPEC.md:45. In the following output columns are flag number, template, nonlinear, linear and total.

```text
$ python3 test/verification/count.py
COUNT 0 Poseidon(2) 243 522 765
COUNT 0 Poseidon(3) 264 667 931
COUNT 0 Poseidon(4) 300 863 1163
COUNT 0 Num2Bits(64) 64 1 65
COUNT 0 Num2Bits(160) 160 1 161
COUNT 0 IsZero() 2 0 2
COUNT 0 NoteCommitment() 300 868 1168
COUNT 0 Membership(1) 245 527 772
COUNT 0 Membership(2) 490 1052 1542
COUNT 0 Transact(8) 3791 8046 11837
COUNT 0 Transact(20) 6731 14370 21101
COUNT 1 Poseidon(2) 243 274 517
COUNT 1 Poseidon(3) 264 341 605
COUNT 1 Poseidon(4) 300 436 736
COUNT 1 Num2Bits(64) 64 1 65
COUNT 1 Num2Bits(160) 160 1 161
COUNT 1 IsZero() 2 0 2
COUNT 1 NoteCommitment() 300 436 736
COUNT 1 Membership(1) 245 276 521
COUNT 1 Membership(2) 490 552 1042
COUNT 1 Transact(8) 3790 4137 7927
COUNT 1 Transact(20) 6730 7449 14179
COUNT 2 Poseidon(2) 240 0 240
COUNT 2 Poseidon(3) 261 0 261
COUNT 2 Poseidon(4) 297 0 297
COUNT 2 Num2Bits(64) 64 0 64
COUNT 2 Num2Bits(160) 160 0 160
COUNT 2 IsZero() 2 0 2
COUNT 2 NoteCommitment() 294 0 294
COUNT 2 Membership(1) 242 0 242
COUNT 2 Membership(2) 484 0 484
COUNT 2 Transact(8) 3736 0 3736
COUNT 2 Transact(20) 6640 0 6640
```

```text
$ python3 test/verification/fixed.py
key 771
nf 935
outputs 2344
range 264
payout 171
input 1171
```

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

## C. Static checks and coverage

Solhint 6.2.5 was installed separately in .tools/lint after registry DNS failure. The ordinary contracts stage does not search that location. See lint-install, lint-retry, lint and [all 149 individual classifications](../bench/raw/verification-20261216T070719Z/triage.md). Six constructor visibility warnings are false positives. The other 143 are informational (119 NatSpec, ten naming, one file organization, nine event indexing, three inclusive comparisons, one increment). The instrumented compiler's three view suggestions on VerifierGasProbe.sol:11,16,20 are informational for each probe, since these are transaction entry points. Generated PLONK Verifier.sol:133 at depths 8, 12, 16 and 20 has an informational unused parameter warning in each build. Assembly reads calldata directly, so the named proof parameter is unused by Solidity. Circomspect, Slither and underconstraint solvers were outside the permitted vulnerability-discovery scope. No installation failure is claimed.

```text
$ .tools/lint/node_modules/.bin/solhint 'contracts/**/*.sol'
✖ 149 problems (0 errors, 149 warnings)
```

```text
$ npx hardhat coverage
Error HHE3: No Hardhat config file found.

You can initialize a new project by running Hardhat with --init

For more info go to https://hardhat.org/HHE3 or run Hardhat with --show-stack-traces
```

Fallback uses the pinned Hardhat EDR statement instrumentation and Hardhat line processor on a separate in-memory compiler input. The following union includes the two instrumented integration runs only. Coverage is by source file. A partially hit line may be listed as uncovered. Interface declarations have no meaningful percentage. See lines, cov-groth16 and cov-plonk. Hardhat coverage-manager.js:171 explicitly says EDR lacks branch data.

| Source | Lines | Branches | Uncovered lines |
|---|---:|---|---|
|contracts/IncrementalMerkleTree.sol|29/31 (93.55%)|UNVERIFIED|25, 27|
|contracts/MockERC20.sol|0/18 (0.00%)|UNVERIFIED|20, 21, 22, 26, 27, 31, 32, 33, 37, 38, 39, 40, 41, 45, 46, 47, 48, 49|
|contracts/Poseidon.sol|N/A|N/A|None executable|
|contracts/ShieldedPool.sol|34/39 (87.18%)|UNVERIFIED|34, 35, 52, 53, 67|
|contracts/VerifierAdapters.sol|9/12 (75.00%)|UNVERIFIED|25, 34, 45|
|contracts/VerifierGasProbe.sol|0/3 (0.00%)|UNVERIFIED|13, 17, 21|

## D. Existing circuit evidence

Seed stage-two. The existing depth-8 assertions are shown below. For the first two rows and uint64 maximum, success means witness generation and R1CS acceptance. The two fixed-witness checks require R1CS rejection after changing a public wire while retaining internal wires. The negative group expects witness-generation rejection. The final encoding check is a JavaScript guard. See test/transact.mjs:12–92. These observations do not imply proof rejection for every modified signal.

```text
$ make circuit-test; grep result "$R/build1/tests-8.log"
PYTHONDONTWRITEBYTECODE=1 python3 scripts/circuit_stage.py
bench/raw/circuit-2026-12-16T07-08-19.767644+00-00
{"status":"passed"}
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

```text
$ python3 test/verification/audit.py
wire 1 rows [28]
wire 2 rows [7]
wire 3 rows [32]
wire 4 rows [36]
wire 5 rows [40, 41, 43]
wire 6 rows [42, 44, 46]
wire 7 rows [47]
recipientSquare [(46, [{'6': '21888242871839275222246405745257275088548364400416034343698204186575808495616'}, {'6': '1'}, {'33': '21888242871839275222246405745257275088548364400416034343698204186575808495616'}])]
contextSquare [(47, [{'7': '21888242871839275222246405745257275088548364400416034343698204186575808495616'}, {'7': '1'}, {'34': '21888242871839275222246405745257275088548364400416034343698204186575808495616'}])]
```

## E. Hashes, domains and encoding

Seed zkp-verify-01. Each arity uses 200 random vectors, six boundary vectors and 200 domain-prefixed vectors. Boundaries include 0, 1, p−1 and 2^64 with its immediate neighbors. compare2 records every input and all three outputs. No mismatch observed. The deployed bytecode comes from circomlibjs, so the EVM implementation shares provenance with the JS reference. Arity three is a test-only deployment. Production uses two and four. The initial CommonJS loader error in compare was resolved by scoping generated calculators as CommonJS.

```text
$ node --experimental-strip-types test/verification/compare.mjs "$B"
MATCH 2 406
MATCH 3 406
MATCH 4 406
MATCH Groth16 101
MATCH Plonk 101
```

Key = 1, note = 2, nullifier = 3 (circuits/transact.circom:13,66,69 and scripts/fixture.ts:34–35,43–44,59–61). Only note = 2 appears on-chain (ShieldedPool.sol:10,55). Context is keccak256 of ABI-encoded chain ID and address reduced modulo FIELD. The fixture uses a synthetic address.

Both depth-8 pools matched all eight zero subtrees and every root from 0 through 100 including 1, 2, 3, 7 and 8. The independent reference is **JavaScript** (test/integration-tree.mjs), while the TS fixture uses the same paired order at scripts/fixture.ts:47–54. Direction 0 means current node on left, 1 on right. See circuits/transact.circom:30–36, IncrementalMerkleTree.sol:62–71 and the accepted index-one fixture. An independent TypeScript rebuild from seed using fixture-style paired levels also matched the empty tree, all zero subtrees and all six requested checkpoints for each backend. See ts.

The entry point takes uint256[7]. There is no separate bytes32 argument there. ShieldedPool.sol:52,63–65 checks field bounds. The baseline exercised p at each public position. General alias rejection beyond these cases is UNVERIFIED.

## F. Contract behavior

New tests in test/verification/state.mjs use seed settlement-01. Each backend runs 200 five-step sequences from reset snapshots. Two seeded deposits fund two independent spends. A third deposit with a fresh random amount is shuffled with the transfer and withdrawal. The same two valid proofs per backend are reused after reset. This samples order and deposit amounts, with fixed spend amounts and no claim of 200 independent proof pairs. Proof-system blinding remains native. For each step the test checks the current root against the reference, root membership, index, pool balance against net deposits and unspent notes, accumulated spent flags and one event with exact arguments and topics. Each spend checks its prior root and nullifier too.

```text
$ bash test/verification/state.sh "$B" groth16
199 Transacted 7 82341n 8410419083012141607104309140388497074299112187597140375983211168452684059592n
COMPLETE groth16 200
```

```text
$ bash test/verification/state.sh "$B" plonk
199 Transacted 7 82341n 8410419083012141607104309140388497074299112187597140375983211168452684059592n
COMPLETE plonk 200
```

Deposit(index indexed, commitment indexed, value, root). Transacted(nullifier indexed, firstIndex, outCommitment1, outCommitment2, publicOut, recipient indexed, root). See ShieldedPool.sol:27–29. No explicit sk, rho, path or private output amount in either event. Amounts at the boundary, recipient, indices, commitments, roots and nullifiers are public. Calldata and correlations are outside that event check.

Existing tests cover the Section A cases, including reuse, a changed recipient, second pool, payout failure, callback deposit, ring membership at 31 publications and eviction at 32, full depth-8 capacity and preflight rejection with one slot. test/integration.mjs:120–129,144–159 compares pool balance, selected spent flags, frontier, history, index, root, recipients and empty logs on mined reverts. It does not enumerate the entire mapping. A preflight check does not demonstrate a partial write followed by rollback.

UNVERIFIED additions include the rest of F1–4, positive spend exactly on the history edge, additional payout and callback cases, deposit boundary/duplicate cases, forced second-write failure and an exhaustive event privacy property. No expanded adversarial suite was created.

## G. Mutation inventory

No mutant was created or executed. A missing run gives no survival or detection evidence. No edited file location or killing test exists. No production changes were applied.

| ID | Target | Requested change | Failing tests | Result |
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

## H. Reproducibility

Fresh local clone in /tmp/zkp-verification-clean with PDFs excluded from checkout. Baseline used copied dependencies. The clone's initial install logged an npm failure, then an approved network retry installed dependencies. Circom was built from the README target. Build 2 used the original tool binary on PATH while that install ran. Build 3 used the clone's freshly built compiler. All three output directories were new. Native solc 0.8.28 was supplied on PATH. Manual README instructions omit make native-solc. The integration and contracts stages used the existing development manifest and keys in the verification worktree. Fresh ceremony, proof artifact reproduction from scratch and zkey comparison are UNVERIFIED. Independent randomized contributions can change keys. No observed difference is claimed.

```text
$ make install
npm error Exit handler never called!
npm error This is an error with npm itself. Please report this error at:
npm error   <https://github.com/npm/cli/issues>
npm error A complete log of this run can be found in: /tmp/zkp-verification-clean/.cache/npm/_logs/2026-12-16T07_07_45_380Z-debug-0.log
make: *** [Makefile:7: install] Error 1
```

```text
$ make circom; make env; make circuit-test
circom compiler 2.2.2
python3 scripts/environment.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/circuit_stage.py
bench/raw/circuit-2026-12-16T07-12-57.460307+00-00
{"status":"passed"}
```

```text
$ make contracts
PYTHONDONTWRITEBYTECODE=1 python3 scripts/contracts_stage.py
bench/raw/contracts-2026-12-16T07-14-53.403088+00-00 {'solidity': 'passed', 'solhint': 'unavailable', 'slither': 'unavailable', 'poseidon': 'generated', 'verifier_abi': 'passed', 'erc20_smoke': 'passed'}
```

Columns are depth, constraints, SHA-256 R1CS, SHA-256 WASM, comparison. The final diff checks include both hashes.

```text
$ python3 test/verification/audit.py | grep MATCH
8 11837 c227d08ba9d5111af83abd8407a983ee9604a22fefd9451274ba513080e49b9a ed6f6ec83fb37e55113956e0c9ba63f8ccd562b108a8ab33946525d01019729c MATCH
12 14925 9efc080c021053f27f16757db6f2cd93bb84215ab98631e8300187e0ef2859da 6274e80105fdf10ca463f1d35e9b5acb08964981754c07f72408d6dfd13899cd MATCH
16 18013 e2c731cfbf99ed1497af2f006e8bb3dd7eb505e3e09759287eae7976f17df8a1 ceb0f068848bb8d383cba748530ee11775173a9b4bc53c11a04be1522062916f MATCH
20 21101 9d408d1ac2b661867aa8068770dab6147cfae923751f2ade40cd7d3ff4f49216 c05ae3f98cc14bee6c01c6d6f332564dfaa4c6a65fe00ed2c8b4348bdadd607c MATCH
```

```text
$ for d in 8 12 16 20; do diff -s "$R/build1/build-$d.json" "$R/build3/build-$d.json"; done
Files /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build1/build-8.json and /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build3/build-8.json are identical
Files /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build1/build-12.json and /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build3/build-12.json are identical
Files /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build1/build-16.json and /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build3/build-16.json are identical
Files /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build1/build-20.json and /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/build3/build-20.json are identical
```

```text
$ git ls-files | xargs du -h | sort -h | tail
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
```

No matching tracked key, .env or proof artifact filenames and no hits for the limited private-key/token patterns (files, env-paths, secret-paths). Size inventory is filesystem allocation. No guarantee about other encodings, prior revisions or ignored files.

## I. Honest limits

These are local examples on a Cancun simulator with synthetic notes, tiny anonymity sets, deterministic fixture data and development-only setup. No formal soundness, completeness, cryptographic privacy, trustworthy ceremony, production security or universal accounting invariant is established. No relayer, private fee mechanism, off-chain note delivery, metadata or timing protection was verified. Deposit and withdrawal values are public. Transaction timing and address linkage may reveal associations. No real depth-20 fill, public network, reorg, censorship, chain-fork isolation or adversarial ordering study. Shared library lineage limits independence. No deployment recommendation follows.

```text
$ git diff main --stat; diff -s "$R/main.before" "$R/main.after"
Files /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/main.before and /tmp/zkp-verification/bench/raw/verification-20261216T070719Z/main.after are identical
```
The tracked diff was empty before saving these additions. New docs, tests and raw evidence are separate. The main checkout and its pre-existing untracked paths were left in place.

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
R="$PWD/bench/raw/verification-20261216T070719Z" python3 test/verification/report.py
```
