pragma circom 2.2.2;

include "circomlib/circuits/poseidon.circom";
include "circomlib/circuits/comparators.circom";
include "circomlib/circuits/bitify.circom";

template NoteCommitment() {
    signal input value;
    signal input ownerPk;
    signal input rho;
    signal output leaf;
    component hash = Poseidon(4);
    hash.inputs[0] <== 2;
    hash.inputs[1] <== value;
    hash.inputs[2] <== ownerPk;
    hash.inputs[3] <== rho;
    leaf <== hash.out;
}

template Membership(D) {
    signal input leaf;
    signal input siblings[D];
    signal input indices[D];
    signal output root;
    signal nodes[D + 1];
    signal offset[D];
    component hashes[D];
    nodes[0] <== leaf;
    for (var i = 0; i < D; i++) {
        indices[i] * (indices[i] - 1) === 0;
        // A right child swaps positions with its left sibling.
        offset[i] <== indices[i] * (siblings[i] - nodes[i]);
        hashes[i] = Poseidon(2);
        hashes[i].inputs[0] <== nodes[i] + offset[i];
        hashes[i].inputs[1] <== siblings[i] - offset[i];
        nodes[i + 1] <== hashes[i].out;
    }
    root <== nodes[D];
}

template Transact(D) {
    signal input root;
    signal input nullifier;
    signal input outCommitment1;
    signal input outCommitment2;
    signal input publicOut;
    signal input recipient;
    signal input poolContext;

    signal input inValue;
    signal input sk;
    signal input rho;
    signal input merklePathElements[D];
    signal input merklePathIndices[D];
    signal input out1Value;
    signal input out1Pk;
    signal input out1Rho;
    signal input out2Value;
    signal input out2Pk;
    signal input out2Rho;

    component zeroSk = IsZero();
    zeroSk.in <== sk;
    zeroSk.out === 0;
    component pk = Poseidon(2);
    pk.inputs[0] <== 1;
    pk.inputs[1] <== sk;
    component nf = Poseidon(3);
    nf.inputs[0] <== 3;
    nf.inputs[1] <== sk;
    nf.inputs[2] <== rho;
    nf.out === nullifier;

    component spent = NoteCommitment();
    spent.value <== inValue;
    spent.ownerPk <== pk.out;
    spent.rho <== rho;
    component path = Membership(D);
    path.leaf <== spent.leaf;
    for (var i = 0; i < D; i++) {
        path.siblings[i] <== merklePathElements[i];
        path.indices[i] <== merklePathIndices[i];
    }
    path.root === root;

    component first = NoteCommitment();
    first.value <== out1Value;
    first.ownerPk <== out1Pk;
    first.rho <== out1Rho;
    first.leaf === outCommitment1;
    component second = NoteCommitment();
    second.value <== out2Value;
    second.ownerPk <== out2Pk;
    second.rho <== out2Rho;
    second.leaf === outCommitment2;

    component inRange = Num2Bits(64);
    component firstRange = Num2Bits(64);
    component secondRange = Num2Bits(64);
    component publicRange = Num2Bits(64);
    inRange.in <== inValue;
    firstRange.in <== out1Value;
    secondRange.in <== out2Value;
    publicRange.in <== publicOut;
    inValue === out1Value + out2Value + publicOut;

    component addressRange = Num2Bits(160);
    addressRange.in <== recipient;
    component noPayout = IsZero();
    component noRecipient = IsZero();
    noPayout.in <== publicOut;
    noRecipient.in <== recipient;
    noPayout.out === noRecipient.out;

    // Internal wires keep both public scalars in nonlinear constraints.
    // Pool identity is checked separately by the settlement contract.
    signal recipientSquare <== recipient * recipient;
    signal contextSquare <== poolContext * poolContext;
}
