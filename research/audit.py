from core import *
from collections import Counter
# Assigned to blinded texts, prior to reading runs/blindkey.json.
labels='U D U U D U E D S S S D U U U S D D S U E S D D D D S S D S'.split()
texts=Path('runs/blind.txt').read_text()
assert len(labels)==30
p=Path('logs/audit-pre.json')
if not p.exists():p.write_text(json.dumps(dict(labels=labels,sha=digest(texts.encode()))))
assert json.loads(p.read_text())==dict(labels=labels,sha=digest(texts.encode()))
print(Counter(labels))
if Path('runs/pilot.json').exists():
 keys=json.loads(Path('runs/blindkey.json').read_text())
 scores={r['id']:r for r in json.loads(Path('runs/pilot.json').read_text())}
 out=[dict(id=q,arm=k,method=l,score=scores[q]['codes'][k]) for (q,k),l in zip(keys,labels)]
 Path('runs/audit.json').write_text(json.dumps(out,indent=2))
 print(Counter((a['method'],a['score']) for a in out))
