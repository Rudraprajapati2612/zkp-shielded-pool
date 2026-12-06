# Shielded ETH transfer experiment

A matched comparison of Groth16 and snarkjs KZG-PLONK. The protocol and proposed measurements are in [SPEC.md](SPEC.md). The environment inventory is in [docs/ENV.md](docs/ENV.md). This repository contains synthetic research data only.

**Local setup ceremonies are NOT secure.** Their sole purpose is development and benchmarking. Anyone retaining setup secrets may be able to forge proofs. Never use these artifacts to custody real funds. Optional Sepolia credentials must come from environment variables only.

## Toolchain

Select the Node version in `.nvmrc` (with nvm, run `nvm use`). Run `make install`, `make circom`, and `make env` from this directory. Circom installs under `.tools/bin`. The native Solidity compiler and npm solc package are recorded separately. Each environment capture creates a fresh raw observation.

The environment stage has a partial offline installation. The exact working npm subset and its lock are in `scripts/offline-tools/`. The package manifest at the repository root describes the intended full installation. Its lock requires registry access. Installation attempts and limited CLI/library smoke checks are preserved in `bench/raw/`. An npm install script failed in the sandbox, so the offline subset was exercised with lifecycle scripts disabled. Full circuit compilation, EVM execution and clean-clone reproduction remain unverified.
