// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

import {ShieldedPool} from "../../contracts/ShieldedPool.sol";
import {IPoseidonT3, IPoseidonT5} from "../../contracts/Poseidon.sol";
import {IVerifierAdapter} from "../../contracts/VerifierAdapters.sol";

// Exercise a second guarded entry once, using a zero-value deposit. The
// callback succeeds only if the pool reports its specific shared-lock error.
contract CallbackRecipient {
    uint256 public payouts;

    receive() external payable {
        try ShieldedPool(msg.sender).deposit(0, 0) {
            revert("guard missing");
        } catch (bytes memory reason) {
            require(keccak256(reason) == keccak256(abi.encodeWithSelector(ShieldedPool.ReentrantCall.selector)));
        }
        ++payouts;
    }
}

contract RejectingRecipient {
    receive() external payable { revert(); }
}

// Isolated maximum-depth boundary fixture. The first capacity-1 slots
// are modelled as zero leaves. No storage setter exists after deployment.
contract LastSlotPool is ShieldedPool {
    constructor(IPoseidonT3 nodes, IPoseidonT5 notes, IVerifierAdapter adapter)
        ShieldedPool(20, nodes, notes, adapter)
    {
        nextIndex = capacity - 1;
        for (uint256 i; i < depth; ++i) frontier[i] = emptySubtrees[i];
    }
}

// Offline wiring diagnostic only. This contract can never authorize a spend.
contract DiagnosticDependencies is IPoseidonT3, IPoseidonT5, IVerifierAdapter {
    uint256 private constant Q = 21888242871839275222246405745257275088548364400416034343698204186575808495617;
    function poseidon(uint256[2] calldata x) external pure returns (uint256) {
        return uint256(keccak256(abi.encode(x))) % Q;
    }
    function poseidon(uint256[4] calldata x) external pure returns (uint256) {
        return uint256(keccak256(abi.encode(x))) % Q;
    }
    function verify(bytes calldata, uint256[7] calldata) external pure returns (bool) { return false; }
}
