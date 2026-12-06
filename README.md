# Shielded ETH transfer experiment

A matched comparison of Groth16 and snarkjs KZG-PLONK. The protocol and proposed measurements are in [SPEC.md](SPEC.md). The environment inventory is in [docs/ENV.md](docs/ENV.md). This repository contains synthetic research data only.

**Local setup ceremonies are NOT secure.** Their sole purpose is development and benchmarking. Anyone retaining setup secrets may be able to forge proofs. Never use these artifacts to custody real funds. Optional Sepolia credentials must come from environment variables only.

## Toolchain

Select the Node version in `.nvmrc` (with nvm, run `nvm use`). Run `make install`, `make circom`, and `make env` from this directory. Circom installs under `.tools/bin`. The native Solidity compiler and npm solc package are recorded separately. Each environment capture creates a fresh raw observation.

The environment stage has a partial offline installation. The exact working npm subset and its lock are in `scripts/offline-tools/`. The package manifest at the repository root describes the intended full installation. Its lock requires registry access. Installation attempts and limited CLI/library smoke checks are preserved in `bench/raw/`. An npm install script failed in the sandbox, so the offline subset was exercised with lifecycle scripts disabled. Full circuit compilation, EVM execution and clean-clone reproduction remain unverified.

## Circuit stage

With the pinned Node environment and dependencies installed, run `make circuit-test`. This command compiles the parameterized relation for each specified depth with optimization disabled, inspects the compiled interface and binding constraints, and exercises witness generation plus independent snarkjs R1CS checks. Run directories under `bench/raw/` retain status, commands, compiler output and test logs. Generated circuit binaries and synthetic witness files stay under `artifacts/build/`.

To emit a deterministic fixture independently, run `node --experimental-strip-types scripts/fixture.ts 8 withdrawal review-seed`. The generator uses a synthetic context and a populated tree for path-direction tests. The one-deposit settlement benchmark uses the deployment-specific context and tree defined in SPEC.md.
