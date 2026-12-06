// Executed from the installed package directory, including the offline baseline subset.
import assert from 'node:assert/strict';
import {readFile, appendFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHardhatRuntimeEnvironment} from 'hardhat/hre';
import {BrowserProvider, ContractFactory, AbiCoder, ZeroAddress, getBytes, keccak256} from 'ethers';
const [base, output, backend, depthText, manifestPath] = process.argv.slice(2);
const depth = Number(depthText);
const load = async p => JSON.parse(await readFile(p, 'utf8'));
const json = x => JSON.stringify(x, (_,v) => typeof v === 'bigint' ? v.toString() : v);
const hre = await createHardhatRuntimeEnvironment({networks:{local:{type:'edr-simulated',chainType:'l1',chainId:31337,hardfork:'cancun'}}});
const connection = await hre.network.connect('local');
const rpc = (method,params=[]) => connection.provider.request({method,params});
const provider = new BrowserProvider(connection.provider,undefined,{cacheTimeout:-1});
provider.pollingInterval = 20;
const signer = await provider.getSigner(0), receiver = (await provider.getSigner(1)).address;
const {contracts} = await load(join(base,'pool.json'));
async function deploy(artifact,...args) {
    const c = await new ContractFactory(artifact.abi,artifact.bytecode ?? '0x'+artifact.bin,signer).deploy(...args);
    await c.waitForDeployment();
    return c;
}
function named(name) {
    return contracts[`contracts/${name === 'Groth16Adapter' || name === 'PlonkAdapter' ? 'VerifierAdapters' : name}.sol:${name}`];
}
async function record(operation, tx, prestate) {
    const receipt = await tx.wait();
    assert.equal(receipt.status,1);
    const bytes = getBytes(tx.data);
    const intrinsic = 21000 + bytes.reduce((n,b) => n+(b===0 ? 4 : 16),0);
    const gas = Number(receipt.gasUsed);
    const trace = {intrinsic, execution_net:gas-intrinsic};
    // For the simple token transfer there are no subcalls or storage refunds.
    // Partition opcode costs once; check the complete sum against the receipt.
    if (operation === 'erc20_transfer') {
        const result = await rpc('debug_traceTransaction',[tx.hash,{disableStack:true,disableMemory:true,disableStorage:true}]);
        let storage=0, other=0;
        for (const step of result.structLogs) {
            if (step.op === 'SLOAD' || step.op === 'SSTORE') storage += Number(step.gasCost);
            else other += Number(step.gasCost);
        }
        assert.equal(intrinsic+storage+other,gas);
        trace.storage = storage; trace.other_opcodes = other;
    } else {
        try {
            const result = await rpc('debug_traceTransaction',[tx.hash,{disableStack:true,disableMemory:true,disableStorage:true}]);
            const top = result.structLogs.filter(s => s.depth === 1);
            // Gas before and after a call in the *same* frame includes its descendants.
            // Charge a child once. Pool storage opcodes then exclude all child storage.
            const calls = [];
            let storage = 0;
            for (let i=0; i<top.length; i++) {
                if (['STATICCALL','CALL'].includes(top[i].op)) calls.push({
                    op:top[i].op, cost:Number(top[i].gas)-Number(top[i+1].gas)});
                if (['SLOAD','SSTORE'].includes(top[i].op)) storage += Number(top[i].gasCost);
            }
            const final = top.at(-1);
            const gross = Number(top[0].gas)-Number(final.gas)+Number(final.gasCost);
            const split = {outer_storage:storage, verifier_path:0, poseidon_calls:0, payout_call:0};
            if (operation==='deposit') {
                assert.equal(calls.length,depth+1);
                split.poseidon_calls = calls.reduce((n,c)=>n+c.cost,0);
            } else if (operation==='transfer' || operation==='withdrawal') {
                const payout = operation==='withdrawal';
                assert.equal(calls.length,1+2*depth+Number(payout));
                split.verifier_path = calls[0].cost; // includes the adapter and call dispatch
                split.poseidon_calls = calls.slice(1,1+2*depth).reduce((n,c)=>n+c.cost,0);
                if (payout) split.payout_call=calls.at(-1).cost;
            } else {
                assert.equal(calls.length,1);
                split.verifier_path=calls[0].cost;
            }
            split.other_execution = gross-Object.values(split).reduce((a,b)=>a+b,0);
            const refund = intrinsic+gross-gas;
            assert.ok(split.other_execution >= 0 && refund >= 0);
            trace.exclusive_gross = split;
            trace.refund_applied = refund;
        } catch (e) { trace.decomposition_unavailable = e.message; }
    }
    await appendFile(output,json({backend,depth:backend==='baseline'?null:depth,operation,mode:'chain',
        stage:'receipt',utc:new Date().toISOString(),metrics:{gas_used:gas,calldata_bytes:bytes.length},
        from:tx.from,to:tx.to,value:tx.value,calldata:tx.data,receipt:receipt.toJSON(),prestate,trace})+'\n');
}
async function chain() {
    if (backend === 'baseline') {
        const token = await deploy(named('MockERC20'),1000n);
        const state = {token:token.target,from:signer.address,to:receiver,totalSupply:await token.totalSupply(),
            senderBalance:await token.balanceOf(signer.address),recipientBalance:await token.balanceOf(receiver)};
        await record('erc20_transfer',await token.transfer(receiver,13n),state);
        assert.equal(await token.balanceOf(receiver),13n);
        assert.equal(await token.balanceOf(signer.address),987n);
        return;
    }
    const api = (await import('snarkjs'))[backend];
    const poseidon = await (await import('circomlibjs')).buildPoseidon();
    const h = (...x) => poseidon.F.toObject(poseidon(x));
    const artifact = (await load(manifestPath)).depths[depth];
    const key = artifact.backends[backend];
    const nodes = await deploy(await load(join(base,'PoseidonT3.json')));
    const notes = await deploy(await load(join(base,'PoseidonT5.json')));
    const generated = Object.values((await load(join(base,backend+'-'+depth+'.json'))).contracts)
        .filter(c=>c.bin && c.abi.some(f=>f.name==='verifyProof'));
    assert.equal(generated.length,1);
    const verifier = await deploy(generated[0]);
    const adapter = await deploy(named(backend==='groth16'?'Groth16Adapter':'PlonkAdapter'),verifier.target);
    const pool = await deploy(named('ShieldedPool'),depth,nodes.target,notes.target,adapter.target);
    const probe = await deploy(named('VerifierGasProbe'));
    async function state() {
        return {pool:pool.target,verifier:verifier.target,adapter:adapter.target,probe:probe.target,
            nodeHasher:nodes.target,noteHasher:notes.target,root:await pool.currentRoot(),index:await pool.nextIndex(),
            roots:await Promise.all(Array.from({length:32},(_,i)=>pool.roots(i))),
            frontier:await Promise.all(Array.from({length:depth},(_,i)=>pool.frontier(i))),
            historyCount:await pool.historyCount(),historySlot:await pool.latestRootSlot(),
            poolWei:await provider.getBalance(pool.target),recipient:receiver,recipientWei:await provider.getBalance(receiver),
            nullifier:h(3n,11n,12n),spent:await pool.spent(h(3n,11n,12n)),context:await pool.poolContext()};
    }
    const pre = await state();
    await record('deposit',await pool.deposit(h(1n,11n),12n,{value:100n}),pre);
    const funded = await state();
    const abi = AbiCoder.defaultAbiCoder(), merklePathElements = [];
    let empty=0n, root=h(2n,100n,h(1n,11n),12n);
    for(let i=0;i<depth;i++){merklePathElements.push(empty);root=h(root,empty);empty=h(empty,empty);}
    assert.equal(root,funded.root);
    for(const op of ['transfer','withdrawal']){
        const snapshot=await rpc('evm_snapshot');
        const amount=op==='transfer'?0n:20n, recipient=op==='transfer'?ZeroAddress:receiver;
        const input={root,nullifier:funded.nullifier,outCommitment1:h(2n,30n,h(1n,21n),22n),
            outCommitment2:h(2n,70n-amount,h(1n,31n),32n),publicOut:amount,recipient:BigInt(recipient),poolContext:funded.context,
            inValue:100n,sk:11n,rho:12n,merklePathElements,merklePathIndices:Array(depth).fill(0),
            out1Value:30n,out1Pk:h(1n,21n),out1Rho:22n,out2Value:70n-amount,out2Pk:h(1n,31n),out2Rho:32n};
        const {proof,publicSignals}=await api.fullProve(JSON.parse(json(input)),artifact.wasm.path,key.zkey.path);
        assert.deepEqual(publicSignals.map(BigInt),[root,input.nullifier,input.outCommitment1,input.outCommitment2,amount,input.recipient,input.poolContext]);
        const text=await api.exportSolidityCallData(proof,publicSignals);
        const args=JSON.parse('['+text.replace(/\]\s*\[/g,'],[')+']');
        const vector=args.pop();
        const encoded=abi.encode(backend==='groth16'?['uint256[2]','uint256[2][2]','uint256[2]']:['uint256[24]'],args);
        const details={...funded,input,publicSignals,proofHash:keccak256(encoded)};
        await record(op+'_verifier',await probe[backend](verifier.target,...args,vector),details);
        await record(op+'_adapter_probe',await probe.throughAdapter(adapter.target,encoded,vector),details);
        await record(op,await pool.transact(encoded,vector),details);
        assert.equal(await pool.spent(input.nullifier),true);
        assert.equal(await pool.nextIndex(),3n);
        assert.equal(await provider.getBalance(pool.target),100n-amount);
        assert.equal(await rpc('evm_revert',[snapshot]),true);
    }
}
try {await chain();} finally {await connection.close();}
process.exit(0);
