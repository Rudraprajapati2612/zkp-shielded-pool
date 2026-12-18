import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {createRequire} from 'node:module';
import {createHardhatRuntimeEnvironment} from 'hardhat/hre';
import {BrowserProvider,ContractFactory} from 'ethers';
import {buildPoseidon,poseidonContract} from 'circomlibjs';
import {ReferenceTree} from '../integration-tree.mjs';
const raw=process.env.RAW, req=createRequire(import.meta.url);
const hre=await createHardhatRuntimeEnvironment({networks:{local:{type:'edr-simulated',chainType:'l1',chainId:31337,hardfork:'cancun'}}});
const chain=await hre.network.connect('local'),provider=new BrowserProvider(chain.provider,undefined,{cacheTimeout:-1});
provider.pollingInterval=20;
const signer=await provider.getSigner();
const p=21888242871839275222246405745257275088548364400416034343698204186575808495617n;
const poseidon=await buildPoseidon(), hash=(...v)=>poseidon.F.toObject(poseidon(v));
let n=0; const seed='verification-hashes-v1', next=()=>BigInt('0x'+createHash('sha256').update(seed+':'+n++).digest('hex'))%p;
console.log('seed',seed);
async function deploy(abi,code,...args){const c=await new ContractFactory(abi,code,signer).deploy(...args);await c.waitForDeployment();return c;}
const hashes={};
for(const k of [2,3,4]){
 const dir=resolve(raw,'O0','hash'+k,'main_js');
 const calc=await req(join(dir,'witness_calculator.js'))(await readFile(join(dir,'main.wasm')));
 const contract=await deploy(poseidonContract.generateABI(k),poseidonContract.createCode(k));
 hashes[k]=contract;
 const edges=[0n,1n,p-1n,2n**64n-1n,2n**64n,2n**64n+1n];
 for(let i=0;i<206;i++){
  const inputs=Array.from({length:k},(_,j)=>i<6?edges[(i+j)%6]:next());
  const expected=hash(...inputs);
  assert.equal((await calc.calculateWitness({inputs}))[1],expected);
  assert.equal(await contract['poseidon(uint256['+k+'])'](inputs),expected);
 }
 console.log('PASS',k,'206 three-way vectors',k===3?'supplemental arity, outside pool':'pool arity');
}
const {contracts}=JSON.parse(await readFile(process.env.SUITE));
const art=name=>Object.entries(contracts).find(([k])=>k.endsWith(':'+name))[1];
const dep=art('DiagnosticDependencies'),adapter=await deploy(dep.abi,'0x'+dep.bin);
const entry=art('ShieldedPool'),pool=await deploy(entry.abi,'0x'+entry.bin,8,hashes[2].target,hashes[4].target,adapter.target);
const tree=new ReferenceTree(8,hash);
assert.equal(tree.root,await pool.currentRoot());
for(let i=0;i<8;i++)assert.equal(tree.empty[i],await pool.emptySubtrees(i));
console.log('PASS empty root and all eight empty subtrees');
for(let i=1;i<=100;i++){
 const pk=hash(1n,next()),rho=next(),value=BigInt(i);
 const receipt=await(await pool.deposit(pk,rho,{value})).wait();
 tree.append(hash(2n,value,pk,rho));
 assert.equal(await pool.currentRoot(),tree.root);
 const ev=pool.interface.parseLog(receipt.logs[0]);assert.equal(receipt.logs.length,1);
 assert.deepEqual([...ev.args],[BigInt(i-1),tree.get(0,i-1),value,tree.root]);
 if([1,2,3,7,8,100].includes(i))console.log('PASS root and deposit event',i,tree.root.toString());
}
await chain.close();
process.exit(0);
