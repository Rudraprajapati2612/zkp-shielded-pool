from pathlib import Path
from subprocess import check_output
import re
src=Path('circuits/transact.circom').read_text().splitlines()
p=Path('artifacts/build/counts')
for name,start,end,inputs in [('key',62,67,'sk'),('nf',68,72,'sk rho nullifier'),('outputs',86,95,'out1Value out1Pk out1Rho out2Value out2Pk out2Rho outCommitment1 outCommitment2'),('range',97,104,'inValue out1Value out2Value publicOut'),('payout',107,118,'recipient publicOut poolContext'),('input',74,77,'inValue ownerPk rho')]:
 f=p/(name+'.circom')
 body='\n'.join(src[start-1:end]).replace('pk.out','ownerPk')
 f.write_text('pragma circom 2.2.2;\ninclude "transact.circom";\ntemplate Block(){\n'+''.join('signal input '+x+';\n' for x in inputs.split())+body+'\n}\ncomponent main = Block();\n')
 cmd=['.tools/bin/circom',str(f),'-l','circuits','-l','node_modules','--O0','--r1cs','-o',str(p)]
 print(*cmd)
 s=check_output(cmd,text=True,stderr=-2)
 print(s)
 print(name,sum(map(int,re.findall(r'linear constraints: (\d+)',s))))
