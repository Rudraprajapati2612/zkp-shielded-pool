import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {createRequire} from 'node:module';
import {buildPoseidon} from 'circomlibjs';
import {fixture,Q,json} from '../../scripts/fixture.ts';
import * as snark from 'snarkjs';
const seed='verification-relation-v1', raw=process.env.RAW;
const dir=resolve(raw,'O0/d8/main_js');
const calc=await createRequire(import.meta.url)(dir+'/witness_calculator.js')(await readFile(dir+'/main.wasm'));
const H=await buildPoseidon(),h=(...v)=>H.F.toObject(H(v));
const mode='withdrawal', base=await fixture(8,mode,seed);
const amounts={inValue:100n,out1Value:30n,out2Value:50n,publicOut:20n};
async function check(label,input,valid=false){
 const make=()=>calc.calculateWitness(JSON.parse(json(input)),true);
 if(valid)await make();else await assert.rejects(make,/Assert Failed|assert|constraint/i);
 console.log('PASS',label,valid?'accepted':'rejected during witness generation');
}
console.log('seed',seed);
await check('control',base,true);
for(const i of [2n,-1n,Q-1n])await check('nonbit index '+i,{...base,merklePathIndices:[i,...base.merklePathIndices.slice(1).map(BigInt)]});
for(const j of [0,7])await check('wrong sibling '+j,{...base,merklePathElements:base.merklePathElements.map((v,i)=>v+BigInt(i===j))});
const other=await fixture(8,mode,seed+'-other');
await check('unrelated path',{...base,merklePathElements:other.merklePathElements,merklePathIndices:other.merklePathIndices});
let empty=0n;for(let i=0;i<8;i++)empty=h(empty,empty);
for(const [name,root] of [['changed root',base.root+1n],['empty root',empty],['different depth',(await fixture(12,mode,seed)).root]])await check(name,{...base,root});
await check('different key',{...base,sk:base.sk+1n});
await check('wrong rho in nullifier',{...base,nullifier:h(3n,base.sk,base.rho+1n)});
await check('wrong nullifier domain',{...base,nullifier:h(4n,base.sk,base.rho)});
const fresh=(a)=>fixture(8,a.publicOut?'withdrawal':'transfer',seed,a);
for(const d of [-1n,1n])await check('inValue offset '+d,await fresh({...amounts,inValue:100n+d}));
await check('out1 off by one',await fresh({...amounts,out1Value:31n}));
for(const fld of Object.keys(amounts))for(const v of [2n**64n,2n**64n+1n,Q-1n]){
 const z={inValue:0n,out1Value:0n,out2Value:0n,publicOut:0n};
 if(fld==='inValue'){z.inValue=v;z.out1Value=v;}else{z.inValue=v;z[fld]=v;}
 await check(fld+' boundary '+v,await fresh(z));
}
await check('wrapped output sum',await fresh({inValue:0n,out1Value:Q-1n,out2Value:1n,publicOut:0n}));
await check('all zero amounts',await fresh({inValue:0n,out1Value:0n,out2Value:0n,publicOut:0n}),true);
await check('empty tree with ordinary note',{...base,root:empty,merklePathIndices:Array(8).fill(0),merklePathElements:Array.from({length:8},(_,i)=>{let x=0n;while(i--)x=h(x,x);return x;})});
const manifest=JSON.parse(await readFile('artifacts/MANIFEST.json')),read=async a=>JSON.parse(await readFile(a.path));
for(const b of ['groth16','plonk']){
 const keys=manifest.depths['8'].backends[b],sig=await read(keys.withdrawal.public),vk=await read(keys.vkey),proof=await read(keys.withdrawal.proof);
 assert.equal(await snark[b].verify(vk,sig,proof),true);
 for(const i of [5,6]){const s=[...sig];s[i]=((BigInt(s[i])+1n)%Q).toString();assert.equal(await snark[b].verify(vk,s,proof),false);console.log('PASS',b,'modified public word',i,'verification false');}
}
process.exit(0);
