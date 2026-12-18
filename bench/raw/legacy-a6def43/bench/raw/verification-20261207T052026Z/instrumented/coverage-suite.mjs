// Run inside a fresh in-process Hardhat chain per backend via make integration-test.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHardhatRuntimeEnvironment} from 'hardhat/hre';
import {AbiCoder, BrowserProvider, ContractFactory, ZeroAddress, getAddress, keccak256, toBeHex} from 'ethers';

const [root, build, backend] = process.argv.slice(2);
const {ReferenceTree} = await import(pathToFileURL(join(root, 'test/integration-tree.mjs')));
const load = async path => JSON.parse(await readFile(path, 'utf8'));
const encode = AbiCoder.defaultAbiCoder();
const Q = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;
const stringify = value => JSON.stringify(value, (_, x) => typeof x === 'bigint' ? x.toString() : x);
const report = (test, details = {}) => console.log(stringify({backend, test, ...details, result:'passed'}));
const diagnostic = backend === 'diagnostic';
const artifacts = (await load(join(build, 'suite.json'))).contracts;
const manifest = diagnostic ? undefined : await load(join(root, 'artifacts/MANIFEST.json'));
const hasher = diagnostic ? undefined : await (await import('circomlibjs')).buildPoseidon();
const snark = diagnostic ? undefined : await import('snarkjs');
function hash(...words) {
    if (diagnostic) return BigInt(keccak256(encode.encode([`uint256[${words.length}]`], [words]))) % Q;
    return hasher.F.toObject(hasher(words));
}

const hre = await createHardhatRuntimeEnvironment({networks: {local: {
    type:'edr-simulated', chainType:'l1', chainId:31337, hardfork:'cancun',
    throwOnTransactionFailures:false, throwOnCallFailures:true
}}});
const hits = new Set(); hre.hooks.registerHandlers('network',{onCoverageData:async (_,data)=>{for(const t of data) hits.add(t);}}); const network = await hre.network.connect('local');
const provider = new BrowserProvider(network.provider, undefined, {cacheTimeout:-1});
provider.pollingInterval = 20;
const sender = await provider.getSigner(0);
const receiver = await (await provider.getSigner(1)).getAddress();
const other = await (await provider.getSigner(2)).getAddress();
const balance = async address => BigInt(await network.provider.request({method:'eth_getBalance', params:[address,'latest']}));
const address = contract => contract.getAddress();
async function deploy(artifact, ...args) {
    const factory = new ContractFactory(artifact.abi, artifact.bytecode ?? '0x' + artifact.bin, sender);
    const contract = await factory.deploy(...args);
    await contract.waitForDeployment();
    return contract;
}
function compiled(name) {
    const matches = Object.entries(artifacts).filter(([key]) => key.endsWith(':' + name));
    assert.equal(matches.length, 1);
    return matches[0][1];
}

let nodeHash, noteHash, adapter, pool, tree, depth, context;
let nonce = 0n;
function note(value) {
    // Small, distinct synthetic note secrets/nonces are public test data.
    ++nonce;
    const sk = 100n + nonce, rho = 10000n + nonce, pk = hash(1n, sk);
    return {sk, rho, pk, value, leaf:hash(2n, value, pk, rho)};
}
async function start(d, boundary = false) {
    depth = d;
    tree = new ReferenceTree(d, hash);
    if (diagnostic) {
        nodeHash = noteHash = adapter = await deploy(compiled('DiagnosticDependencies'));
    } else {
        nodeHash = await deploy(await load(join(build, 'PoseidonT3.json')));
        noteHash = await deploy(await load(join(build, 'PoseidonT5.json')));
        const {contracts} = await load(join(build, backend + '-' + d + '.json'));
        const verifiers = Object.values(contracts).filter(c => c.bin && c.abi.some(f => f.name === 'verifyProof'));
        assert.equal(verifiers.length, 1);
        const verifier = await deploy(verifiers[0]);
        adapter = await deploy(compiled(backend === 'groth16' ? 'Groth16Adapter' : 'PlonkAdapter'), await address(verifier));
    }
    const deps = await Promise.all([nodeHash, noteHash, adapter].map(address));
    pool = boundary ? await deploy(compiled('LastSlotPool'), ...deps) : await deploy(compiled('ShieldedPool'), d, ...deps);
    if (boundary) tree.count = 2 ** d - 1;
    context = BigInt(keccak256(encode.encode(['uint256','address'], [31337,await address(pool)]))) % Q;
    assert.equal(await pool.poolContext(), context);
    assert.equal(await pool.currentRoot(), tree.root);
    assert.equal(await pool.nextIndex(), BigInt(tree.count));
}
function poolEvents(receipt) {
    return receipt.logs.filter(log => log.address.toLowerCase() === pool.target.toLowerCase())
        .map(log => pool.interface.parseLog(log));
}
async function deposit(n) {
    const index = tree.count, before = await balance(pool.target), fromBefore = await balance(sender.address);
    const tx = await pool.deposit(n.pk, n.rho, {value:n.value});
    const receipt = await tx.wait();
    tree.append(n.leaf);
    tree.publish();
    const events = poolEvents(receipt);
    assert.deepEqual(events.map(e => e.name), ['Deposit']);
    assert.deepEqual([...events[0].args], [BigInt(index), n.leaf, n.value, tree.root]);
    assert.equal(await pool.currentRoot(), tree.root);
    assert.equal(await pool.nextIndex(), BigInt(tree.count));
    assert.equal(await balance(pool.target), before + n.value);
    assert.equal(await balance(sender.address), fromBefore - n.value - receipt.fee);
    return index;
}
function statement(input, index, outputs, amount, recipient) {
    const [a,b] = outputs;
    return {root:tree.root, nullifier:hash(3n,input.sk,input.rho), outCommitment1:a.leaf,
        outCommitment2:b.leaf, publicOut:amount, recipient:BigInt(recipient), poolContext:context,
        inValue:input.value, sk:input.sk, rho:input.rho, ...tree.path(index),
        out1Value:a.value, out1Pk:a.pk, out1Rho:a.rho, out2Value:b.value, out2Pk:b.pk, out2Rho:b.rho};
}
async function prove(input) {
    const files = manifest.depths[depth];
    const api = snark[backend];
    const {proof, publicSignals} = await api.fullProve(JSON.parse(stringify(input)),
        join(root,files.wasm.path), join(root, files.backends[backend].zkey.path));
    const signals = publicSignals.map(BigInt);
    assert.deepEqual(signals, ['root','nullifier','outCommitment1','outCommitment2','publicOut','recipient','poolContext'].map(k => input[k]));
    const calldata = await api.exportSolidityCallData(proof, publicSignals);
    // snarkjs text exporters may put adjacent argument arrays on separate lines.
    const args = JSON.parse('[' + calldata.replace(/\]\s*\[/g, '],[') + ']');
    assert.deepEqual(args.pop().map(BigInt), signals);
    const types = backend === 'groth16' ? ['uint256[2]','uint256[2][2]','uint256[2]'] : ['uint256[24]'];
    return {bytes:encode.encode(types,args), signals};
}
async function snapshot(nullifiers, recipients) {
    const readSlots = (n, fn) => Promise.all(Array.from({length:n}, (_, i) => fn(i)));
    return {balance:await balance(pool.target), next:await pool.nextIndex(), root:await pool.currentRoot(),
        slot:await pool.latestRootSlot(), count:await pool.historyCount(),
        roots:await readSlots(32, i => pool.roots(i)), frontier:await readSlots(depth, i => pool.frontier(i)),
        spent:await Promise.all(nullifiers.map(n => pool.spent(n))),
        recipients:await Promise.all(recipients.map(balance))};
}
async function assertHistory() {
    const state = await snapshot([], []);
    const ring = Array(32).fill(0n);
    tree.history.forEach((r,i) => {ring[i%32] = r;});
    assert.deepEqual(state.roots, ring);
    assert.equal(state.count, BigInt(Math.min(32,tree.history.length)));
    assert.equal(state.slot, BigInt((tree.history.length-1)%32));
    assert.equal(state.next, BigInt(tree.count));
    assert.equal(state.root, tree.root);
    if (tree.count) {
        for (let level=0; level<depth; level++) {
            const lastLeft = ((tree.count-1) >> level) & ~1;
            assert.equal(state.frontier[level], tree.get(level,lastLeft));
        }
    }
}
async function rejected(label, method, args, expected, nullifiers = [], recipients = [], value = 0n) {
    const before = await snapshot(nullifiers, recipients);
    const senderBefore = await balance(sender.address);
    const fn = pool.getFunction(method);
    await assert.rejects(fn.staticCall(...args, {value}), err => {
        if (err.code !== 'CALL_EXCEPTION') return false;
        return !expected || err.data?.slice(0,10) === pool.interface.getError(expected).selector;
    });
    // Bypass estimation so a revert really mines. Fetch its receipt directly.
    const tx = await fn(...args, {gasLimit:12_000_000n, value});
    const receipt = await provider.getTransactionReceipt(tx.hash);
    assert.equal(receipt.status, 0);
    assert.equal(receipt.logs.length, 0);
    assert.deepEqual(await snapshot(nullifiers, recipients), before);
    assert.equal(await balance(sender.address), senderBefore - receipt.fee);
    report(label, {tx:tx.hash, checkedNullifiers:nullifiers, checkedRecipients:recipients});
}
async function rejectSpend(label, p, expected) {
    const to = p.signals[5] > 0n && p.signals[5] < (1n << 160n) ? [getAddress(toBeHex(p.signals[5],20))] : [];
    await rejected(label,'transact',[p.bytes,p.signals],expected,[p.signals[1]],to);
}
async function settle(label, p) {
    const [ ,nf,a,b,amount,target] = p.signals;
    const recipient = getAddress(toBeHex(target,20));
    const index = tree.count, before = await balance(pool.target), previous = await balance(recipient);
    const senderBefore = await balance(sender.address);
    assert.equal(await pool.spent(nf), false);
    const receipt = await (await pool.transact(p.bytes, p.signals)).wait();
    tree.append(a); tree.append(b); tree.publish();
    const events = poolEvents(receipt);
    assert.deepEqual(events.map(e => e.name), ['Transacted']);
    assert.deepEqual([...events[0].args], [nf,BigInt(index),a,b,amount,recipient,tree.root]);
    assert.equal(await pool.spent(nf), true);
    assert.equal(await balance(pool.target), before - amount);
    // Zero address may receive block fees on some local configurations.
    if (amount) assert.equal(await balance(recipient), previous + amount);
    assert.equal(await balance(sender.address), senderBefore - receipt.fee);
    await assertHistory();
    report(label, {tx:receipt.hash, firstIndex:index, root:tree.root, publicOut:amount});
}
function change(p, i, value) {
    const signals = [...p.signals]; signals[i] = value;
    return {...p,signals};
}

async function run() {
    await start(8);
    const initial = note(100n);
    await deposit(initial);
    await assertHistory();
    report('public deposit');
    const outputs = [note(60n), note(40n)];
    const input = statement(initial,0,outputs,0n,ZeroAddress);
    const diagnosticProof = {bytes:'0x', signals:[tree.root,input.nullifier,...outputs.map(x=>x.leaf),0n,0n,context]};
    const transfer = diagnostic ? diagnosticProof : await prove(input);
    await rejectSpend('unknown root', change(transfer,0,(tree.root+1n)%Q), 'UnknownRoot');
    for (let i=0;i<7;i++) await rejectSpend('noncanonical word ' + i,change(transfer,i,Q),'NoncanonicalField');
    await rejectSpend('foreign pool context',change(transfer,6,(context+1n)%Q),'WrongContext');
    await rejectSpend('unexpected transfer recipient',change(transfer,5,BigInt(receiver)),'InvalidRecipient');
    if (diagnostic) {
        await rejectSpend('fail-closed diagnostic verifier',transfer,'InvalidProof');
        await start(20,true);
        await deposit(note(1n));
        await rejected('constructed final slot and full tree','deposit',[1n,1n],'InsufficientTreeCapacity',[],[],1n);
        return;
    }
    // A second funded pool has the same root and verifier, but a different domain.
    const originalPool = pool;
    pool = await deploy(compiled('ShieldedPool'), depth, nodeHash.target, noteHash.target, adapter.target);
    await (await pool.deposit(initial.pk,initial.rho,{value:initial.value})).wait();
    assert.equal(await pool.currentRoot(),input.root);
    assert.notEqual(await pool.poolContext(),input.poolContext);
    await rejectSpend('valid proof replayed at another pool',transfer,'WrongContext');
    pool = originalPool;
    await rejectSpend('modified proof',{...transfer,bytes:'0x'+'00'.repeat((transfer.bytes.length-2)/2)});
    await rejectSpend('modified output commitment',change(transfer,2,(transfer.signals[2]+1n)%Q),'InvalidProof');
    // The proof is complete before this unrelated deposit advances the tree.
    await deposit(note(1n));
    assert.equal(await pool.isKnownRoot(transfer.signals[0]),true);
    const outputIndex = tree.count;
    await settle('internal transfer after concurrent deposit',transfer);
    await rejectSpend('double spend',transfer,'NullifierUsed');

    const changeNotes = [note(15n),note(25n)];
    const withdrawalInput = statement(outputs[0], outputIndex, changeNotes,20n,receiver);
    const withdrawal = await prove(withdrawalInput);
    await rejectSpend('swapped withdrawal recipient', change(withdrawal,5,BigInt(other)),'InvalidProof');
    // Recompute a consistent statement with an excessive payout, isolating conservation.
    await assert.rejects(prove({...withdrawalInput,publicOut:outputs[0].value+1n}), /assert|constraint/i);
    report('excess payout rejected during proving');
    const refusing = await deploy(compiled('RejectingRecipient'));
    const failed = await prove({...withdrawalInput,recipient:BigInt(refusing.target)});
    await rejectSpend('failed ETH payout rolls back effects',failed,'PayoutFailed');
    await settle('withdrawal to public recipient',withdrawal);

    const callback = await deploy(compiled('CallbackRecipient'));
    const callbackProof = await prove(statement(outputs[1], outputIndex+1,[note(5n),note(5n)],30n,callback.target));
    await settle('single guarded callback payout',callbackProof);
    assert.equal(await callback.payouts(),1n);

    const old = await prove(statement(changeNotes[0], outputIndex+2,[note(7n),note(8n)],0n,ZeroAddress));
    for (let i=0;i<31;i++) await deposit(note(1n));
    assert.equal(await pool.isKnownRoot(old.signals[0]),true);
    await deposit(note(1n));
    assert.equal(await pool.isKnownRoot(old.signals[0]),false);
    await rejectSpend('expired history root',old,'UnknownRoot');
    while (tree.count < 2 ** depth-1) await deposit(note(1n));
    const last = await prove(statement(changeNotes[0],outputIndex+2,[note(7n),note(8n)],0n,ZeroAddress));
    await rejectSpend('one free slot rejects two outputs',last,'InsufficientTreeCapacity');
    await deposit(note(1n));
    await rejected('full tree rejects deposit','deposit',[1n,1n],'InsufficientTreeCapacity',[],[],1n);
    await assertHistory();

    await start(20);
    const deep = note(11n);
    await deposit(deep);
    await settle('maximum depth membership and settlement',
        await prove(statement(deep,0,[note(5n),note(6n)],0n,ZeroAddress)));
    await start(20,true);
    await deposit(note(1n));
    await rejected('constructed maximum-depth final slot','deposit',[1n,1n],'InsufficientTreeCapacity',[],[],1n);
}
try {
    await run();
} finally {
    await (await import('node:fs/promises')).writeFile(join(build,backend+'-tags.json'),JSON.stringify([...hits])); await network.close();
}
process.exit(0); // snarkjs may retain idle WASM worker threads.
