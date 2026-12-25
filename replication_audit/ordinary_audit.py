"""Audit the post-result ordinary control and recompute paired routing effects."""
import json,argparse
from pathlib import Path
if __package__:
 from . import transfer_audit as ta
else:
 import transfer_audit as ta
def report():
 samples={}
 for arm,label in [('target','transfer'),('ordinary','ordinary')]:
  data=json.loads((ta.ROOT/f'results/{label}-dense.json').read_text())
  pairs=ta.sources(ta.ROOT/'results/confirmation.json',arm)
  samples[arm]=ta.audit(data,pairs,arm,True)
 result=ta.audit(data,pairs,'ordinary')
 result['routing']={k:ta.sa.paired(*[[z[k] for z in samples[a]] for a in ('target','ordinary')]) for k in ('field_exact','field_clean_strict','row_exact','clean_opportunity','selective')}
 return result
if __name__=='__main__':
 cli=argparse.ArgumentParser()
 cli.add_argument('--compare',type=Path);args=cli.parse_args();d=report()
 if args.compare:ta.sa.compare(json.loads(args.compare.read_text()),d)
 print(json.dumps(d,indent=2))
