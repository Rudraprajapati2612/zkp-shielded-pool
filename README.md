# Shielded ETH transfer experiment

A matched comparison of Groth16 and snarkjs KZG-PLONK. The protocol and proposed measurements are in [SPEC.md](SPEC.md). The environment inventory is in [docs/ENV.md](docs/ENV.md). This repository contains synthetic research data only.

**Local setup ceremonies are NOT secure.** Their sole purpose is development and benchmarking. Anyone retaining setup secrets may be able to forge proofs. Never use these artifacts to custody real funds. Optional Sepolia credentials must come from environment variables only.

## Toolchain

Select the Node version in `.nvmrc` (with nvm, run `nvm use`). Run `make install`, `make circom`, and `make env` from this directory. Circom installs under `.tools/bin`. The native Solidity compiler and npm solc package are recorded separately. Each environment capture creates a fresh raw observation.

The environment stage has a partial offline installation. The exact working npm subset and its lock are in `scripts/offline-tools/`. The package manifest at the repository root describes the intended full installation. Its lock requires registry access. Installation attempts and limited CLI/library smoke checks are preserved in `bench/raw/`. An npm install script failed in the sandbox, so the offline subset was exercised with lifecycle scripts disabled. Full circuit compilation, EVM execution and clean-clone reproduction remain unverified.

## Circuit stage

With the pinned Node environment and dependencies installed, run `make circuit-test`. This command compiles the parameterized relation for each specified depth with optimization disabled, inspects the compiled interface and binding constraints, and exercises witness generation plus independent snarkjs R1CS checks. Run directories under `bench/raw/` retain status, commands, compiler output and test logs. Generated circuit binaries and synthetic witness files stay under `artifacts/build/`.

To emit a deterministic fixture independently, run `node --experimental-strip-types scripts/fixture.ts 8 withdrawal review-seed`. The generator uses a synthetic context and a populated tree for path-direction tests. The one-deposit settlement benchmark uses the deployment-specific context and tree defined in SPEC.md.

## Paired setup and native proofs

After a passing circuit run, use `make prove`. To select an older passing build, run `python3 scripts/proving_stage.py --build-run RUN_ID`. Both backends read the same R1CS, Powers of Tau file and per-operation witness at each depth. Inspect the individual logs under `bench/raw/proving-*/` for acquisition, setup, contribution, exports, proving and verification. Command durations include CLI startup. Native acceptance checks also mutate each public word with the proof held fixed.

The runner sizes a common transcript conservatively from the largest compiled relation. It attempts a public download for a pinned power, checks the published BLAKE2b checksum and verifies the transcript. An unavailable download, a power outside the pinned table or the explicit `--local-ptau` flag selects a **DEV-ONLY** local ceremony. A checksum mismatch stops the run. Groth16 uses a local phase-two contribution in both modes. The optional rapidsnark backend is skipped. See the [upstream prepared transcript table](https://github.com/iden3/snarkjs/tree/v0.7.5#7-prepare-phase-2).

A successful run archives its manifest in the raw run directory and atomically publishes a copy to `artifacts/MANIFEST.json`. Failed runs retain their status and completed command logs. Generated binary keys and witnesses remain in the ignored build directory.

## Solidity contracts

Use `make contracts` with the pinned Node environment. The target compiles the pool, verifier adapters, probes and ERC-20 using native solc, runs a local ERC-20 transfer smoke test and records compiler and static-check output. When circomlibjs is installed it generates deployable PoseidonT3 and PoseidonT5 artifacts. When the proving manifest is available it checks each generated verifier source hash, compiles it and compares its ABI selector to the adapter. The target reports an incomplete run if either dependency is missing.

The Poseidon contracts use the EVM bytecode generator shipped in circomlibjs 0.1.7. Solidity calls its fixed-array uint256 overloads through [Poseidon.sol](contracts/Poseidon.sol). Each generated artifact includes the upstream package version, ABI, creation bytecode and its Keccak digest. In the integration stage, deploy these artifacts and compare their outputs against circomlibjs field values and circuit fixtures before collecting gas. [Upstream generator source](https://app.unpkg.com/circomlibjs@0.1.7/files/src/poseidon_gencontract.js)

## Settlement integration tests

Run `make integration-test` after the circuit and proving stages. The runner compiles the contracts with native solc and creates a fresh Cancun Hardhat network for each backend. It checks the WASM, proving key and generated verifier source against the proving manifest, deploys the corresponding adapter and Poseidon contracts, and generates fresh proofs against the deployed pool address and actual deposit roots. Test cases and transaction hashes appear in each backend's raw log. A passing stage requires both backend suites to complete.

The tests build Merkle levels independently and compare roots, history, frontier, indices, payout and escrow balances, nullifiers and event arguments. Each expected transaction revert is mined and checked for rollback, an empty receipt log and sender gas accounting. A non-conserving statement is checked at proof generation. Capacity tests fill the smallest tree through deposits. At maximum depth they exercise a real deposit and spend, then use a separate test-only constructor to initialize the final-slot boundary.

The offline diagnostic exercises contract wiring using a test hash and an adapter that always returns false. Its raw log is separate from each backend's acceptance evidence. The diagnostic cannot establish Poseidon compatibility, proof binding or successful shielded settlement.

## Benchmarks

Use `make reproduce` for the local pipeline or `make bench` for measurements against existing proving artifacts. Each benchmark attempt gets a fresh raw directory. The analyzer writes [RESULTS.md](RESULTS.md) and run-specific tables and PDF figures. The [benchmark protocol](docs/BENCHMARK_PROTOCOL.md) defines cold and warm processes, units, state resets, timing boundaries and trace accounting.

## Optional Sepolia run

`make sepolia-check` checks the local proving manifest, a passing integration run, a complete matched benchmark and artifact hashes. It runs offline. After local completion, `make sepolia` uses `SEPOLIA_RPC_URL` and `SEPOLIA_PRIVATE_KEY` from the environment and a signer funded with test ETH. The runner checks the RPC chain ID before signing. [Ethereum network identifiers](https://ethereum.org/developers/docs/apis/json-rpc/#net_version)

The testnet observation uses the smallest experimental depth. It deploys shared Poseidon contracts and a verifier, adapter and pool for each backend. Each fresh pool receives a synthetic deposit, an internal transfer and a withdrawal of the full deposit to the submitting address. Pool-specific synthetic note secrets are derived in memory for repeatable recovery. Keep these development deployments for synthetic testnet use only.

Each signed transaction's hash and public unsigned envelope are journaled before submission. Re-running the target reconciles that hash and receipt before advancing. An unresolved transaction or reverted receipt stops the run for inspection. Never use two different signers for the same journal. Completed observations are published once to `bench/raw/sepolia.json` and shown under **Sepolia run** in RESULTS.md. Etherscan source verification is optional and omitted here.
