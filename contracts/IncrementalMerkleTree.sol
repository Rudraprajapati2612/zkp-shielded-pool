// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

import {IPoseidonT3} from "./Poseidon.sol";

abstract contract IncrementalMerkleTree {
    uint256 public constant HISTORY_SIZE = 32;
    uint256 public immutable depth;
    uint256 public immutable capacity;
    IPoseidonT3 public immutable nodeHasher;

    uint256 public nextIndex;
    uint256[20] public emptySubtrees;
    uint256[20] public frontier;
    uint256[HISTORY_SIZE] public roots;
    uint256 public latestRootSlot;
    uint256 public historyCount;

    error UnsupportedDepth();
    error MissingContract(address target);
    error InsufficientTreeCapacity();

    constructor(uint256 treeDepth, IPoseidonT3 hasher) {
        if (treeDepth != 8 && treeDepth != 12 && treeDepth != 16 && treeDepth != 20) {
            revert UnsupportedDepth();
        }
        if (address(hasher).code.length == 0) revert MissingContract(address(hasher));
        depth = treeDepth;
        capacity = uint256(1) << treeDepth;
        nodeHasher = hasher;
        uint256 empty;
        for (uint256 level; level < treeDepth; ++level) {
            emptySubtrees[level] = empty;
            empty = hasher.poseidon([empty, empty]);
        }
        roots[0] = empty;
        historyCount = 1;
    }

    function currentRoot() external view returns (uint256) {
        return roots[latestRootSlot];
    }

    function isKnownRoot(uint256 candidate) public view returns (bool) {
        // Search newest first. Never read a ring slot until it has been initialized.
        uint256 slot = latestRootSlot;
        uint256 count = historyCount;
        for (uint256 i; i < count; ++i) {
            if (roots[slot] == candidate) return true;
            slot = (slot + HISTORY_SIZE - 1) % HISTORY_SIZE;
        }
        return false;
    }

    function _requireSpace(uint256 leaves) internal view {
        if (leaves > capacity - nextIndex) revert InsufficientTreeCapacity();
    }

    // Caller reserves capacity for the entire operation before the first append.
    // Returning the root lets settlement publish only the completed update.
    function _append(uint256 leaf) internal returns (uint256 node) {
        uint256 index = nextIndex++;
        node = leaf;
        for (uint256 level; level < depth; ++level) {
            if ((index & 1) == 0) {
                frontier[level] = node;
                node = nodeHasher.poseidon([node, emptySubtrees[level]]);
            } else {
                node = nodeHasher.poseidon([frontier[level], node]);
            }
            index >>= 1;
        }
    }

    function _publish(uint256 root) internal {
        latestRootSlot = (latestRootSlot + 1) % HISTORY_SIZE;
        roots[latestRootSlot] = root;
        if (historyCount < HISTORY_SIZE) ++historyCount;
    }
}
