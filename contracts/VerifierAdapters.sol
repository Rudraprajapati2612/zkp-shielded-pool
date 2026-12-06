// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

// The pool forwards the same vector for either backend. The proof bytes contain
// only the static proof tuple in the order produced by snarkjs soliditycalldata.
interface IVerifierAdapter {
    function verify(bytes calldata proof, uint256[7] calldata inputs) external view returns (bool);
}

interface IGroth16Verifier {
    function verifyProof(uint256[2] calldata a, uint256[2][2] calldata b,
        uint256[2] calldata c, uint256[7] calldata inputs) external view returns (bool);
}

interface IPlonkVerifier {
    function verifyProof(uint256[24] calldata proof, uint256[7] calldata inputs) external view returns (bool);
}

abstract contract VerifierAdapter is IVerifierAdapter {
    address public immutable verifier;
    error MissingVerifier();
    error WrongProofLength();

    constructor(address target) {
        if (target.code.length == 0) revert MissingVerifier();
        verifier = target;
    }
}

contract Groth16Adapter is VerifierAdapter {
    constructor(address target) VerifierAdapter(target) {}

    function verify(bytes calldata proof, uint256[7] calldata inputs) external view returns (bool) {
        if (proof.length != 8 * 32) revert WrongProofLength();
        (uint256[2] memory a, uint256[2][2] memory b, uint256[2] memory c) =
            abi.decode(proof, (uint256[2], uint256[2][2], uint256[2]));
        return IGroth16Verifier(verifier).verifyProof(a, b, c, inputs);
    }
}

contract PlonkAdapter is VerifierAdapter {
    constructor(address target) VerifierAdapter(target) {}

    function verify(bytes calldata proof, uint256[7] calldata inputs) external view returns (bool) {
        if (proof.length != 24 * 32) revert WrongProofLength();
        return IPlonkVerifier(verifier).verifyProof(abi.decode(proof, (uint256[24])), inputs);
    }
}
