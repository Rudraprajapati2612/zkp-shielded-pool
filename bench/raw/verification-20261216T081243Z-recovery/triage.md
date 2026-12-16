|Location|Rule|Message|Classification|Reason|
|---|---|---|---|---|
|contracts/VerifierGasProbe.sol:8:1|use-natspec|Missing @title tag in contract 'VerifierGasProbe'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:8:1|use-natspec|Missing @author tag in contract 'VerifierGasProbe'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:8:1|use-natspec|Missing @notice tag in contract 'VerifierGasProbe'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:11:5|use-natspec|Missing @notice tag in function 'groth16'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:11:5|use-natspec|Missing @param tag in function 'groth16'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:11:5|use-natspec|Mismatch in @param names for function 'groth16'. Expected: [verifier, a, b, c, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:16:5|use-natspec|Missing @notice tag in function 'plonk'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:16:5|use-natspec|Missing @param tag in function 'plonk'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:16:5|use-natspec|Mismatch in @param names for function 'plonk'. Expected: [verifier, proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:20:5|use-natspec|Missing @notice tag in function 'throughAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:20:5|use-natspec|Missing @param tag in function 'throughAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:20:5|use-natspec|Mismatch in @param names for function 'throughAdapter'. Expected: [adapter, proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:2:1|one-contract-per-file|Found more than One contract per file. 3 contracts found!|Informational|Related verifier interfaces and adapters are grouped together.|
|contracts/VerifierAdapters.sol:6:1|use-natspec|Missing @title tag in contract 'IVerifierAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:6:1|use-natspec|Missing @author tag in contract 'IVerifierAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:6:1|use-natspec|Missing @notice tag in contract 'IVerifierAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:7:5|use-natspec|Missing @notice tag in function 'verify'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:7:5|use-natspec|Missing @param tag in function 'verify'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:7:5|use-natspec|Mismatch in @param names for function 'verify'. Expected: [proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:10:1|use-natspec|Missing @title tag in contract 'IGroth16Verifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:10:1|use-natspec|Missing @author tag in contract 'IGroth16Verifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:10:1|use-natspec|Missing @notice tag in contract 'IGroth16Verifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:11:5|use-natspec|Missing @notice tag in function 'verifyProof'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:11:5|use-natspec|Missing @param tag in function 'verifyProof'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:11:5|use-natspec|Mismatch in @param names for function 'verifyProof'. Expected: [a, b, c, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:15:1|use-natspec|Missing @title tag in contract 'IPlonkVerifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:15:1|use-natspec|Missing @author tag in contract 'IPlonkVerifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:15:1|use-natspec|Missing @notice tag in contract 'IPlonkVerifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:16:5|use-natspec|Missing @notice tag in function 'verifyProof'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:16:5|use-natspec|Missing @param tag in function 'verifyProof'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:16:5|use-natspec|Mismatch in @param names for function 'verifyProof'. Expected: [proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:19:1|use-natspec|Missing @title tag in contract 'VerifierAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:19:1|use-natspec|Missing @author tag in contract 'VerifierAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:19:1|use-natspec|Missing @notice tag in contract 'VerifierAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:20:5|use-natspec|Missing @notice tag in variable 'verifier'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:20:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/VerifierAdapters.sol:24:5|func-visibility|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|False positive|Solidity 0.8.28 constructor visibility is implicit.|
|contracts/VerifierAdapters.sol:30:1|use-natspec|Missing @title tag in contract 'Groth16Adapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:30:1|use-natspec|Missing @author tag in contract 'Groth16Adapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:30:1|use-natspec|Missing @notice tag in contract 'Groth16Adapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:31:5|func-visibility|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|False positive|Solidity 0.8.28 constructor visibility is implicit.|
|contracts/VerifierAdapters.sol:33:5|use-natspec|Missing @notice tag in function 'verify'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:33:5|use-natspec|Missing @param tag in function 'verify'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:33:5|use-natspec|Mismatch in @param names for function 'verify'. Expected: [proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:41:1|use-natspec|Missing @title tag in contract 'PlonkAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:41:1|use-natspec|Missing @author tag in contract 'PlonkAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:41:1|use-natspec|Missing @notice tag in contract 'PlonkAdapter'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:42:5|func-visibility|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|False positive|Solidity 0.8.28 constructor visibility is implicit.|
|contracts/VerifierAdapters.sol:44:5|use-natspec|Missing @notice tag in function 'verify'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:44:5|use-natspec|Missing @param tag in function 'verify'|Informational|Incomplete interface documentation.|
|contracts/VerifierAdapters.sol:44:5|use-natspec|Mismatch in @param names for function 'verify'. Expected: [proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:8:1|use-natspec|Missing @title tag in contract 'ShieldedPool'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:8:1|use-natspec|Missing @author tag in contract 'ShieldedPool'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:8:1|use-natspec|Missing @notice tag in contract 'ShieldedPool'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:9:5|use-natspec|Missing @notice tag in variable 'FIELD'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:11:5|use-natspec|Missing @notice tag in variable 'noteHasher'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:11:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/ShieldedPool.sol:12:5|use-natspec|Missing @notice tag in variable 'adapter'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:12:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/ShieldedPool.sol:13:5|use-natspec|Missing @notice tag in variable 'spent'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|use-natspec|Missing @notice tag in event 'Deposit'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|use-natspec|Missing @param tag in event 'Deposit'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|use-natspec|Mismatch in @param names for event 'Deposit'. Expected: [index, commitment, value, root], Found: []|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|gas-indexed-events|GC: [value] on Event [Deposit] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:27:5|gas-indexed-events|GC: [root] on Event [Deposit] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:28:5|use-natspec|Missing @notice tag in event 'Transacted'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:28:5|use-natspec|Missing @param tag in event 'Transacted'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:28:5|use-natspec|Mismatch in @param names for event 'Transacted'. Expected: [nullifier, firstIndex, outCommitment1, outCommitment2, publicOut, recipient, root], Found: []|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:28:5|gas-indexed-events|GC: [firstIndex] on Event [Transacted] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:28:5|gas-indexed-events|GC: [outCommitment1] on Event [Transacted] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:28:5|gas-indexed-events|GC: [outCommitment2] on Event [Transacted] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:28:5|gas-indexed-events|GC: [publicOut] on Event [Transacted] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:28:5|gas-indexed-events|GC: [root] on Event [Transacted] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/ShieldedPool.sol:31:5|func-visibility|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|False positive|Solidity 0.8.28 constructor visibility is implicit.|
|contracts/ShieldedPool.sol:47:5|use-natspec|Missing @notice tag in function 'poolContext'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:51:5|use-natspec|Missing @notice tag in function 'deposit'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:51:5|use-natspec|Missing @param tag in function 'deposit'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:51:5|use-natspec|Mismatch in @param names for function 'deposit'. Expected: [ownerPk, rho], Found: []|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:52:13|gas-strict-inequalities|GC: Non strict inequality found. Try converting to a strict one|Informational|Inclusive comparison expresses the field boundary.|
|contracts/ShieldedPool.sol:52:33|gas-strict-inequalities|GC: Non strict inequality found. Try converting to a strict one|Informational|Inclusive comparison expresses the field boundary.|
|contracts/ShieldedPool.sol:62:5|use-natspec|Missing @notice tag in function 'transact'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:62:5|use-natspec|Missing @param tag in function 'transact'|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:62:5|use-natspec|Mismatch in @param names for function 'transact'. Expected: [proof, inputs], Found: []|Informational|Incomplete interface documentation.|
|contracts/ShieldedPool.sol:64:17|gas-strict-inequalities|GC: Non strict inequality found. Try converting to a strict one|Informational|Inclusive comparison expresses the field boundary.|
|contracts/Poseidon.sol:6:1|use-natspec|Missing @title tag in contract 'IPoseidonT3'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:6:1|use-natspec|Missing @author tag in contract 'IPoseidonT3'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:6:1|use-natspec|Missing @notice tag in contract 'IPoseidonT3'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:7:5|use-natspec|Missing @notice tag in function 'poseidon'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:7:5|use-natspec|Missing @param tag in function 'poseidon'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:7:5|use-natspec|Mismatch in @param names for function 'poseidon'. Expected: [input], Found: []|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:10:1|use-natspec|Missing @title tag in contract 'IPoseidonT5'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:10:1|use-natspec|Missing @author tag in contract 'IPoseidonT5'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:10:1|use-natspec|Missing @notice tag in contract 'IPoseidonT5'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:11:5|use-natspec|Missing @notice tag in function 'poseidon'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:11:5|use-natspec|Missing @param tag in function 'poseidon'|Informational|Incomplete interface documentation.|
|contracts/Poseidon.sol:11:5|use-natspec|Mismatch in @param names for function 'poseidon'. Expected: [input], Found: []|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:6:1|use-natspec|Missing @title tag in contract 'MockERC20'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:6:1|use-natspec|Missing @author tag in contract 'MockERC20'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:6:1|use-natspec|Missing @notice tag in contract 'MockERC20'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:7:5|use-natspec|Missing @notice tag in variable 'name'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:7:5|const-name-snakecase|Constant name must be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/MockERC20.sol:8:5|use-natspec|Missing @notice tag in variable 'symbol'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:8:5|const-name-snakecase|Constant name must be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/MockERC20.sol:9:5|use-natspec|Missing @notice tag in variable 'decimals'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:9:5|const-name-snakecase|Constant name must be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/MockERC20.sol:10:5|use-natspec|Missing @notice tag in variable 'totalSupply'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:10:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/MockERC20.sol:11:5|use-natspec|Missing @notice tag in variable 'balanceOf'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:12:5|use-natspec|Missing @notice tag in variable 'allowance'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|use-natspec|Missing @notice tag in event 'Transfer'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|use-natspec|Missing @param tag in event 'Transfer'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|use-natspec|Mismatch in @param names for event 'Transfer'. Expected: [from, to, value], Found: []|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|gas-indexed-events|GC: [value] on Event [Transfer] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/MockERC20.sol:14:5|use-natspec|Missing @notice tag in event 'Approval'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:14:5|use-natspec|Missing @param tag in event 'Approval'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:14:5|use-natspec|Mismatch in @param names for event 'Approval'. Expected: [owner, spender, value], Found: []|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:14:5|gas-indexed-events|GC: [value] on Event [Approval] could be Indexed|Informational|Topic selection is part of the event API.|
|contracts/MockERC20.sol:19:5|func-visibility|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|False positive|Solidity 0.8.28 constructor visibility is implicit.|
|contracts/MockERC20.sol:25:5|use-natspec|Missing @notice tag in function 'transfer'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:25:5|use-natspec|Missing @param tag in function 'transfer'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:25:5|use-natspec|Mismatch in @param names for function 'transfer'. Expected: [to, value], Found: []|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:30:5|use-natspec|Missing @notice tag in function 'approve'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:30:5|use-natspec|Missing @param tag in function 'approve'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:30:5|use-natspec|Mismatch in @param names for function 'approve'. Expected: [spender, value], Found: []|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:36:5|use-natspec|Missing @notice tag in function 'transferFrom'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:36:5|use-natspec|Missing @param tag in function 'transferFrom'|Informational|Incomplete interface documentation.|
|contracts/MockERC20.sol:36:5|use-natspec|Mismatch in @param names for function 'transferFrom'. Expected: [from, to, value], Found: []|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:6:1|use-natspec|Missing @title tag in contract 'IncrementalMerkleTree'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:6:1|use-natspec|Missing @author tag in contract 'IncrementalMerkleTree'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:6:1|use-natspec|Missing @notice tag in contract 'IncrementalMerkleTree'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:7:5|use-natspec|Missing @notice tag in variable 'HISTORY_SIZE'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:8:5|use-natspec|Missing @notice tag in variable 'depth'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:8:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/IncrementalMerkleTree.sol:9:5|use-natspec|Missing @notice tag in variable 'capacity'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:9:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/IncrementalMerkleTree.sol:10:5|use-natspec|Missing @notice tag in variable 'nodeHasher'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:10:5|immutable-vars-naming|Immutable variables name are set to be in capitalized SNAKE_CASE|Informational|Naming convention only.|
|contracts/IncrementalMerkleTree.sol:12:5|use-natspec|Missing @notice tag in variable 'nextIndex'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:13:5|use-natspec|Missing @notice tag in variable 'emptySubtrees'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:14:5|use-natspec|Missing @notice tag in variable 'frontier'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:15:5|use-natspec|Missing @notice tag in variable 'roots'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:16:5|use-natspec|Missing @notice tag in variable 'latestRootSlot'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:17:5|use-natspec|Missing @notice tag in variable 'historyCount'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:23:5|func-visibility|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|False positive|Solidity 0.8.28 constructor visibility is implicit.|
|contracts/IncrementalMerkleTree.sol:40:5|use-natspec|Missing @notice tag in function 'currentRoot'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:44:5|use-natspec|Missing @notice tag in function 'isKnownRoot'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:44:5|use-natspec|Missing @param tag in function 'isKnownRoot'|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:44:5|use-natspec|Mismatch in @param names for function 'isKnownRoot'. Expected: [candidate], Found: []|Informational|Incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:62:25|gas-increment-by-one|GC: For [ nextIndex ] variable, increment/decrement by 1 using: [ ++variable ] to save gas|Informational|Increment syntax recommendation only.|
