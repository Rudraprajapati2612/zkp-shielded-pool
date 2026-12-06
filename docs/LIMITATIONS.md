# Limitations

## Evidence available

The handwritten settlement contracts compiled, and local EVM execution established the conventional token baseline for the recorded account balances and calldata. The offline pool diagnostic exercised rollback using a substitute hash and a verifier that rejects every spend. The Sepolia simulator exercised transaction journaling and retry behavior. Neither diagnostic exercised a successful proof-backed spend. The [claim ledger](CLAIM_LEDGER.md) identifies the evidence for each statement.

The clean-clone install failed during npm registry resolution. Circom, circomlib, circomlibjs, snarkjs and the full package lock were unavailable in the recorded environment. The subsequent laptop installation produced the full npm lock, and the circuit and witness checks passed at all specified depths. Verified ceremony transcripts, exported verifiers, proof-backed settlement receipts and paired timing distributions remain outstanding. [Circuit run](../bench/raw/circuit-2026-12-06T19-05-12.864293+00-00/status.json) The requested static analyzers were unavailable, the optional rapidsnark backend was skipped, and the live Sepolia run remains pending. See the [clean-clone log](../bench/raw/benchmark-2026-12-06T18-54-07.012353+00-00/clean-clone.log) and [environment inventory](ENV.md).

## Privacy and trust assumptions

Deposits expose the sender, amount, owner public key and nonce. Withdrawals expose the amount and recipient. Observers also see transaction submitters, timing, commitments, nullifiers, tree growth and fees. A small effective anonymity set, reused keys or distinctive amounts can identify plausible spends. There is no relayer. Off-chain note delivery requires a confidential authenticated channel. Synthetic fixtures and the public test harness offer no operational privacy.

The design relies on correct Circom constraints, snarkjs proving and verification, compatible Poseidon implementations, sufficient secret entropy and correct deployment of the matching verification key. The artifact has no formal verification. A test passing on a fixture cannot establish cryptographic soundness, zero knowledge or unlinkability. Reuse of a nonce with the same owner key can lock a note. Tree exhaustion can prevent withdrawal, and a busy pool can evict a root before settlement.

Local setup ceremonies are **insecure** and intended only for development and benchmarking. Groth16 relies on the universal transcript and a circuit-specific phase with honest secret destruction. KZG-PLONK relies on the universal structured reference string. A benchmark cannot demonstrate destruction of setup secrets.

## Measurement scope

The conventional token receipt describes one prestate on a local simulated chain. Proof randomness, calldata, storage contents, fork rules and compiler settings can change receipt gas. Host load, thermal conditions, runtime caches and memory pressure can change client timings. Persistent-process RSS measures the whole batch. No backend ranking, Merkle-depth trend, public-network cost or production-security conclusion follows from the current observations.
