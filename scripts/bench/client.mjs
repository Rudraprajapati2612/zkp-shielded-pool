// One process per cold iteration or per warm batch. All timings use a monotonic clock.
import assert from 'node:assert/strict';
import {readFile, appendFile} from 'node:fs/promises';
import {performance} from 'node:perf_hooks';
import {AbiCoder, Interface, getBytes} from 'ethers';
import {checkOrder} from '../../test/proof-signals.mjs';

const [manifestPath, backend, d, operation, stage, mode, first, end, output] = process.argv.slice(2);
const read = async path => JSON.parse(await readFile(path, 'utf8'));
const {depths} = await read(manifestPath);
const common = depths[d], keys = common.backends[backend], inputs = common.inputs[operation];
const emit = async row => appendFile(output, JSON.stringify({backend, depth:Number(d), operation, stage, mode,
    utc:new Date().toISOString(), ...row}) + '\n');
const start = performance.now();
const snark = await import('snarkjs');
const api = snark[backend];
const input = await read(inputs.fixture.path);
const wasm = stage === 'witness' && await readFile(common.wasm.path);
const witness = stage === 'prove' && await readFile(inputs.witness.path);
const key = stage === 'prove' && await readFile(keys.zkey.path);
const vk = stage === 'verify' && await read(keys.vkey.path);
const reference = stage === 'verify' && await read(keys[operation].proof.path);
const signals = stage === 'verify' && await read(keys[operation].public.path);
if (signals) checkOrder(input, signals);
const initializationMs = performance.now() - start;
const pool = new Interface(['function transact(bytes proof, uint256[7] inputs)']);
const abi = AbiCoder.defaultAbiCoder();
for (let i=Number(first); i<Number(end); i++) {
    const warmup = i < 3;
    const tick = performance.now();
    let result, mem;
    if (stage === 'witness') {
        mem = {type:'mem'};
        await snark.wtns.calculate(input, wasm, mem);
    } else if (stage === 'prove') {
        result = await api.prove(key, witness);
    } else {
        result = await api.verify(vk, signals, reference);
    }
    const elapsed = performance.now() - tick;
    const metrics = {[stage + '_ms']:elapsed};
    // Read high water immediately, before serialization. A warm process has
    // a single cumulative high water and cannot provide per-call peak RSS.
    if (mode === 'cold') metrics.peak_rss_kib = process.resourceUsage().maxRSS;
    const row = {iteration:i, warmup, metrics};
    if (mode === 'cold' || i === 0) row.initialization_ms = initializationMs;
    if (stage === 'verify') assert.equal(result, true);
    if (stage === 'witness') assert.ok(mem.data.byteLength > 0);
    if (stage === 'prove') {
        checkOrder(input,result.publicSignals);
        row.proof_json = JSON.stringify(result.proof);
        metrics.proof_json_bytes = Buffer.byteLength(row.proof_json);
        const text = await api.exportSolidityCallData(result.proof,result.publicSignals);
        const args = JSON.parse('[' + text.replace(/\]\s*\[/g, '],[') + ']');
        const vector = args.pop();
        assert.deepEqual(vector.map(BigInt),result.publicSignals.map(BigInt));
        row.proof_abi = abi.encode(backend === 'groth16' ? ['uint256[2]','uint256[2][2]','uint256[2]'] : ['uint256[24]'],args);
        metrics.proof_abi_bytes = getBytes(row.proof_abi).length;
        row.transact_calldata = pool.encodeFunctionData('transact',[row.proof_abi,vector]);
        metrics.transact_calldata_bytes = getBytes(row.transact_calldata).length;
    }
    await emit(row);
}
if (mode === 'warm') await emit({scope:'batch',metrics:{batch_peak_rss_kib:process.resourceUsage().maxRSS}});
process.exit(0);
