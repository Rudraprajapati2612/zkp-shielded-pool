#!/usr/bin/env bash
# Run from the repository root after the local prover manifest is available.
set -euo pipefail
mkdir -p artifacts/build
build=$(mktemp -d "$PWD/artifacts/build/regression-XXXXXXXX")
echo "Regression build $build"
compiler=(.tools/bin/solc --optimize --optimize-runs 200 --evm-version cancun --combined-json abi,bin)
"${compiler[@]}" contracts/*.sol test/verification/PayoutObserver.sol > "$build/suite.json"
node scripts/poseidon-contracts.mjs "$build"
for backend in groth16 plonk; do
    verifier=$(node -e '
        const f = require("node:fs");
        const assert = require("node:assert/strict");
        const sha = require("node:crypto").createHash;
        const manifest = require("./artifacts/MANIFEST.json");
        const depth = manifest.depths[8];
        const files = depth.backends[process.argv[1]];
        for (const entry of [depth.wasm, files.verifier, files.zkey]) {
            assert.equal(sha("sha256").update(f.readFileSync(entry.path)).digest("hex"), entry.sha256);
        }
        console.log(files.verifier.path);
    ' "$backend")
    "${compiler[@]}" "$verifier" > "$build/$backend-8.json"
    for check in history payout; do
        echo "$backend $check"
        node test/verification/settlement-order.mjs "$build" "$backend" "$check"
    done
done
cat > "$build/main.circom" <<'CIRCOM'
pragma circom 2.2.2;
include "transact.circom";
component main {public [root,nullifier,outCommitment1,outCommitment2,publicOut,recipient,poolContext]} = Transact(8);
CIRCOM
.tools/bin/circom "$build/main.circom" -l circuits -l node_modules --O1 --r1cs --sym -o "$build"
node_modules/.bin/snarkjs r1cs export json "$build/main.r1cs" "$build/constraints.json"
for check in bits owner; do
    python3 test/verification/relation_checks.py "$build" "$check"
done
