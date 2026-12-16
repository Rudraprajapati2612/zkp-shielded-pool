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

export async function verifySignals(backend, input, signals, vk, proof) {
    checkOrder(input, signals);
    assert.ok(['groth16', 'plonk'].includes(backend));
    assert.equal(vk.protocol, backend);
    assert.equal(proof.protocol, backend);
    assert.equal(vk.nPublic, fields.length);
    if (backend === 'groth16') {
        // IC[0] is the constant. Exported finite points have normalized Z = 1.
        assert.equal(vk.IC.length, fields.length + 1);
        for (const [index, name] of fields.entries()) {
            const point = vk.IC[index + 1];
            assert.ok(Array.isArray(point) && point.length === 3, 'Malformed IC for ' + name);
            assert.equal(point[2], '1', 'Infinite or unnormalized IC for ' + name);
        }
    }
    const verifier = (await import('snarkjs'))[backend];
    assert.equal(await verifier.verify(vk, signals, proof), true);
    for (const [index, name] of fields.entries()) {
        const changed = [...signals];
        changed[index] = ((BigInt(changed[index]) + 1n) % modulus).toString();
        assert.equal(await verifier.verify(vk, changed, proof), false, 'Unbound ' + name);
    }
    return {backend, verified: true, order: fields, rejectedMutations: fields,
        finiteIC: backend === 'groth16' ? fields.length : undefined};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    const [backend, ...files] = process.argv.slice(2);
    const [input, signals, vk, proof] = await Promise.all(files.map(async file =>
        JSON.parse(await readFile(file, 'utf8'))));
    console.log(JSON.stringify(await verifySignals(backend, input, signals, vk, proof)));
    process.exit(0);
}
