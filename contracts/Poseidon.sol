// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

// circomlibjs generates deployable bytecode. T denotes state width, so a
// T3 contract absorbs two input words. See scripts/poseidon-contracts.mjs.
interface IPoseidonT3 {
    function poseidon(uint256[2] calldata input) external pure returns (uint256);
}

interface IPoseidonT5 {
    function poseidon(uint256[4] calldata input) external pure returns (uint256);
}
