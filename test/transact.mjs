import assert from 'node:assert/strict';
import {readFile, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {wtns} from 'snarkjs';
import {fixture, json, publicNames, Q} from '../scripts/fixture.ts';

const [dir, d] = process.argv.slice(2);
const depth = Number(d);
const r1cs = join(dir, 'main.r1cs');
const wasm = join(dir, 'main_js/main.wasm');
const witnessFile = join(dir, 'test.wtns');
async function calculate(input) {
    // Field canonicality is an encoding rule. WASM may reduce integers modulo q.
    for (const x of Object.values(input).flat()) {
        if (BigInt(x) < 0n || BigInt(x) >= Q) throw RangeError('noncanonical field element');
    }
    await wtns.calculate(JSON.parse(json(input)), wasm, witnessFile);
}

const ok = name => console.log(JSON.stringify({depth, test: name, result: 'pass'}));
const transfer = await fixture(depth, 'transfer', 'stage-two');
const withdrawal = await fixture(depth, 'withdrawal', 'stage-two');
for (const [name, input] of Object.entries({transfer, withdrawal})) {
    await writeFile(join(dir, name + ".json"), json(input) + "\n");
    await calculate(input);
    assert.equal(await wtns.check(r1cs, witnessFile), true);
    const values = await wtns.exportJson(witnessFile);
    assert.deepEqual(values.slice(1, 8).map(BigInt), publicNames.map(key => input[key]));
    ok(name + ' and public order');
}

// The pinned WTNS v2 format stores little-endian scalars in section two.
// Edit only one public wire, retaining every internal wire of the valid witness.
const original = await readFile(witnessFile);
assert.equal(original.toString('ascii', 0, 4), 'wtns');
assert.equal(original.readUInt32LE(4), 2);
const sections = new Map();
let pos = 12;
for (let i = 0; i < original.readUInt32LE(8); i++) {
    const length = Number(original.readBigUInt64LE(pos + 4));
    sections.set(original.readUInt32LE(pos), pos + 12);
    pos += 12 + length;
}
assert.equal(pos, original.length);
const width = original.readUInt32LE(sections.get(1));
assert.equal(width, 32);
for (const key of ['recipient', 'poolContext']) {
    const copy = Buffer.from(original);
    const offset = sections.get(2) + width * (1 + publicNames.indexOf(key));
    const expected = Buffer.from(withdrawal[key].toString(16).padStart(64, '0'), 'hex').reverse();
    assert.deepEqual(copy.subarray(offset, offset + width), expected);
    copy[offset] ^= 1;
    const modified = join(dir, key + '.wtns');
    await writeFile(modified, copy);
    // snarkjs 0.7.5 calls logger.warn when a constraint rejects the witness.
    assert.equal(await wtns.check(r1cs, modified, console), false);
    ok('fixed witness changed ' + key);
}

const max = (1n << 64n) - 1n;
async function balanced(inValue, out1Value, out2Value, publicOut) {
    return fixture(depth, publicOut ? 'withdrawal' : 'transfer', 'stage-two',
        {inValue, out1Value, out2Value, publicOut});
}
await calculate(await balanced(max, max, 0n, 0n));
assert.equal(await wtns.check(r1cs, witnessFile), true);
ok('uint64 maximum');

const negatives = {
    'wrong sk': {...transfer, sk: transfer.sk + 1n},
    'wrong path': {...transfer, merklePathElements: transfer.merklePathElements.map((x,i) => i ? x : x+1n)},
    'reversed branch': {...transfer, merklePathIndices: transfer.merklePathIndices.map((x,i) => i ? x : 1-x)},
    'nonbit branch': {...transfer, merklePathIndices: transfer.merklePathIndices.map((x,i) => i ? x : 2)},
    'wrong root': {...transfer, root: transfer.root + 1n},
    'wrong nullifier': {...transfer, nullifier: transfer.nullifier + 1n},
    'wrong first commitment': {...transfer, outCommitment1: transfer.outCommitment1 + 1n},
    'wrong second commitment': {...transfer, outCommitment2: transfer.outCommitment2 + 1n},
    'nonconservation with consistent hashes': await balanced(100n, 30n, 71n, 0n),
    'missing withdrawal recipient': {...withdrawal, recipient: 0n},
    'unexpected transfer recipient': {...transfer, recipient: 1n},
    'oversized address': {...withdrawal, recipient: 1n << 160n},
    'input overflow': await balanced(max+1n, max, 1n, 0n),
    'first output wraps field': await balanced(0n, Q-1n, 1n, 0n),
    'second output wraps field': await balanced(0n, 1n, Q-1n, 0n),
    'public payout wraps field': await balanced(0n, 1n, 0n, Q-1n)
};
for (const [name, input] of Object.entries(negatives)) {
    await assert.rejects(() => calculate(input), /assert|constraint/i);
    ok(name);
}
await assert.rejects(() => calculate({...transfer, poolContext: Q}), /noncanonical/);
ok('noncanonical encoding');
process.exit(0); // snarkjs may keep worker threads alive after the checks finish.
