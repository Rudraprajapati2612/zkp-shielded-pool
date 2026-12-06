// Synthetic only. This deterministic byte stream must never create real secrets.
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { buildPoseidon } from 'circomlibjs';
import { AbiCoder, keccak256 } from 'ethers';

export const Q = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;
export const publicNames = ['root', 'nullifier', 'outCommitment1', 'outCommitment2',
    'publicOut', 'recipient', 'poolContext'] as const;
export const json = (value: unknown) => JSON.stringify(value,
    (_, item) => typeof item === 'bigint' ? item.toString() : item, 2);

function sampler(seed: string) {
    let counter = 0;
    return () => {
        while (true) {
            const digest = createHash('sha256').update(JSON.stringify(['fixture-v1', seed, counter++])).digest('hex');
            const x = BigInt('0x' + digest);
            if (x > 0n && x < Q) return x;
        }
    };
}

const poseidonReady = buildPoseidon();

export async function fixture(depth: number, operation: string, seed: string,
    amounts?: {inValue: bigint, out1Value: bigint, out2Value: bigint, publicOut: bigint}) {
    if (![8, 12, 16, 20].includes(depth)) throw Error('unsupported depth');
    if (!['transfer', 'withdrawal'].includes(operation)) throw Error('unknown operation');
    const poseidon = await poseidonReady;
    const h = (...xs: bigint[]): bigint => poseidon.F.toObject(poseidon(xs));
    const next = sampler(seed);
    const sk = next(), rho = next();
    const ownerPk = h(1n, sk);
    const out1Pk = h(1n, next()), out1Rho = next();
    const out2Pk = h(1n, next()), out2Rho = next();
    const {inValue, out1Value, out2Value, publicOut} = amounts ?? {
        inValue: 100n, out1Value: 30n, out2Value: operation === 'transfer' ? 70n : 50n,
        publicOut: operation === 'transfer' ? 0n : 20n
    };
    // Three synthetic leaves exercise both left and right branches at index one.
    // Construct levels first, then extract siblings independently of the circuit fold.
    let level = [h(2n, 1n, h(1n, next()), next()), h(2n, inValue, ownerPk, rho),
        h(2n, 2n, h(1n, next()), next())];
    let empty = 0n, index = 1;
    const merklePathElements: bigint[] = [], merklePathIndices: number[] = [];
    for (let i = 0; i < depth; i++) {
        merklePathElements.push(level[index ^ 1] ?? empty);
        merklePathIndices.push(index & 1);
        const parents = [];
        for (let j = 0; j < level.length; j += 2) parents.push(h(level[j], level[j + 1] ?? empty));
        level = parents;
        empty = h(empty, empty);
        index >>= 1;
    }
    const encoded = AbiCoder.defaultAbiCoder().encode(['uint256', 'address'],
        [31337n, '0x0000000000000000000000000000000000000001']);
    return {root: level[0], nullifier: h(3n, sk, rho),
        outCommitment1: h(2n, out1Value, out1Pk, out1Rho),
        outCommitment2: h(2n, out2Value, out2Pk, out2Rho), publicOut,
        recipient: operation === 'withdrawal' ? 0x1234n : 0n, poolContext: BigInt(keccak256(encoded)) % Q,
        inValue, sk, rho, merklePathElements, merklePathIndices, out1Value, out1Pk, out1Rho,
        out2Value, out2Pk, out2Rho};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    const [depth, operation, seed] = process.argv.slice(2);
    if (!seed) throw Error('usage: fixture.ts DEPTH transfer|withdrawal SEED');
    console.log(json(await fixture(Number(depth), operation, seed)));
}
