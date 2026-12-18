// Appended by run-extra.py to the existing integration helper declarations in memory.
const seed = 'pool-model-v1';
let counter = 0;
const {createHash} = await import('node:crypto');
const rand = n => Number(BigInt('0x'+createHash('sha256').update(seed+':'+counter++).digest('hex')) % BigInt(n));
console.log('seed',seed);
await start(8);
const basePool=pool;
let saved=await network.provider.request({method:'evm_snapshot',params:[]});
async function reset(){
 assert.equal(await network.provider.request({method:'evm_revert',params:[saved]}),true);
 saved=await network.provider.request({method:'evm_snapshot',params:[]});
 pool=basePool; tree=new ReferenceTree(8,hash);
}
const depositAbi=pool.interface.getEvent('Deposit'), spendAbi=pool.interface.getEvent('Transacted');
assert.deepEqual(depositAbi.inputs.map(x=>[x.name,x.indexed]),[['index',true],['commitment',true],['value',false],['root',false]]);
assert.deepEqual(spendAbi.inputs.map(x=>[x.name,x.indexed]),[['nullifier',true],['firstIndex',false],['outCommitment1',false],['outCommitment2',false],['publicOut',false],['recipient',true],['root',false]]);
const cases=[];
for(let i=0;i<4;i++){
 await reset();
 const a=note(BigInt(20+rand(70))), b=note(BigInt(20+rand(70)));
 await deposit(a);await deposit(b);
 const share=BigInt(1+rand(Number(a.value)-1)),take=BigInt(1+rand(Number(b.value)-1));
 const x=[note(share),note(a.value-share)],y=[note(b.value-take),note(0n)];
 cases.push({a,b,x,y,take,t:await prove(statement(a,0,x,0n,ZeroAddress)),w:await prove(statement(b,1,y,take,receiver))});
}
const {a,b,t,w}=cases[0];
await reset();await deposit(a);await deposit(b);
for(let i=0;i<7;i++)for(const val of [Q,Q+1n,(1n<<256n)-1n]){
 const changed=change(t,i,val);
 await rejected('boundary '+i+' '+val,'transact',[t.bytes,changed.signals],'NoncanonicalField',[t.signals[1],changed.signals[1]]);
}
for(const [label,args,value,err] of [
 ['zero deposit',[1n,2n],0n,'InvalidAmount'],['large deposit',[1n,2n],1n<<64n,'InvalidAmount'],
 ['owner p',[Q,1n],1n,'NoncanonicalField'],['rho p',[1n,Q],1n,'NoncanonicalField']])
 await rejected(label,'deposit',args,err,[t.signals[1]],[],value);
await deposit(a);assert.equal(tree.get(0,0),tree.get(0,2));report('duplicate deposit commitment');
await reset();await deposit(a);await deposit(b);
const original=w.signals[0];
for(let i=0;i<31;i++) await deposit(note(1n));
assert.equal(await pool.isKnownRoot(original),true);
const snap=await network.provider.request({method:'evm_snapshot',params:[]});
await settle('oldest retained root settles',w);
await network.provider.request({method:'evm_revert',params:[snap]});
await reset();await deposit(a);await deposit(b);
for(let i=0;i<32;i++)await deposit(note(1n));
await rejectSpend('one root beyond history',w,'UnknownRoot');
for(let sequence=0;sequence<200;sequence++){
 if(sequence<Number(process.env.RESUME_SEQUENCE||0)){
  rand(cases.length);rand(2);
  for(let step=0;step<2;step++)for(let k=rand(3);k>0;k--)note(BigInt(1+rand(1000)));
  continue;
 }
 await reset();
 const c=cases[rand(cases.length)], notes=new Map(), used=new Set();
 let deposits=0n,withdrawals=0n;
 async function invariant(){
  const escrow=await balance(pool.target);
  assert.equal(escrow,deposits-withdrawals);
  assert.equal([...notes.values()].reduce((a,v)=>a+v,0n),escrow);
  assert.equal(await pool.currentRoot(),tree.root);
  assert.equal(await pool.isKnownRoot(tree.root),true);
 }
 async function add(n){
  await deposit(n);notes.set(n.rho,n.value);deposits+=n.value;await invariant();
 }
 await add(c.a);await add(c.b);
 const actions=[[c.a,c.t,c.x,0n],[c.b,c.w,c.y,c.take]];
 if(rand(2)) actions.reverse();
 for(const [spentNote,proof,outputs,amount] of actions){
  for(let k=rand(3);k>0;k--)await add(note(BigInt(1+rand(1000))));
  const nf=proof.signals[1];assert.ok(!used.has(nf));
  await settle('model spend '+sequence,proof);
  used.add(nf);assert.ok(notes.delete(spentNote.rho));
  for(const n of outputs)notes.set(n.rho,n.value);
  withdrawals+=amount;await invariant();
 }
 console.log('PASS model sequence',sequence);
}
await network.close();
process.exit(0);
