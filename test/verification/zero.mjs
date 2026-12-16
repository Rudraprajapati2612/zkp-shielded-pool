import {fixture,json} from '../../scripts/fixture.ts';
import {wtns} from 'snarkjs';
import assert from 'node:assert/strict';
const dir=process.argv[2];
const x=await fixture(8,'transfer','zero-01',{inValue:0n,out1Value:0n,out2Value:0n,publicOut:0n});
await wtns.calculate(JSON.parse(json(x)),dir+'/main_js/main.wasm',dir+'/zero.wtns');
assert(await wtns.check(dir+'/main.r1cs',dir+'/zero.wtns'));
console.log('zero-01: depth 8 all values zero, witness check true');
process.exit(0);
