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
