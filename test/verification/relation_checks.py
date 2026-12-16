"""Check the pinned --O2 R1CS, independently of witness generation."""
import json
import sys
from pathlib import Path

def check_bits(names, rows):
    # Accept any scaled nonzero polynomial k*x*(x-1) in one R1CS row.
    prime = 21888242871839275222246405745257275088548364400416034343698204186575808495617
    for index in range(8):
        wire = names[f'main.merklePathIndices[{index}]']
        for a, b, c in rows:
            if set(a) | set(b) | set(c) <= {'0', wire}:
                def val(part, key):
                    return int(part.get(key, 0))
                k = val(a, wire) * val(b, wire)
                linear = val(a, wire)*val(b, '0') + val(b, wire)*val(a, '0') - val(c, wire)
                const = val(a, '0')*val(b, '0') - val(c, '0')
                if k % prime and (linear+k) % prime == 0 and const % prime == 0:
                    break
        else:
            raise AssertionError(f'path indices are boolean: no bit row for index {index}')
    print('OK path indices are boolean')

def check_owner(names, rows):
    # The compiled key output participates in the spent note hash, not just the key hash.
    pk = names['main.pk.out']
    note = {v for name, v in names.items() if name.startswith('main.spent.hash.') and v != '-1'}
    if pk != '-1':
        for a, b, c in rows:
            wires = set(a) | set(b) | set(c)
            if pk in wires and note.intersection(wires):
                print('OK derived key feeds spent note')
                return
    raise AssertionError('derived key feeds spent note: no shared constraint')

if __name__ == '__main__':
    directory = Path(sys.argv[1])
    names = {}
    for line in (directory / 'main.sym').read_text().splitlines():
        _, wire, _, name = line.split(',', 3)
        names[name] = wire
    rows = json.loads((directory / 'constraints.json').read_text())['constraints']
    {'bits': check_bits, 'owner': check_owner}[sys.argv[2]](names, rows)
