// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

import {IGroth16Verifier, IPlonkVerifier, IVerifierAdapter} from "./VerifierAdapters.sol";

// Non-view ABI lets the benchmark obtain receipts. No event or storage write
// is required: success returns normally and a false verification reverts.
contract VerifierGasProbe {
    error VerificationFailed();

    function groth16(IGroth16Verifier verifier, uint256[2] calldata a, uint256[2][2] calldata b,
        uint256[2] calldata c, uint256[7] calldata inputs) external {
        if (!verifier.verifyProof(a, b, c, inputs)) revert VerificationFailed();
    }

    function plonk(IPlonkVerifier verifier, uint256[24] calldata proof, uint256[7] calldata inputs) external {
        if (!verifier.verifyProof(proof, inputs)) revert VerificationFailed();
    }

    function throughAdapter(IVerifierAdapter adapter, bytes calldata proof, uint256[7] calldata inputs) external {
        if (!adapter.verify(proof, inputs)) revert VerificationFailed();
    }
}
