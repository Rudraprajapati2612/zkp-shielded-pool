// Prepend integration.mjs through the helper definitions only. Run via state.sh.
import {createHash} from 'node:crypto';
const seed='settlement-01';
let counter=0;
const random=n=>createHash('sha256').update(seed+'/'+counter++).digest().readUInt32BE()%n;
console.log(seed,backend);
try {
 await start(8);
 const prefix=[note(BigInt(100+random(500))),note(BigInt(100+random(500)))];
 const initial=await network.provider.request({method:'evm_snapshot'});
 for(const x of prefix)await deposit(x);
 const actions=[];
 for(const [i,x] of prefix.entries()){
  const amt=i?BigInt(1+random(50)):0n;
  const left=BigInt(1+random(40));
  const outs=[note(left),note(x.value-amt-left)];
  const proof=await prove(statement(x,i,outs,amt,i?receiver:ZeroAddress));
  actions.push({x,amt,outs,proof});
 }
 const reset=id=>network.provider.request({method:'evm_revert',params:[id]});
 assert(await reset(initial));
 for(let s=0;s<200;s++){
  const snap=await network.provider.request({method:'evm_snapshot'});
  tree=new ReferenceTree(8,hash);
  let total=0n,paid=0n;
  const unspent=new Map(), used=new Set();
  async function check(kind,receipt){
   assert.equal(receipt.logs.length,1);
   const event=pool.interface.parseLog(receipt.logs[0]);
   assert.equal(event.name,kind);
   const b=await balance(pool.target);
   assert.equal(b,total-paid);
   assert.equal([...unspent.values()].reduce((a,v)=>a+v,0n),b);
   assert.equal(await pool.currentRoot(),tree.root);
   assert.equal(await pool.nextIndex(),BigInt(tree.count));
   assert(await pool.isKnownRoot(tree.root));
   for(const nf of used)assert(await pool.spent(nf));
   console.log(s,kind,tree.count,b,tree.root);
   return [...event.args];
  }
  async function add(x){
   const idx=tree.count;
   const r=await (await pool.deposit(x.pk,x.rho,{value:x.value})).wait();
   total+=x.value;
   unspent.set(x.leaf,x.value);
   tree.append(x.leaf);
   assert.deepEqual(await check('Deposit',r),[BigInt(idx),x.leaf,x.value,tree.root]);
   assert.deepEqual(r.logs[0].topics.slice(1),[toBeHex(idx,32),toBeHex(x.leaf,32)]);
  }
  for(const x of prefix)await add(x);
  const steps=[...actions,null];
  for(let j=2;j;j--){const k=random(j+1);[steps[j],steps[k]]=[steps[k],steps[j]]}
  for(const action of steps){
   if(!action){await add(note(BigInt(1+random(100000))));continue}
   const {proof,x,amt,outs}=action;
   const nf=proof.signals[1],idx=tree.count;
   assert(!used.has(nf));assert.equal(await pool.spent(nf),false);
   assert(await pool.isKnownRoot(proof.signals[0]));
   const r=await (await pool.transact(proof.bytes,proof.signals)).wait();
   used.add(nf); paid+=amt;
   assert(unspent.delete(x.leaf));
   for(const o of outs){tree.append(o.leaf);unspent.set(o.leaf,o.value)}
   const to=amt?receiver:ZeroAddress;
   assert.deepEqual(await check('Transacted',r),[nf,BigInt(idx),...outs.map(o=>o.leaf),amt,to,tree.root]);
   assert.deepEqual(r.logs[0].topics.slice(1),[toBeHex(nf,32),toBeHex(BigInt(to),32)]);
  }
  assert(await reset(snap));
 }
 console.log('COMPLETE',backend,200);
}finally{await network.close()}
process.exit(0);
