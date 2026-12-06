# Transact — checkpoint specification

**Status.** Proposed protocol and measurement plan for approval. All constants, depths, counts and limits below are design parameters. Experimental observations belong in append-only raw logs. The unit of account is wei. A pool holds ETH, charges no fee and has one immutable verifier adapter for one circuit depth and backend.

## Notes and encodings

Use the BN254 scalar field with modulus `q = 21888242871839275222246405745257275088548364400416034343698204186575808495617`. Field elements have a unique external integer encoding in [0,q). Reject noncanonical field inputs before converting them to field elements. Use unsigned decimal strings in fixture JSON to avoid JavaScript number truncation. Encode each public scalar as an ABI uint256 word. Interpret an Ethereum address as its unsigned big-endian integer.

Write H(a,…) for the circomlib Poseidon instance of exactly that input arity with its standard constants and initial state. Use identical JS, Solidity and circuit test vectors. The note is (value, ownerPk, rho).

| Object | Definition | Purpose |
|---|---|---|
| Owner key | ownerPk = H(1, sk) | Domain PK = 1. Spending requires knowledge of sk. |
| Leaf | C = H(2, value, ownerPk, rho) | Domain NOTE = 2. Commits to value, owner and nonce in order. |
| Spent identifier | nf = H(3, sk, rho) | Domain NF = 3. Independent of leaf position and selected root. |
| Internal node | H(left, right) | Untagged binary compression, interpreted only at a fixed tree level. |

Wallets sample sk uniformly from nonzero field elements, and fresh rho independently per output, including zero-valued outputs and deposits. Draw 32 random bytes with a cryptographic RNG, decode unsigned big-endian and reject candidates outside the range. Wallets never intentionally reuse rho and reject known duplicates. Synthetic fixtures replace the entropy source with a versioned seeded generator and record the seed. Repeated (sk,rho) deterministically aliases the same nullifier even at different values or indices. Spending either then locks the other. Uniqueness across honest wallets is probabilistic and depends on entropy and Poseidon collision resistance. The contract cannot enforce private nonce freshness. A copied public deposit preimage can create another funded leaf with the same limitation.

## Statement and witness

Transact(D) spends one leaf, creates two leaves in order, and releases publicOut wei. Use seven main **public inputs** in the following declaration order, with no main output signals. This avoids an implicit output prefix in snarkjs. At each D both backends must consume the same R1CS, WASM, witness and public vector, checked by digest or byte equality as applicable.

| ABI index | Public signal | Type and meaning |
|---|---|---|
| 0 | root | Fr, retained Merkle root |
| 1 | nullifier | Fr, identifier to consume |
| 2 | outCommitment1 | Fr, first new leaf |
| 3 | outCommitment2 | Fr, second new leaf |
| 4 | publicOut | uint64 wei |
| 5 | recipient | uint160, payout address or zero |
| 6 | poolContext | Fr, deployment domain |

Private witness in generator order is `inValue:uint64, sk:Fr, rho:Fr, merklePathElements:Fr[D], merklePathIndices:bit[D], out1Value:uint64, out1Pk:Fr, out1Rho:Fr, out2Value:uint64, out2Pk:Fr, out2Rho:Fr`. A sender can pay another owner's public key without knowing the corresponding secret. A sender who supplies an unspendable key can burn value.

Compute poolContext as `uint256(keccak256(abi.encode(uint256(block.chainid), address(this)))) % q` at settlement, using the pool address. The client computes the same encoding for proof generation. This scopes a proof to a chain ID and pool address under the hash assumption. Forks sharing both identifiers share the domain.

## Circuit equations

1. Require sk nonzero with a constrained inverse or IsZero gadget. Derive ownerPk, then the input leaf and nf as above. Constrain nf equal to nullifier.
2. Start with the input leaf. For level i from leaf upward constrain bit b = merklePathIndices[i] with b(b−1)=0. For current node x and sibling s compute left = x + b(s−x) and right = s + b(x−s). Replace x with H(left,right). After D levels require x = root. Bit zero puts the current node on the left. Bits represent the leaf index least significant first.
3. Independently constrain outCommitment1 and outCommitment2 to H(2, corresponding value, corresponding key, corresponding rho).
4. Apply Num2Bits(64) separately to inValue, both output values and publicOut. Require inValue = out1Value + out2Value + publicOut in Fr. The right side is at most 3(2^64−1), less than q. Field equality therefore gives integer conservation. Both outputs may have zero value and still occupy slots.
5. Range-constrain recipient with Num2Bits(160). Using constrained IsZero gadgets require IsZero(publicOut) = IsZero(recipient). An internal transfer has both zero. A withdrawal has positive publicOut and a nonzero recipient.
6. Allocate distinct internal signals for recipient² and poolContext² and enforce each multiplication with a quadratic constraint. Compile with simplification disabled (--O0), inspect the final R1CS for participation of each public wire, and test proof binding independently for both backends. These private squares do not authenticate a pool or designate an externally expected payee. The contract checks its own context, and pays the address in the verified vector.

**Tamper test boundary.** A changed nonzero recipient or another field-valued context can describe a valid *new* statement for an owner. At witness level, change the public wire in an already calculated witness, hold intermediate wires fixed and check rejection. At proof level, hold a valid proof fixed and change one public signal at a time. Require native and Solidity verifier rejection. For context also submit a correctly proved foreign statement to a different pool and require rejection by the pool's equality check. A fresh witness rejecting an arbitrary context would be the wrong acceptance criterion.

## Tree, deposit and settlement

D is fixed at compilation and deployment. Supported experimental depths are 8, 12, 16 and 20. Reject other production-artifact deployment configurations. Capacity is 2^D leaves. Empty leaf Z[0] = 0, Z[i+1] = H(Z[i],Z[i]). The initial root is Z[D]. Insert at nextIndex, never reuse a slot. For each low-to-high index bit, a zero stores the current node as the left frontier and pairs it with the level's empty right subtree. A one pairs the saved left frontier with the current right node. Increment nextIndex once per leaf.

Retain the latest 32 **completed tree updates**, counting the initial root as the first entry. Deposit publishes one root. Transact publishes only its final root after both insertions. An initialized-slot count prevents unused ring entries from admitting a spurious zero root. Overwrite the oldest entry when full. This bounded storage tolerates 31 intervening updates after a proof's root was recorded. An adversary may buy enough updates to evict it. The owner must then refresh the path and proof.

**Deposit.** Public payable deposit(ownerPk,rho) accepts canonical field arguments, an available slot and 0 < msg.value < 2^64. Compute H(2,msg.value,ownerPk,rho) inside the contract. Append it, publish the new root and emit Deposit(index,commitment,value,root). This couples the funded value to the leaf regardless of caller behavior. Deposit calldata reveals ownerPk and rho as well as the transaction's public amount and sender.

**Transact.** Nonpayable, with the following order.

1. Under a reentrancy guard shared with deposit, check every public word < q before casting. Check the uint64 and uint160 limits, the zero/nonzero recipient rule, the current pool context, membership of root in initialized history, a fresh nullifier and space for two leaves.
2. Call the immutable adapter with the proof and that exact vector. Require verification success. Fail closed on malformed data, false or revert. Deployment fixes the verifier, verification key and D as a matched manifest entry.
3. Mark the nullifier used, append both commitments at consecutive indices, record the final root, and emit Transacted(nullifier,firstIndex,outCommitment1,outCommitment2,publicOut,recipient,root).
4. If publicOut > 0, call recipient with exactly publicOut wei and empty calldata. Require success. Any failure rolls back all writes, logs and ETH movement. An inner guarded entry must fail even if a recipient catches the inner revert and lets the outer payout succeed.

## Adversary, assumptions and limits

Observers see calldata, senders, deposit preimages, withdrawals with their amount and recipient, roots, commitments, indices, nullifiers, event ordering, gas and timing. An observer may copy or reorder pending transactions or make deposits. Under proof zero knowledge and the hash assumptions, the proof does not reveal the selected input leaf, secret key or internal output amounts. Public amounts, repeated keys, a small anonymity set, a single plausible input or timing can nevertheless identify a spend or imply an amount. The sender and intended recipient must deliver note data off chain via an authenticated confidential channel. Channel security, metadata privacy, relaying, censorship resistance and unlinkability against auxiliary information are outside the experiment.

Assume correct implementations and deployment, Ethereum atomic execution, proof knowledge soundness and zero knowledge, binding commitments, preimage resistance and unpredictable owner secrets. A valid spend consumes one nullifier once in a pool. Each accepted transition conserves accounted wei. Unsolicited ETH may make the balance exceed accounted liabilities. Copying a withdrawal can change the submitting account and ordering but pays the same recipient once. Availability, proof theft as a timing attack, guessed weak secrets, compromised clients and formal security certification are outside the claims.

Groth16 requires verified Powers of Tau plus a circuit-specific phase two for each R1CS. Each necessary ceremony phase needs an honest contributor who destroys the secret. snarkjs KZG-PLONK derives circuit keys from a verified universal structured reference string of sufficient degree and relies on honest secret destruction there. Verify and hash the same ptau for both. Local ceremonies are insecure development fixtures, including a local Groth16 phase two built from public phase one. Benchmark success cannot establish ceremony security. [snarkjs setup documentation](https://github.com/iden3/snarkjs)

## Acceptance and invariants

- Assert JS, Circom and Solidity agree on hashes, empty roots, path direction and public-vector serialization. Check public count/order against independent expected values, with distinct nonzero withdrawal data. Inspect R1CS, symbols and exported verifier inputs.
- Test both operation modes. Reject wrong sk, sibling, direction, root, nf, output commitment, noncanonical scalar, inconsistent recipient, broken conservation and values at or above 2^64. Accept the uint64 maximum in a balanced fixture. Check the fixed-witness and fixed-proof mutations specified above.
- On both backends fund a note, transfer internally, then spend a resulting note to withdraw. Assert pool ETH, payout balances (account for sender gas separately), leaf indices, frontier/root against an independent tree, ring, nullifiers and events. Accounted deposits minus successful payouts equal the sum of live funded values on honest unique-note fixtures.
- For each revert snapshot pool balances, recipient balance adjusted for any transaction fees, next index, frontier, initialized history and cursor, touched nullifier flags and application logs. Assert identical state and no surviving logs. Cover reused nullifier, unknown or evicted root, overflow, malformed proof, changed public inputs, swapped recipient, wrong context and failed payout. Check recipient callback behavior and exact payout once. A concurrent deposit within history must preserve spendability.
- Exercise empty/full and one-slot-left capacity at the smallest supported depth. Check the largest supported depth with real insertions and reference paths, and a constructed boundary fixture for the final index, explicitly labelled as initialized test state. A transaction may never partially insert.

## Measurement endpoints

For each supported D, compile once, record R1CS constraints, wires, public inputs and artifact hashes. Use otherwise identical synthetic fixtures, host and toolchain. For identical on-chain public inputs deploy the two variants at the same pool address and chain ID on independent reset local chains with matched deployer nonces. Record deployment sequence, addresses and initial state. Never reuse this reset convention to claim isolation between networks sharing the same domain.

| Endpoint | Start and stop / unit |
|---|---|
| Witness | Parsed fixture and WASM available to caller until full witness materialized, monotonic wall time. Record loader/initialization separately and consistently. |
| Prove | Existing witness and proving key supplied to backend prove API until proof and public signals returned. Exclude witness calculation. Record key representation and file-read policy. |
| Native verify | Parsed verification key, vector and proof supplied until boolean return. Record failures. |
| Memory | Per-stage isolated worker process high-water RSS, including its runtime and worker threads. Report whole-process high water separately for a persistent batch, never as independent per-iteration peaks. |
| Proof, calldata, key | Byte length of ABI-encoded backend proof payload alone, full transaction input including selector and public words for each endpoint, and exact zkey file length. Save encodings. Also record compact UTF-8 snarkjs proof JSON bytes separately. |
| Setup | Wall time and status for shared ptau generation/preparation or acquisition separately, circuit-specific Groth16 setup and phase-two contribution, PLONK key derivation and exports separately. Record ptau power, digests and provenance. |
| Gas | Transaction receipt gasUsed for verifier probe calling generated verifier directly, internal transact, withdrawal transact, deposit, plain ERC-20 transfer. Record block fork, optimizer, solc build, calldata, tree fill/frontier and recipient, token and storage prestate. Measure adapter cost separately via traces or matched probe. |

For each backend, depth and process mode discard 3 warm-ups then collect 30 measured iterations. Cold mode starts a fresh worker each time and records both operation and launch-to-exit wall time. Warm mode reuses one worker and loaded inputs, times each operation independently and logs cache policy. Pair fixture sequence across backends and alternate backend batch order. Record CPU governor, thermal state, load, timestamps, RAM, versions, commands, commit, failures and sample IDs. Never discard failed attempts silently.

Reset on-chain prestate before each paired endpoint. Use an empty tree for deposit and a single funded leaf for transfer and withdrawal. Use a funded ERC-20 sender and an initially zero token balance for a distinct receiver. Save receipts even when proof randomness changes calldata gas. For traces allocate intrinsic gas, verifier, adapter-exclusive work, tree/storage and payout/other disjointly and reconcile refunds to the receipt, or label decomposition unavailable. Raw-only analysis reports n, median, IQR, min and max with units, exact deterministic observations separately, and embedded-font single-column PDF plots. Sepolia, if authorized later, is a separate observational run.

## Decisions for checkpoint approval

- Adopt the four experimental depths as the supported deployment set, a ring of 32 final roots and bounded public-amount deposits. Every transfer or withdrawal consumes two new slots, including full-balance withdrawals with zero change.
- Treat recipient/context mutation as a fixed-statement binding test as detailed above. Adopt matching reset local deployments so that context is identical in the backend comparison.
- Use wei and the uint64 cap as specified. A full tree prevents further settlement, including withdrawal. This finite-capacity pool is suitable only for the synthetic experiment.
- Open question for the author: approve this root window, supported depth set, measurement boundaries and interpretation of mutation tests before implementation? The dependency installation is a separate unresolved environment prerequisite.

## Solidity implementation decisions

The pool constructor takes the immutable addresses of the binary node hasher, the four-input note hasher and the chosen verifier adapter. The adapter constructor takes the generated verifier address. Deployment must select these dependencies from the same verified artifact set as the circuit depth. Code-existence checks catch empty addresses; they cannot attest a hash permutation or verification key. The two on-chain hash contracts are T3 and T5, generated by circomlibjs. Owner-key and nullifier hashing stay inside the circuit.

The ABI for settlement is `transact(bytes proof,uint256[7] inputs)`. Supply proof bytes in the static tuple order returned by snarkjs Solidity calldata export. Groth16 uses the ABI encoding of A, B and C and preserves the exported G2 limb order. PLONK uses the exported fixed word array. The adapter rejects a wrong byte length before decoding and calls the concrete verifier with the unchanged public vector. The contract build checks both typed function selectors against each available generated verifier.

The direct probe sends typed arguments straight to the concrete verifier. The adapter probe routes the pool's byte encoding through the adapter. Both revert on a false result and emit no event. Their receipt difference includes calldata and wrapper differences as well as adapter execution. Use an execution trace to attribute adapter-exclusive gas, including decoding, separately from the child verifier call. Benchmark contract compilation uses the Cancun EVM target and the optimizer with 200 runs. Record these settings and the simulated chain fork with each measurement.
