import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {buildPoseidon} from 'circomlibjs';
import {Q} from '../../scripts/fixture.ts';
const poseidon=await buildPoseidon();
const h=(...xs:bigint[]):bigint=>poseidon.F.toObject(poseidon(xs));
const rows=readFileSync(process.argv[2],'utf8').split('\n');
// Each arity consumes 200 full random vectors and 200 with a fixed domain.
let counter=[2,3,4].reduce((a,n)=>a+200*(2*n-1),0);
const draw=()=>BigInt('0x'+createHash('sha256').update('zkp-verify-01/'+counter++).digest('hex'))%Q;
for(const mode of ['Groth16','Plonk']){
 const leaves:bigint[]=[];
 const root=(n:number)=>BigInt(rows.find(l=>l.startsWith(mode+' root '+n+' '))!.split(' ')[3].slice(0,-1));
 let z=0n;
 for(let d=0;d<8;d++){
  assert(rows.includes(mode+' zero '+d+' '+z+'n'));
  z=h(z,z);
 }
 assert.equal(root(0),z);
 for(let i=1;i<=100;i++){
  const pk=draw(),rho=draw(),amount=draw()%10000n+1n;
  leaves.push(h(2n,amount,pk,rho));
  if(![1,2,3,7,8,100].includes(i))continue;
  let level=leaves.slice(),empty=0n;
  for(let d=0;d<8;d++){
   const next:bigint[]=[];
   for(let j=0;j<level.length;j+=2)next.push(h(level[j],level[j+1]??empty));
   empty=h(empty,empty);level=next;
  }
  assert.equal(level[0],root(i));
  console.log(mode,i,level[0],'MATCH');
 }
}
