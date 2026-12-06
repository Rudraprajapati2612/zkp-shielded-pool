// Live worker invoked by scripts/sepolia_stage.py after local provenance checks.
import assert from 'node:assert/strict';
import {readFile, readdir} from 'node:fs/promises';
import {join} from 'node:path';
import {AbiCoder, Contract, ContractFactory, JsonRpcProvider, Wallet, ZeroAddress, keccak256,
    getBytes, toUtf8Bytes} from 'ethers';
import {buildPoseidon} from 'circomlibjs';
import * as snarkjs from 'snarkjs';
import {ReferenceTree} from '../test/integration-tree.mjs';
import {checkOrder} from '../test/proof-signals.mjs';
import {CHAIN, json, publish, readRecord, requireSepolia, submit} from './sepolia-journal.mjs';

const [build, benchmark, attempt] = process.argv.slice(2);
const Q = 21888242871839275222246405745257275088548364400416034343698204186575808495617n;
const journal = 'bench/raw/sepolia-transactions';
const load = async p => JSON.parse(await readFile(p,'utf8'));
let phase = 'network check';
async function main() {
    const manifest = await load('artifacts/MANIFEST.json');
    const artifacts = manifest.depths['8'];
    const provider = new JsonRpcProvider(process.env.SEPOLIA_RPC_URL,Number(CHAIN),{cacheTimeout:-1});
    try {
        await requireSepolia(provider);
        const wallet = new Wallet(process.env.SEPOLIA_PRIVATE_KEY,provider);
        const context = {chainId:CHAIN.toString(),sender:wallet.address,depth:8,provingRun:manifest.run,benchmark};
        const header = join(journal,'context.json');
        const previous = await readRecord(header);
        if (previous) assert.deepEqual(previous,context);
        else await publish(header,context);
        const contracts = (await load(join(build,'pool.json'))).contracts;
        const named = name => Object.entries(contracts).find(([k])=>k.endsWith(':'+name))[1];
        async function deploy(name, artifact, args=[]) {
            phase = name;
            const factory = new ContractFactory(artifact.abi,artifact.bytecode ?? '0x'+artifact.bin,wallet);
            const receipt = await submit(journal,name,wallet,()=>factory.getDeployTransaction(...args));
            assert.ok(receipt.contractAddress);
            assert.notEqual(await provider.getCode(receipt.contractAddress),'0x');
            return new Contract(receipt.contractAddress,artifact.abi,wallet);
        }
        const nodes = await deploy('nodes',await load(join(build,'PoseidonT3.json')));
        const notes = await deploy('notes',await load(join(build,'PoseidonT5.json')));
        const poseidon = await buildPoseidon();
        const h = (...args) => poseidon.F.toObject(poseidon(args));
        const pools = {};
        for (const backend of ['groth16','plonk']) {
            const generated = Object.values((await load(join(build,backend+'.json'))).contracts)
                .filter(c=>c.bin && c.abi.some(f=>f.name==='verifyProof'));
            assert.equal(generated.length,1);
            const verifier = await deploy(backend+'-verifier',generated[0]);
            const adapter = await deploy(backend+'-adapter',named(backend==='groth16'?'Groth16Adapter':'PlonkAdapter'),[verifier.target]);
            const pool = await deploy(backend+'-pool',named('ShieldedPool'),[8,nodes.target,notes.target,adapter.target]);
            pools[backend]={pool:pool.target,adapter:adapter.target,verifier:verifier.target};
            const tree = new ReferenceTree(8,h);
            const domain = BigInt(keccak256(AbiCoder.defaultAbiCoder().encode(['uint256','address'],[CHAIN,pool.target]))) % Q;
            assert.equal(await pool.poolContext(),domain);
            // Pool-specific synthetic note randomness can be recovered on retry by
            // this signer alone. The domain-specific signature never leaves memory.
            const seed = getBytes(await wallet.signMessage('zkp-shielded-pool/sepolia-fixture/v1/'+CHAIN+'/'+pool.target));
            const scalar = label => {
                for (let i=0;;i++) {
                    const n=BigInt(keccak256(new Uint8Array([...seed,...toUtf8Bytes(label+'/'+i)])));
                    if(n>0n && n<Q) return n;
                }
            };
            function note(label,value) {
                const sk=scalar(label+'-sk'),rho=scalar(label+'-rho'),pk=h(1n,sk);
                return {value,sk,rho,pk,leaf:h(2n,value,pk,rho)};
            }
            function event(receipt,name,args) {
                const logs=receipt.logs.filter(l=>l.address.toLowerCase()===pool.target.toLowerCase());
                assert.equal(logs.length,1);
                const e=pool.interface.parseLog(logs[0]);
                assert.equal(e.name,name);
                assert.deepEqual([...e.args],args);
            }
            const deposited=note('deposit',100n), paid=note('transfer-a',100n), change=note('transfer-b',0n);
            phase=backend+'-deposit';
            const dep=await submit(journal,phase,wallet,()=>pool.deposit.populateTransaction(
                deposited.pk,deposited.rho,{value:deposited.value}));
            tree.append(deposited.leaf);
            event(dep,'Deposit',[0n,deposited.leaf,deposited.value,tree.root]);
            async function spend(label,input,index,a,b,amount,recipient) {
                phase=backend+'-'+label;
                const nf=h(3n,input.sk,input.rho);
                const witness={root:tree.root,nullifier:nf,outCommitment1:a.leaf,outCommitment2:b.leaf,
                    publicOut:amount,recipient:BigInt(recipient),poolContext:domain,inValue:input.value,sk:input.sk,
                    rho:input.rho,...tree.path(index),out1Value:a.value,out1Pk:a.pk,out1Rho:a.rho,
                    out2Value:b.value,out2Pk:b.pk,out2Rho:b.rho};
                const receipt=await submit(journal,phase,wallet,async()=>{
                    const key=artifacts.backends[backend], api=snarkjs[backend];
                    const encoded=JSON.parse(json(witness));
                    const {proof,publicSignals}=await api.fullProve(encoded,artifacts.wasm.path,key.zkey.path);
                    checkOrder(encoded,publicSignals);
                    assert.equal(await api.verify(await load(key.vkey.path),publicSignals,proof),true);
                    const text=await api.exportSolidityCallData(proof,publicSignals);
                    const args=JSON.parse('['+text.replace(/\]\s*\[/g,'],[')+']');
                    assert.deepEqual(args.pop().map(BigInt),publicSignals.map(BigInt));
                    const bytes=AbiCoder.defaultAbiCoder().encode(backend==='groth16'?
                        ['uint256[2]','uint256[2][2]','uint256[2]']:['uint256[24]'],args);
                    return pool.transact.populateTransaction(bytes,publicSignals);
                });
                const start=tree.count;
                tree.append(a.leaf);tree.append(b.leaf);
                event(receipt,'Transacted',[nf,BigInt(start),a.leaf,b.leaf,amount,recipient,tree.root]);
                assert.equal(await pool.spent(nf,{blockTag:receipt.blockNumber}),true);
                return receipt;
            }
            await spend('transfer',deposited,0,paid,change,0n,ZeroAddress);
            const last=await spend('withdrawal',paid,1,note('final-a',0n),note('final-b',0n),100n,wallet.address);
            assert.equal(await provider.getBalance(pool.target,last.blockNumber),0n);
        }
        phase='publish';
        const transactions=[];
        for (const file of (await readdir(journal)).filter(f=>f.endsWith('.receipt.json')).sort()) {
            const receipt=await load(join(journal,file));
            transactions.push({operation:file.split('.')[0],hash:receipt.hash,receipt});
        }
        await publish('bench/raw/sepolia.json',{label:'Sepolia run',status:'passed',...context,attempt,
            utc:new Date().toISOString(),poseidon:{nodes:nodes.target,notes:notes.target},pools,transactions});
    } finally {provider.destroy();}
}
// RPC errors can contain credential-bearing URLs or signed requests. Only
// output a controlled operation name and a known ethers error classification.
try {await main();process.exit(0);} catch(e) {
    const allowed=['INSUFFICIENT_FUNDS','NETWORK_ERROR','CALL_EXCEPTION','TIMEOUT','NONCE_EXPIRED','INVALID_ARGUMENT','ERR_ASSERTION'];
    console.error('Sepolia operation failed',phase,allowed.includes(e.code)?e.code:'error');
    process.exit(1);
}
