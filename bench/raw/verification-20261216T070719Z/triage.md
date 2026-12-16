|Location|Message|Rule|Classification|Reason|
|---|---|---|---|---|
|contracts/VerifierGasProbe.sol:8:1|Missing @title tag in contract 'VerifierGasProbe'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:8:1|Missing @author tag in contract 'VerifierGasProbe'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:8:1|Missing @notice tag in contract 'VerifierGasProbe'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:11:5|Missing @notice tag in function 'groth16'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:11:5|Missing @param tag in function 'groth16'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:11:5|Mismatch in @param names for function 'groth16'. Expected: [verifier, a, b, c, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:16:5|Missing @notice tag in function 'plonk'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:16:5|Missing @param tag in function 'plonk'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:16:5|Mismatch in @param names for function 'plonk'. Expected: [verifier, proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:20:5|Missing @notice tag in function 'throughAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:20:5|Missing @param tag in function 'throughAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierGasProbe.sol:20:5|Mismatch in @param names for function 'throughAdapter'. Expected: [adapter, proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:2:1|Found more than One contract per file. 3 contracts found!|one-contract-per-file|Informational | The related verifier interfaces and adapters share one source file.|
|contracts/VerifierAdapters.sol:6:1|Missing @title tag in contract 'IVerifierAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:6:1|Missing @author tag in contract 'IVerifierAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:6:1|Missing @notice tag in contract 'IVerifierAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:7:5|Missing @notice tag in function 'verify'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:7:5|Missing @param tag in function 'verify'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:7:5|Mismatch in @param names for function 'verify'. Expected: [proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:10:1|Missing @title tag in contract 'IGroth16Verifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:10:1|Missing @author tag in contract 'IGroth16Verifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:10:1|Missing @notice tag in contract 'IGroth16Verifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:11:5|Missing @notice tag in function 'verifyProof'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:11:5|Missing @param tag in function 'verifyProof'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:11:5|Mismatch in @param names for function 'verifyProof'. Expected: [a, b, c, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:15:1|Missing @title tag in contract 'IPlonkVerifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:15:1|Missing @author tag in contract 'IPlonkVerifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:15:1|Missing @notice tag in contract 'IPlonkVerifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:16:5|Missing @notice tag in function 'verifyProof'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:16:5|Missing @param tag in function 'verifyProof'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:16:5|Mismatch in @param names for function 'verifyProof'. Expected: [proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:19:1|Missing @title tag in contract 'VerifierAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:19:1|Missing @author tag in contract 'VerifierAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:19:1|Missing @notice tag in contract 'VerifierAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:20:5|Missing @notice tag in variable 'verifier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:20:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/VerifierAdapters.sol:24:5|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|func-visibility|False positive | Solidity 0.8.28 constructors omit visibility.|
|contracts/VerifierAdapters.sol:30:1|Missing @title tag in contract 'Groth16Adapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:30:1|Missing @author tag in contract 'Groth16Adapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:30:1|Missing @notice tag in contract 'Groth16Adapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:31:5|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|func-visibility|False positive | Solidity 0.8.28 constructors omit visibility.|
|contracts/VerifierAdapters.sol:33:5|Missing @notice tag in function 'verify'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:33:5|Missing @param tag in function 'verify'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:33:5|Mismatch in @param names for function 'verify'. Expected: [proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:41:1|Missing @title tag in contract 'PlonkAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:41:1|Missing @author tag in contract 'PlonkAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:41:1|Missing @notice tag in contract 'PlonkAdapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:42:5|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|func-visibility|False positive | Solidity 0.8.28 constructors omit visibility.|
|contracts/VerifierAdapters.sol:44:5|Missing @notice tag in function 'verify'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:44:5|Missing @param tag in function 'verify'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/VerifierAdapters.sol:44:5|Mismatch in @param names for function 'verify'. Expected: [proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:8:1|Missing @title tag in contract 'ShieldedPool'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:8:1|Missing @author tag in contract 'ShieldedPool'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:8:1|Missing @notice tag in contract 'ShieldedPool'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:9:5|Missing @notice tag in variable 'FIELD'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:11:5|Missing @notice tag in variable 'noteHasher'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:11:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/ShieldedPool.sol:12:5|Missing @notice tag in variable 'adapter'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:12:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/ShieldedPool.sol:13:5|Missing @notice tag in variable 'spent'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|Missing @notice tag in event 'Deposit'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|Missing @param tag in event 'Deposit'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|Mismatch in @param names for event 'Deposit'. Expected: [index, commitment, value, root], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:27:5|GC: [value] on Event [Deposit] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:27:5|GC: [root] on Event [Deposit] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:28:5|Missing @notice tag in event 'Transacted'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:28:5|Missing @param tag in event 'Transacted'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:28:5|Mismatch in @param names for event 'Transacted'. Expected: [nullifier, firstIndex, outCommitment1, outCommitment2, publicOut, recipient, root], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:28:5|GC: [firstIndex] on Event [Transacted] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:28:5|GC: [outCommitment1] on Event [Transacted] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:28:5|GC: [outCommitment2] on Event [Transacted] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:28:5|GC: [publicOut] on Event [Transacted] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:28:5|GC: [root] on Event [Transacted] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/ShieldedPool.sol:31:5|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|func-visibility|False positive | Solidity 0.8.28 constructors omit visibility.|
|contracts/ShieldedPool.sol:47:5|Missing @notice tag in function 'poolContext'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:51:5|Missing @notice tag in function 'deposit'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:51:5|Missing @param tag in function 'deposit'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:51:5|Mismatch in @param names for function 'deposit'. Expected: [ownerPk, rho], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:52:13|GC: Non strict inequality found. Try converting to a strict one|gas-strict-inequalities|Informational | These comparisons express inclusive field boundaries.|
|contracts/ShieldedPool.sol:52:33|GC: Non strict inequality found. Try converting to a strict one|gas-strict-inequalities|Informational | These comparisons express inclusive field boundaries.|
|contracts/ShieldedPool.sol:62:5|Missing @notice tag in function 'transact'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:62:5|Missing @param tag in function 'transact'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:62:5|Mismatch in @param names for function 'transact'. Expected: [proof, inputs], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/ShieldedPool.sol:64:17|GC: Non strict inequality found. Try converting to a strict one|gas-strict-inequalities|Informational | These comparisons express inclusive field boundaries.|
|contracts/Poseidon.sol:6:1|Missing @title tag in contract 'IPoseidonT3'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:6:1|Missing @author tag in contract 'IPoseidonT3'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:6:1|Missing @notice tag in contract 'IPoseidonT3'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:7:5|Missing @notice tag in function 'poseidon'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:7:5|Missing @param tag in function 'poseidon'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:7:5|Mismatch in @param names for function 'poseidon'. Expected: [input], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:10:1|Missing @title tag in contract 'IPoseidonT5'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:10:1|Missing @author tag in contract 'IPoseidonT5'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:10:1|Missing @notice tag in contract 'IPoseidonT5'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:11:5|Missing @notice tag in function 'poseidon'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:11:5|Missing @param tag in function 'poseidon'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/Poseidon.sol:11:5|Mismatch in @param names for function 'poseidon'. Expected: [input], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:6:1|Missing @title tag in contract 'MockERC20'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:6:1|Missing @author tag in contract 'MockERC20'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:6:1|Missing @notice tag in contract 'MockERC20'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:7:5|Missing @notice tag in variable 'name'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:7:5|Constant name must be in capitalized SNAKE_CASE|const-name-snakecase|Informational | Identifier style only.|
|contracts/MockERC20.sol:8:5|Missing @notice tag in variable 'symbol'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:8:5|Constant name must be in capitalized SNAKE_CASE|const-name-snakecase|Informational | Identifier style only.|
|contracts/MockERC20.sol:9:5|Missing @notice tag in variable 'decimals'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:9:5|Constant name must be in capitalized SNAKE_CASE|const-name-snakecase|Informational | Identifier style only.|
|contracts/MockERC20.sol:10:5|Missing @notice tag in variable 'totalSupply'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:10:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/MockERC20.sol:11:5|Missing @notice tag in variable 'balanceOf'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:12:5|Missing @notice tag in variable 'allowance'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|Missing @notice tag in event 'Transfer'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|Missing @param tag in event 'Transfer'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|Mismatch in @param names for event 'Transfer'. Expected: [from, to, value], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:13:5|GC: [value] on Event [Transfer] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/MockERC20.sol:14:5|Missing @notice tag in event 'Approval'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:14:5|Missing @param tag in event 'Approval'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:14:5|Mismatch in @param names for event 'Approval'. Expected: [owner, spender, value], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:14:5|GC: [value] on Event [Approval] could be Indexed|gas-indexed-events|Informational | Topic selection is an event API choice.|
|contracts/MockERC20.sol:19:5|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|func-visibility|False positive | Solidity 0.8.28 constructors omit visibility.|
|contracts/MockERC20.sol:25:5|Missing @notice tag in function 'transfer'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:25:5|Missing @param tag in function 'transfer'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:25:5|Mismatch in @param names for function 'transfer'. Expected: [to, value], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:30:5|Missing @notice tag in function 'approve'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:30:5|Missing @param tag in function 'approve'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:30:5|Mismatch in @param names for function 'approve'. Expected: [spender, value], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:36:5|Missing @notice tag in function 'transferFrom'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:36:5|Missing @param tag in function 'transferFrom'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/MockERC20.sol:36:5|Mismatch in @param names for function 'transferFrom'. Expected: [from, to, value], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:6:1|Missing @title tag in contract 'IncrementalMerkleTree'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:6:1|Missing @author tag in contract 'IncrementalMerkleTree'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:6:1|Missing @notice tag in contract 'IncrementalMerkleTree'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:7:5|Missing @notice tag in variable 'HISTORY_SIZE'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:8:5|Missing @notice tag in variable 'depth'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:8:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/IncrementalMerkleTree.sol:9:5|Missing @notice tag in variable 'capacity'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:9:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/IncrementalMerkleTree.sol:10:5|Missing @notice tag in variable 'nodeHasher'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:10:5|Immutable variables name are set to be in capitalized SNAKE_CASE|immutable-vars-naming|Informational | Identifier style only.|
|contracts/IncrementalMerkleTree.sol:12:5|Missing @notice tag in variable 'nextIndex'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:13:5|Missing @notice tag in variable 'emptySubtrees'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:14:5|Missing @notice tag in variable 'frontier'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:15:5|Missing @notice tag in variable 'roots'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:16:5|Missing @notice tag in variable 'latestRootSlot'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:17:5|Missing @notice tag in variable 'historyCount'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:23:5|Explicitly mark visibility in function (Set ignoreConstructors to true if using solidity >=0.7.0)|func-visibility|False positive | Solidity 0.8.28 constructors omit visibility.|
|contracts/IncrementalMerkleTree.sol:40:5|Missing @notice tag in function 'currentRoot'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:44:5|Missing @notice tag in function 'isKnownRoot'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:44:5|Missing @param tag in function 'isKnownRoot'|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:44:5|Mismatch in @param names for function 'isKnownRoot'. Expected: [candidate], Found: []|use-natspec|Informational | Missing or incomplete interface documentation.|
|contracts/IncrementalMerkleTree.sol:62:25|GC: For [ nextIndex ] variable, increment/decrement by 1 using: [ ++variable ] to save gas|gas-increment-by-one|Informational | Increment style suggestion only.|
