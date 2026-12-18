pragma circom 2.2.2;
include "transact.circom";
component main {public [root,nullifier,outCommitment1,outCommitment2,publicOut,recipient,poolContext]} = Transact(20);
