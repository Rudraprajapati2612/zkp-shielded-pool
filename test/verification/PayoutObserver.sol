// Read-only callback observer for the settlement integration suite.
// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

interface PoolView {
    function nextIndex() external view returns (uint256);
    function currentRoot() external view returns (uint256);
}

contract PayoutObserver {
    uint256 public observedIndex;
    uint256 public observedRoot;

    receive() external payable {
        PoolView pool = PoolView(msg.sender);
        observedIndex = pool.nextIndex();
        observedRoot = pool.currentRoot();
    }
}
