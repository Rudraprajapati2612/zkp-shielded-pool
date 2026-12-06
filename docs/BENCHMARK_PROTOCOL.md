# Benchmark protocol

## Entry points and evidence

On Linux x86-64, select the Node/npm versions in the package manifest and provide git, curl, make, the recorded Rust/Cargo toolchain, Python and Pycairo. The analysis environment used here has Pycairo 1.29.2 and libcairo 1.18.6. `make reproduce` installs npm packages, obtains the digest-checked native Solidity compiler, builds the tagged Circom compiler, captures the environment, then runs circuit, proving, contract, integration and benchmark stages sequentially. Consult the README for the outstanding full npm lock. This target requires network access or installed dependencies. There is no Sepolia step.

`make bench` creates a new timestamped directory under `bench/raw/`. It also attempts the ERC-20 measurement independently of the proving artifacts. It renders partial results and exits unsuccessfully if measurements are missing. Keep the run directory intact: samples share its environment, command log and status record. Each sample belongs to its enclosing run. Preserve failed attempts and archived proving-stage logs. Failures stop the affected process or batch. Independent scheduled batches continue when their inputs remain usable.

Run on the same host with unrelated work stopped where possible. The harness leaves host services, frequency scaling and thermal management under the operator's control and samples load, visible thermal zones and CPU governors. An empty sensor map means the kernel exposed no readable matching value. It records the tool versions, affinity, CPU, memory, timestamps, commit and benchmark source digests. Start and end CPU load do not establish a quiescent host throughout a batch.

## Client and setup

At each D in {8, 12, 16, 20}, both backends read the same digest-checked Stage 3 R1CS, WASM, operation fixture and witness. The client workload uses the Stage 2 populated-tree fixtures. The settlement workload uses the one-deposit tree specified below. They measure different endpoints. For each transfer/withdrawal, backend, depth, stage and process mode, discard 3 warmups then retain 30 measured iterations. Alternate backend batch order by depth. Warmups have raw rows labelled warmup. Keep the OS page cache in its ordinary state. Cold denotes a new Node process and makes no claim about disk cache.

| Stage | Timed operation | Outside the operation timer |
|---|---|---|
| Witness | snarkjs WASM witness calculation through materialization in memory | Load input JSON and WASM bytes. WASM instantiation inside the API counts. |
| Prove | snarkjs prove with preloaded proving-key and witness bytes through return of proof and public vector | File reads, public-vector checks, ABI encoding and JSON serialization. |
| Verify | Native snarkjs verification of the saved Stage 3 proof for that operation | Parse key, proof and public vector. A false result fails the worker. |

Workers use a monotonic timer. Cold workers also record parent-observed launch-to-exit time including initialization, validation and output I/O. Warm workers retain inputs and runtime between calls. Record module and input loading time separately as initialization metadata. Linux Node process.resourceUsage().maxRSS is the process high-water RSS in KiB, including runtime and threads. Cold stage samples capture it immediately on API return. Persistent workers report one batch high-water after serialization and warmups. These scopes have distinct metric names.

Proving size metrics use exact byte lengths of compact UTF-8 snarkjs proof JSON, ABI backend proof words alone and complete settlement calldata (including selector). Raw rows preserve the encodings. The proving key size is the zkey file length, measured once per backend/depth. Setup phase times are imported from the referenced Stage 3 raw command logs and include CLI startup. Keep shared transcript acquisition, preparation and verification separate from backend key setup, contributions, checks and exports. Neither setup nor key size is replicated across iterations.

## EVM endpoints

Use fresh Hardhat Cancun chains on chain ID 31337 with native Solidity 0.8.28, Cancun bytecode and optimizer runs set to 200. Deploy hashers, verifier, adapter, pool and probe in the same nonce order for each variant. Verify identical pool address, context and logical prestate across backends. Fee payer, tree fill level, frontier, history, nullifier, escrow, recipient balance, addresses and public vector are recorded where applicable. Each measured transaction starts with fresh EVM transaction access state.

- Measure deposit with an empty tree. Generate each settlement proof against the root containing the single funded leaf. Probe the generated verifier directly, probe the adapter, and call full settlement separately for each operation. Restore the post-deposit chain snapshot before switching operations. The probes do not mutate application storage.
- Measure an ERC-20 transfer from an initially funded deployer to a distinct holder with zero tokens. Verify both final balances. This is an ERC-20 baseline for the specified state and asset behavior.
- Use receipt gasUsed, preserve receipts and transaction input bytes. Identical logical states can still have different calldata gas due to randomized proof bytes. One receipt per fixed endpoint is an exact observation. Avoid treating it as a distribution of newly randomized transactions.
- Report base transaction gas plus zero/nonzero calldata charges as intrinsic gas and the remainder as execution net of refunds. Where Hardhat supplies an opcode trace, sum disjoint buckets. For ERC-20, separate storage from other opcodes and require agreement with the receipt. For settlement, use outer-frame gas before and after each call to include the child's work once. The verifier path includes adapter dispatch. Hash calls, payout, outer storage and remaining execution have distinct buckets. The difference between gross cost and receipt gas is the applied refund. A trace that cannot be classified is labelled unavailable. Never add nested verifier gas to the enclosing adapter path.

## Analysis

`python3 scripts/analyze.py bench/raw/RUN_ID` reads that run's raw files and writes RESULTS.md, a CSV table and a single-column PDF with embedded fonts. `make analyze` selects the most recent finished benchmark run. Groups are metric, backend, depth, operation, stage and process mode. Report median, IQR, min, max and observed n. Quartiles use linear interpolation on the sorted sample (type 7). A singleton has zero descriptive IQR and provides no dispersion estimate. Missing observations stay missing. The PDF shows medians and quartile intervals on separate metric scales. Claims in a partial run are limited to its observed endpoints.
