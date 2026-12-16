from pathlib import Path
from subprocess import check_output
import sys
n=Path(sys.argv[1])
assert (n/'report-1.md').is_file()
assert check_output(['git','branch','--show-current'],text=True).strip()=='verification'
mk=Path('Makefile')
test=Path('test/proof-signals.mjs')
target=Path('test/verification/bindings.mjs')
for f in [mk,test]:
 assert f.read_bytes()==check_output(['git','show','b93b589:'+str(f)])
assert not target.exists()
src=test.read_text()
start=src.index('if (process.argv[1]')
end=src.index('    checkOrder(input, signals);',start)
cli=src[start:end]
body=src[end:src.index('    console.log(JSON.stringify')]
body=body.replace("    const verifier =", """    assert.equal(vk.protocol, backend);
    assert.equal(proof.protocol, backend);
    assert.equal(vk.nPublic, fields.length);
    if (backend === 'groth16') {
        // IC[0] is the constant. Exported finite points have normalized Z = 1.
        assert.equal(vk.IC.length, fields.length + 1);
        for (const [index, name] of fields.entries()) {
            const point = vk.IC[index + 1];
            assert.ok(Array.isArray(point) && point.length === 3, 'Malformed IC for ' + name);
            assert.equal(point[2], '1', 'Infinite or unnormalized IC for ' + name);
        }
    }
    const verifier =""")
src=src[:start]+"""export async function verifySignals(backend, input, signals, vk, proof) {
"""+body+"""    return {backend, verified: true, order: fields, rejectedMutations: fields,
        finiteIC: backend === 'groth16' ? fields.length : undefined};
}

"""+cli+"""    console.log(JSON.stringify(await verifySignals(backend, input, signals, vk, proof)));
    process.exit(0);
}
"""
text=mk.read_text()
assert '.PHONY: integration-test\nintegration-test:\n' in text
text=text.replace('.PHONY: integration-test\nintegration-test:\n','.PHONY: integration-test binding-test\nbinding-test:\n\tnode test/verification/bindings.mjs\n\nintegration-test: binding-test\n')
test.write_text(src)
target.write_text("// Required by make integration-test. Run from the repository root.\nimport assert from 'node:assert/strict';\nimport {createHash} from 'node:crypto';\nimport {readFile} from 'node:fs/promises';\nimport {verifySignals} from '../proof-signals.mjs';\n\nasync function checkedJson({path, sha256}) {\n    const bytes = await readFile(path);\n    assert.equal(createHash('sha256').update(bytes).digest('hex'), sha256,\n        'Artifact digest mismatch: ' + path);\n    return JSON.parse(bytes);\n}\n\nconst manifest = JSON.parse(await readFile('artifacts/MANIFEST.json', 'utf8'));\nfor (const depth of [8, 12, 16, 20]) {\n    const record = manifest.depths[depth];\n    for (const backend of ['groth16', 'plonk']) {\n        const files = record.backends[backend];\n        const vk = await checkedJson(files.vkey);\n        for (const mode of ['transfer', 'withdrawal']) {\n            const [input, signals, proof] = await Promise.all([\n                checkedJson(record.inputs[mode].fixture),\n                checkedJson(files[mode].public),\n                checkedJson(files[mode].proof)\n            ]);\n            const result = await verifySignals(backend, input, signals, vk, proof);\n            console.log(JSON.stringify({run: manifest.run, depth, mode, ...result}));\n        }\n    }\n}\nprocess.exit(0); // snarkjs keeps its WASM worker pool alive.\n")
mk.write_text(text)
