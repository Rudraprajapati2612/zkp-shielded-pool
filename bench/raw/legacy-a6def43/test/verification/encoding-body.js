await start(8);
const n=note(100n);await deposit(n);
const outputs=[note(31n),note(49n)];
const statementInput=statement(n,0,outputs,20n,receiver);
const file=join(process.env.RAW,'encoding-'+backend+'.json');
const fs=await import('node:fs/promises');
if(process.env.ACTION==='generate'){
 const p=await prove(statementInput);
 await fs.writeFile(file,stringify(p));
 console.log('VALID FIXTURE',backend,'context',context.toString(),'root',tree.root.toString());
}else{
 const readProof=async f=>{const raw=JSON.parse(await fs.readFile(f));return {bytes:raw.bytes,signals:raw.signals.map(BigInt)};};
 const p=await readProof(file), foreign=await readProof(join(process.env.RAW,'encoding-'+(backend==='plonk'?'groth16':'plonk')+'.json'));
 assert.deepEqual(p.signals,foreign.signals);
 async function invalid(label,x){
  let observed;
  try{await pool.transact.staticCall(x.bytes,x.signals);}catch(e){if(e.code!=='CALL_EXCEPTION')throw e;observed=e.data;}
  assert.notEqual(observed,undefined);
  await rejectSpend(label,x);
  console.log('REVERT',label,observed?.slice(0,10)||'empty');
 }
 await invalid('other proof format',foreign);
 for(let i=0;i<6;i++){
  const signals=p.signals.slice();[signals[i],signals[i+1]]=[signals[i+1],signals[i]];
  assert.notDeepEqual(signals,p.signals);await invalid('adjacent swap '+i,{...p,signals});
 }
 const len=(p.bytes.length-2)/2;
 for(const pos of [0,32,Math.floor(len/2),len-32,len-1]){
  const data=Buffer.from(p.bytes.slice(2),'hex');data[pos]^=1;
  await invalid('bit changed at byte '+pos,{...p,bytes:'0x'+data.toString('hex')});
 }
 await invalid('zero proof',{...p,bytes:'0x'+'00'.repeat(len)});
 console.log('InvalidProof selector',pool.interface.getError('InvalidProof').selector);
 await settle('valid control after rejected inputs',p);
}
await network.close();process.exit(0);
