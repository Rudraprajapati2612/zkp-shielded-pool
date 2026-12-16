import {addStatementCoverageInstrumentation} from '@nomicfoundation/edr';
import {openSync,readFileSync,writeFileSync,readdirSync,mkdirSync,copyFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {getProcessedCoverageInfo} from '../../node_modules/hardhat/dist/src/internal/builtin-plugins/coverage/process-coverage.js';
const [dir,mode]=process.argv.slice(2);
const dest='artifacts/build/edr';
const read=f=>readFileSync(f,'utf8');
if(mode==='compile'){
 mkdirSync(dest,{recursive:true});
 for(const f of readdirSync(dir))if(f.endsWith('.json')&&f!=='suite.json')copyFileSync(dir+'/'+f,dest+'/'+f);
 const sources={'coverage.sol':{content:read('node_modules/hardhat/coverage.sol')}};
 const meta={};
 for(const file of readdirSync('contracts').filter(f=>f.endsWith('.sol'))){
  const path='contracts/'+file;
  console.log(path); const {source,metadata}=addStatementCoverageInstrumentation(read(path),path,'0.8.28','coverage.sol');
  sources[path]={content:source};meta[path]=metadata;
 }
 const fixture='test/contracts/IntegrationFixtures.sol';
 sources[fixture]={content:read(fixture)};
 const settings={optimizer:{enabled:true,runs:200},evmVersion:'cancun',outputSelection:{'*':{'*':['abi','evm.bytecode.object']}}};
 writeFileSync(dest+'/input.json',JSON.stringify({language:'Solidity',sources,settings})); const out=JSON.parse(execFileSync('.tools/bin/solc',['--standard-json'],{stdio:[openSync(dest+'/input.json','r'),'pipe','pipe'],maxBuffer:8000000}));
 console.log(out.errors);
 const contracts={};
 for(const [file,cs] of Object.entries(out.contracts))for(const [name,c] of Object.entries(cs))contracts[file+':'+name]={abi:c.abi,bin:c.evm.bytecode.object};
 writeFileSync(dest+'/suite.json',JSON.stringify({contracts}));
 writeFileSync(dest+'/metadata.json',JSON.stringify(meta));
}else{
 const tags=new Set(process.argv.slice(4).flatMap(f=>JSON.parse(read(f))));
 for(const [file,meta] of Object.entries(JSON.parse(read(dest+'/metadata.json')))){
  for (const m of meta) m.tag=Buffer.from(Object.values(m.tag)).toString("hex");
  if(meta.length)console.log(file,JSON.stringify(getProcessedCoverageInfo(read(file),meta,tags).lines,(_,v)=>v instanceof Map?[...v.keys()]:v));
  else console.log(file,'no executable statements');
 }
}
