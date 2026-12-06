// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

import {IPoseidonT3, IPoseidonT5} from "./Poseidon.sol";
import {IncrementalMerkleTree} from "./IncrementalMerkleTree.sol";
import {IVerifierAdapter} from "./VerifierAdapters.sol";

contract ShieldedPool is IncrementalMerkleTree {
    uint256 public constant FIELD = 21888242871839275222246405745257275088548364400416034343698204186575808495617;
    uint256 private constant DOMAIN_NOTE = 2;
    IPoseidonT5 public immutable noteHasher;
    IVerifierAdapter public immutable adapter;
    mapping(uint256 => bool) public spent;

    // Both state-changing entry points share the lock, including during payout.
    uint256 private lock = 1;
    error ReentrantCall();
    error NoncanonicalField();
    error InvalidAmount();
    error InvalidRecipient();
    error WrongContext();
    error UnknownRoot();
    error NullifierUsed();
    error InvalidProof();
    error PayoutFailed();

    event Deposit(uint256 indexed index, uint256 indexed commitment, uint256 value, uint256 root);
    event Transacted(uint256 indexed nullifier, uint256 firstIndex, uint256 outCommitment1,
        uint256 outCommitment2, uint256 publicOut, address indexed recipient, uint256 root);

    constructor(uint256 treeDepth, IPoseidonT3 nodes, IPoseidonT5 notes, IVerifierAdapter proofs)
        IncrementalMerkleTree(treeDepth, nodes)
    {
        if (address(notes).code.length == 0) revert MissingContract(address(notes));
        if (address(proofs).code.length == 0) revert MissingContract(address(proofs));
        noteHasher = notes;
        adapter = proofs;
    }

    modifier nonReentrant() {
        if (lock != 1) revert ReentrantCall();
        lock = 2;
        _;
        lock = 1;
    }

    function poolContext() public view returns (uint256) {
        return uint256(keccak256(abi.encode(block.chainid, address(this)))) % FIELD;
    }

    function deposit(uint256 ownerPk, uint256 rho) external payable nonReentrant {
        if (ownerPk >= FIELD || rho >= FIELD) revert NoncanonicalField();
        if (msg.value == 0 || msg.value > type(uint64).max) revert InvalidAmount();
        _requireSpace(1);
        uint256 commitment = noteHasher.poseidon([DOMAIN_NOTE, msg.value, ownerPk, rho]);
        uint256 index = nextIndex;
        uint256 root = _append(commitment);
        _publish(root);
        emit Deposit(index, commitment, msg.value, root);
    }

    function transact(bytes calldata proof, uint256[7] calldata inputs) external nonReentrant {
        for (uint256 i; i < inputs.length; ++i) {
            if (inputs[i] >= FIELD) revert NoncanonicalField();
        }
        uint256 amount = inputs[4];
        if (amount > type(uint64).max) revert InvalidAmount();
        if (inputs[5] > type(uint160).max || (amount == 0) != (inputs[5] == 0)) revert InvalidRecipient();
        address recipient = address(uint160(inputs[5]));
        if (inputs[6] != poolContext()) revert WrongContext();
        if (!isKnownRoot(inputs[0])) revert UnknownRoot();
        uint256 nullifier = inputs[1];
        if (spent[nullifier]) revert NullifierUsed();
        _requireSpace(2);
        if (!adapter.verify(proof, inputs)) revert InvalidProof();

        spent[nullifier] = true;
        uint256 firstIndex = nextIndex;
        _append(inputs[2]);
        uint256 root = _append(inputs[3]);
        _publish(root);
        emit Transacted(nullifier, firstIndex, inputs[2], inputs[3], amount, recipient, root);
        if (amount != 0) {
            (bool paid,) = payable(recipient).call{value: amount}("");
            if (!paid) revert PayoutFailed();
        }
    }
}
