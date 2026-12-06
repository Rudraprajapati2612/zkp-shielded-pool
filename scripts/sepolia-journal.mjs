import assert from 'node:assert/strict';
import {readFile, writeFile, link, unlink} from 'node:fs/promises';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {Transaction, keccak256} from 'ethers';

export const CHAIN = 11155111n;
export const json = v => JSON.stringify(v, (_,x) => typeof x === 'bigint' ? x.toString() : x, 2);
export async function requireSepolia(provider) {
    if (BigInt(await provider.send('eth_chainId', [])) !== CHAIN) throw Error('wrong chain');
}
export async function readRecord(path) {
    try {return JSON.parse(await readFile(path,'utf8'));}
    catch (e) {if (e.code === 'ENOENT') return null; throw e;}
}
export async function publish(path, value) {
    // The hard link publishes a fully written file without replacing an older observation.
    const tmp = path+'.'+randomUUID()+'.tmp';
    await writeFile(tmp,json(value)+'\n',{flag:'wx',flush:true});
    try {await link(tmp,path);} finally {await unlink(tmp);}
}

// Record only public unsigned fields plus a hash before broadcasting. On retry
// re-sign the identical envelope. A timeout cannot advance the nonce twice.
export async function submit(dir, label, wallet, request) {
    await requireSepolia(wallet.provider);
    const prefix = join(dir,label);
    let intent = await readRecord(prefix+'.intent.json');
    if (!intent) {
        const unsigned = await wallet.populateTransaction({...await request(),chainId:CHAIN});
        const tx = Transaction.from(await wallet.signTransaction(unsigned));
        intent = {sender:wallet.address,hash:tx.hash,unsigned:tx.unsignedSerialized};
        await publish(prefix+'.intent.json',intent);
    }
    assert.equal(intent.sender,wallet.address);
    const tx = Transaction.from(intent.unsigned);
    assert.equal(tx.chainId,CHAIN);
    const confirmed = await readRecord(prefix+'.receipt.json');
    let receipt = await wallet.provider.getTransactionReceipt(intent.hash);
    if (confirmed) {
        assert.equal(receipt?.blockHash,confirmed.blockHash,'previous receipt no longer canonical');
        assert.equal(receipt.status,1);
        return receipt;
    }
    if (!receipt) {
        if (!await wallet.provider.getTransaction(intent.hash)) {
            const signed = await wallet.signTransaction(tx);
            assert.equal(keccak256(signed),intent.hash);
            await wallet.provider.broadcastTransaction(signed);
        }
        receipt = await wallet.provider.waitForTransaction(intent.hash,1,180000);
    }
    assert.ok(receipt,'pending transaction: retry to reconcile');
    await publish(prefix+'.receipt.json',receipt.toJSON());
    assert.equal(receipt.status,1,'transaction reverted');
    return receipt;
}
