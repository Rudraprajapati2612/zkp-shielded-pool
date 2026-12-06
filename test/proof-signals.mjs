import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';

// Independent ABI oracle: never infer positions from the prover or fixture key order.
const fields = ['root', 'nullifier', 'outCommitment1', 'outCommitment2', 'publicOut',
    'recipient', 'poolContext'];
const modulus = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;

export function checkOrder(input, signals) {
    assert.deepEqual(signals, fields.map(name => input[name]), 'Unexpected public vector');
    for (const value of signals) {
        assert.equal(typeof value, 'string');
        assert.match(value, /^(0|[1-9][0-9]*)$/);
        assert.ok(BigInt(value) < modulus);
    }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    const [backend, ...files] = process.argv.slice(2);
    const [input, signals, vk, proof] = await Promise.all(files.map(async file =>
        JSON.parse(await readFile(file, 'utf8'))));
    checkOrder(input, signals);
    assert.ok(['groth16', 'plonk'].includes(backend));
    const verifier = (await import('snarkjs'))[backend];
    assert.equal(await verifier.verify(vk, signals, proof), true);
    for (const [index, name] of fields.entries()) {
        const changed = [...signals];
        changed[index] = ((BigInt(changed[index]) + 1n) % modulus).toString();
        assert.equal(await verifier.verify(vk, changed, proof), false, 'Unbound ' + name);
    }
    console.log(JSON.stringify({backend, verified: true, order: fields, rejectedMutations: fields}));
    process.exit(0);
}
