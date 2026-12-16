import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {BrowserProvider,ContractFactory,toBeHex} from 'ethers';
import {createHardhatRuntimeEnvironment} from 'hardhat/hre';
import {buildPoseidon,poseidonContract as gen} from 'circomlibjs';
import {ReferenceTree} from '../integration-tree.mjs';
import {Q} from '../../scripts/fixture.ts';
const seed='zkp-verify-01';
let counter=0;
const draw=()=>BigInt('0x'+createHash('sha256').update(seed+'/'+counter++).digest('hex'))%Q;
const p=await buildPoseidon(), hash=(...xs)=>p.F.toObject(p(xs));
const env=await createHardhatRuntimeEnvironment({networks:{local:{type:'edr-simulated',chainType:'l1',hardfork:'cancun'}}});
const net=await env.network.connect('local');
const provider=new BrowserProvider(net.provider,undefined,{cacheTimeout:-1});
const signer=await provider.getSigner();
async function deploy(abi,bin,...args){
 const c=await new ContractFactory(abi,bin,signer).deploy(...args);
 return c.waitForDeployment();
}
const suite=JSON.parse(readFileSync(process.argv[2]+'/suite.json')).contracts;
function contract(name,...args){
 const a=Object.entries(suite).find(([k])=>k.endsWith(':'+name))[1];
 return deploy(a.abi,'0x'+a.bin,...args);
}
const h={}, edges=[0n,1n,Q-1n,2n**64n-1n,2n**64n,2n**64n+1n];
console.log({seed});
try{
 for(const n of [2,3,4]){
  const dir='./artifacts/build/counts/Poseidon'+n+'_js/';
  const wc=await createRequire(import.meta.url)(process.cwd()+dir.slice(1)+'witness_calculator.js')(readFileSync(dir+'Poseidon'+n+'.wasm'));
  h[n]=await deploy(gen.generateABI(n),gen.createCode(n));
  for(let i=0;i<406;i++){
   const xs=Array.from({length:n},(_,j)=>i<6?edges[(i+j)%6]:i>=206&&!j?BigInt(({2:1,3:3,4:2})[n]):draw());
   const y=hash(...xs), z=(await wc.calculateWitness({inputs:xs},true))[1];
   const evm=await h[n]['poseidon(uint256['+n+'])'](xs);
   console.log(n,i,xs.join(','),y,z,evm);
   assert.equal(z,y);assert.equal(evm,y);
  }
  console.log('MATCH',n,406);
 }
 for(const mode of ['Groth16','Plonk']){
  const t=new ReferenceTree(8,hash);
  const v=Object.values(JSON.parse(readFileSync(process.argv[2]+'/'+mode.toLowerCase()+'-8.json')).contracts).find(x=>x.bin&&x.abi.some(f=>f.name==='verifyProof'));
  const verifier=await deploy(v.abi,'0x'+v.bin);
  const adapter=await contract(mode+'Adapter',verifier.target);
  const pool=await contract('ShieldedPool',8,h[2].target,h[4].target,adapter.target);
  assert.equal(await pool.FIELD(),Q);
  for(let i=0;i<8;i++){
   assert.equal(await pool.emptySubtrees(i),t.empty[i]);
   console.log(mode,'zero',i,t.empty[i]);
  }
  for(let i=0;i<=100;i++){
   if(i){
    const pk=draw(),rho=draw(),value=draw()%10000n+1n;
    const leaf=hash(2n,value,pk,rho);
    t.append(leaf);
    const receipt=await (await pool.deposit(pk,rho,{value})).wait();
    assert.equal(receipt.logs.length,1);
    const log=receipt.logs[0];
    assert.deepEqual([...log.topics].slice(1),[toBeHex(i-1,32),toBeHex(leaf,32)]);
    assert.deepEqual([...pool.interface.parseLog(log).args],[BigInt(i-1),leaf,value,t.root]);
   }
   assert.equal(await pool.currentRoot(),t.root);
   console.log(mode,'root',i,t.root);
  }
  console.log('MATCH',mode,101);
 }
} finally {await net.close()}
