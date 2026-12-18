import {readFileSync as read,writeFileSync as write,mkdirSync, readdirSync, cpSync,openSync,closeSync} from 'node:fs';
import {join,resolve,basename} from 'node:path';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {addStatementCoverageInstrumentation as instrument} from '@nomicfoundation/edr';
const raw=process.env.RAW, dir=join(raw,'instrumented'),original=resolve(process.env.SUITE,'..');
mkdirSync(dir,{recursive:true});
for(const name of readdirSync(original))if(name.endsWith('.json')&&name!=='suite.json')cpSync(join(original,name),join(dir,name));
const sources={},meta=[],branches=[];
function compile(select){
 const input={language:'Solidity',sources,settings:{evmVersion:'cancun',optimizer:{enabled:true,runs:200},outputSelection:{'*':select}}};
 const inputFile=join(dir,'input.json'),outputFile=join(dir,'output.json');
 write(inputFile,JSON.stringify(input));
 const sink=openSync(outputFile,'w'), source=openSync(inputFile,'r');
 const p=spawnSync('.tools/bin/solc',['--standard-json'],{stdio:[source,sink,'inherit']});
 closeSync(source);closeSync(sink);if(p.status!==0)throw Error(String(p.error||p.status));
 const out=JSON.parse(read(outputFile));
 const errors=(out.errors||[]).filter(x=>x.severity==='error');
 if(errors.length)throw Error(errors.map(x=>x.formattedMessage).join('\n'));
 return out;
}
const cov='verifycoverage.sol',branch='verifybranch.sol';
sources[cov]={content:read('node_modules/hardhat/coverage.sol','utf8')};
sources[branch]={content:'pragma solidity 0.8.28; import "./'+cov+'"; library __Branch { function check(bool v,uint a,uint b) internal pure returns(bool){__HardhatCoverage.sendHit(v?a:b);return v;} }'};
const files=readdirSync('contracts').filter(x=>x.endsWith('.sol')).map(x=>'contracts/'+x);
const fixtures='test/contracts/IntegrationFixtures.sol';
sources[fixtures]={content:read(fixtures,'utf8')};
for(const file of files)sources[file]={content:read(file,'utf8')};
console.error("read original AST");
const originalAst=compile({'':['ast']}).sources;
for(const file of files){
 const code=sources[file].content;
 console.error("instrument",file);
 const edr=instrument(code,file,'0.8.28',cov);
 for(const m of edr.metadata)if(m.kind==='statement')meta.push({relativePath:file,tag:Buffer.from(m.tag).toString('hex'),startUtf16:m.startUtf16,endUtf16:m.endUtf16});
 sources[file].content=edr.source+'\nimport "'+branch+'";';
}
console.error("read instrumented AST");
const ast=compile({'':['ast']}).sources;
function visit(n,arr){
 if(!n||typeof n!=='object')return;
 if(['IfStatement','Conditional','ForStatement','WhileStatement','DoWhileStatement'].includes(n.nodeType)&&n.condition)arr.push(n.condition);
 for(const x of Object.values(n))visit(x,arr);
}
for(const file of files){
 const conditions=[],orig=[];visit(ast[file].ast,conditions);visit(originalAst[file].ast,orig);
 if(orig.length!==conditions.length)throw Error('condition metadata mismatch: '+file);
 const edits=[];
 for(const [i,c] of conditions.entries()){
  const [off,len]=c.src.split(':').map(Number);
  const line=read(file,'utf8').slice(0,Number(orig[i].src.split(':')[0])).split('\n').length;
  const pair=[true,false].map(v=>createHash('sha256').update(file+':'+i+':'+v).digest('hex'));
  branches.push({file,line,tags:pair});
  edits.push([off,'__Branch.check('],[off+len,',0x'+pair[0]+',0x'+pair[1]+')']);
 }
 let src=sources[file].content;
 for(const [p,str] of edits.sort((a,b)=>b[0]-a[0]))src=src.slice(0,p)+str+src.slice(p);
 sources[file].content=src;
}
console.error("compile coverage bytecode");
const out=compile({'*':['abi','evm.bytecode.object']});
const contracts={};for(const [file,cs] of Object.entries(out.contracts))for(const [name,c] of Object.entries(cs))contracts[file+':'+name]={abi:c.abi,bin:c.evm.bytecode.object};
write(join(dir,'suite.json'),JSON.stringify({contracts}));
write(join(dir,'meta.json'),JSON.stringify(meta));
write(join(dir,'branches.json'),JSON.stringify(branches));
const main=read('test/integration.mjs','utf8')
.replace("const network = await hre.network.connect('local');", "const hits = new Set(); hre.hooks.registerHandlers('network',{onCoverageData:async (_,data)=>{for(const t of data) hits.add(t);}}); const network = await hre.network.connect('local');")
.replace('await network.close();',"await (await import('node:fs/promises')).writeFile(join(build,backend+'-tags.json'),JSON.stringify([...hits])); await network.close();");
for(const b of ['diagnostic','groth16','plonk']){
 const file=join(dir,'coverage-suite.mjs');write(file,main);
 const fd=openSync(file,'r'), outFd=openSync(join(raw,'coverage-'+b+'.log'),'w');
 const p=spawnSync('node',['--input-type=module','-',process.cwd(),resolve(dir),b],{stdio:[fd,outFd,outFd]});
 closeSync(fd);closeSync(outFd);if(p.status!==0)throw Error(b+' exit '+p.status);

}
const all=new Set(['diagnostic','groth16','plonk'].flatMap(b=>JSON.parse(read(join(dir,b+'-tags.json')))));
const {CoverageManagerImplementation}=await import('../../node_modules/hardhat/dist/src/internal/builtin-plugins/coverage/coverage-manager.js');
const mgr=new CoverageManagerImplementation(resolve(dir,'coverage'));
await mgr.addMetadata(meta);await mgr.addData([...all]);
const report=await mgr.getReport();
for(const file of files){
 const f=report[file], bs=branches.filter(x=>x.file===file).flatMap(x=>x.tags), hit=bs.filter(t=>all.has(t)).length;
 console.log(file,'lines',f?f.executedLinesCount+'/'+f.lineExecutionCounts.size:'0/0','uncovered',f?[...f.unexecutedLines].sort((a,b)=>a-b).join(','):'N/A','branch outcomes',hit+'/'+bs.length);
}
