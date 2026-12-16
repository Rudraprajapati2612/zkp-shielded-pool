// Required by make integration-test. Run from the repository root.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {verifySignals} from '../proof-signals.mjs';

async function checkedJson({path, sha256}) {
    const bytes = await readFile(path);
    assert.equal(createHash('sha256').update(bytes).digest('hex'), sha256,
        'Artifact digest mismatch: ' + path);
    return JSON.parse(bytes);
}

const manifest = JSON.parse(await readFile('artifacts/MANIFEST.json', 'utf8'));
for (const depth of [8, 12, 16, 20]) {
    const record = manifest.depths[depth];
    for (const backend of ['groth16', 'plonk']) {
        const files = record.backends[backend];
        const vk = await checkedJson(files.vkey);
        for (const mode of ['transfer', 'withdrawal']) {
            const [input, signals, proof] = await Promise.all([
                checkedJson(record.inputs[mode].fixture),
                checkedJson(files[mode].public),
                checkedJson(files[mode].proof)
            ]);
            const result = await verifySignals(backend, input, signals, vk, proof);
            console.log(JSON.stringify({run: manifest.run, depth, mode, ...result}));
        }
    }
}
process.exit(0); // snarkjs keeps its WASM worker pool alive.
