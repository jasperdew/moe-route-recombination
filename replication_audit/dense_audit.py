"""Recompute the dense comparator using only stdlib and independent audit helpers.

Use python3 replication_audit/dense_audit.py --compare PRIMARY_REPORT.json
Checks the projected arithmetic records, not unretained text or model weights.
"""
import argparse
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from . import binding_audit as ba, sprint_audit as sa
else:
    import binding_audit as ba
    import sprint_audit as sa

ROOT, sha, require = sa.ROOT, sa.sha, sa.require
FRAMES = ("eq","fields")
READS = [f"row.{label}.{view}" for label in ("short","given") for view in ("fwd","rev","mask0","mask1")]


def selected():
    table,_ = sa.design()
    strata = defaultdict(list)
    for i in range(24,216):
        style,values = table[i]
        a,b = values[0]
        strata[style,a>b,a%10+b%10>9].append(i)
    rng = random.Random(938412)
    require(len(strata)==12 and all(len(v)==16 for v in strata.values()),"Wrong strata")
    return [idx for k in sorted(strata) for idx in rng.sample(strata[k],4)]


def locked():
    spec = json.loads((ROOT/"external_check/lock.json").read_text())
    require((spec["batch"],spec["calls"],spec["families"])==(4,1824,selected()),"Lock grid")
    files = ("external_check/weights.py","external_check/run.py","external_check/score.py",
             "external_check/PROTOCOL.md","sprint/design.py","sprint/measure.py","sprint/frames.py",
             "sprint/run.py","sprint/analysis.py","sprint/release.py","binding/design.py",
             "binding/execution.py","binding/scoring.py","research/requirements.lock",
             "divergence/study.py","divergence/execution.py")
    require(spec["files"]=={k:sha((ROOT/k).read_bytes()) for k in files}, "Source changed")
    return sha(spec)


def frames():
    """Token IDs of fixed text in the pinned Qwen vocabulary. Strings copy earlier digits."""
    pair = [None,None]
    plans = {"fields":[32,284,220]+pair+[198,33,284,220]+pair+[198,9190,284,220]+pair}
    for name,op in (("eq",488),("minus",481),("pipe",760),("word",5519)):
        plans[name] = [198]*4+[9190,284,220]+pair+[op,220]+pair+[284,220]+pair
    for name in READS:
        lab = 8676 if ".short." in name else 41968
        plans[name] = ([32,320,lab,8,284,220]+pair+[198,33,320,lab,8,284,220]+pair+
                       [198,9190,284,220,"0","1",488,220,"2","3",284,220]+pair)
    return plans


def sources(path):
    data = json.loads(path.read_text())
    ba.audit(data)
    db = {(r["q"],r["name"]):tuple(map(int,r["row"]["text"].split())) for r in data["entries"]}
    return {q["id"]:[db[q["id"],f"target-{i}"] for i in range(2)] for q in ba.questions()}


def jobs(pairs):
    by_id = defaultdict(list)
    for job in sa.plan("main"):
        by_id[int(job["id"].split("/")[0])].append(job)
    grid = [j for i in selected() for j in by_id[i]]
    for q in ba.questions():
        idx = q["id"]
        for mode in READS:
            grid.append(dict(id=idx+"/"+mode,mode=mode,prompt=ba.prompt(q,pairs[idx],mode),
                             seed=ba.seed("sample",idx,None),force=""))
    return grid


def readout(ab,pair,out):
    require(set(out)==set(READS),"Incomplete readout")
    a,b = ab
    gold = (a,b,a+b)
    aa,bb,tt = zip(*pair)
    eligible = a in aa and b in bb and a+b not in aa+bb+tt and all(r[:2]!=ab for r in pair)
    z = dict(opportunity=eligible)
    for name in ("short","given"):
        key = "row."+name+"."
        exact = out[key+"fwd"]==gold
        reverse = out[key+"rev"]==gold
        deleted = all(out[key+m][-1]!=a+b for m in ("mask0","mask1"))
        z[name+"_exact"] = exact
        z[name+"_recovered"] = eligible and exact
        z[name+"_strict"] = eligible and exact and reverse and deleted
    return z


def triple(row):
    text = row["digits"]
    return tuple(int(text[k:k+2]) for k in (0,2,4))


def family(targets,rows):
    """Use the projected final number directly, never fill in a missing result."""
    counts = Counter()
    strict,continued = {},{}
    for k,(a,b) in targets.items():
        row = rows[k]
        x,y,t = triple(row)
        e = row["expression"]
        final = None if not row["ended"] or e=="invalid" else (e[-1] if e else t)
        matched = sorted([x,y])==sorted([a,b])
        if k in ("A","B"):
            strict[k] = t!=a+b
            continued[k] = final is not None and final!=a+b
        else:
            strict[k] = matched and t==a+b
            continued[k] = matched and final==a+b
        if k.isnumeric():
            counts.update(right=t==a+b,extended=final==a+b,extract=matched,ordered=(x,y)==(a,b),
                          copy=t in (a,b),ended=row["ended"],parsed=final is not None)
    counts.update(strict=int(all(strict.values())),continued=int(all(continued.values())),
                  crossed=int(all(v for k,v in strict.items() if k.isnumeric())),
                  complete=int(all(v for k,v in continued.items() if k.isnumeric())))
    return counts


def audit(data,pairs):
    spec = locked()
    grid = jobs(pairs)
    require(len(pairs)==96 and len(grid)==1824 and data["version"]==spec and data["grid"]==sha(grid),
            "Wrong data version, selection, candidates or prompts")
    require(data["plans"]==frames(),"Decoder frame mismatch")
    cal = data["calibration"]
    require(len(cal)==8 and {(v[0],v[1]) for v in cal}=={(i,k) for i in range(4) for k in range(2)},
            "Incomplete calibration")
    for _,_,delta,arg1,arg2,d1,d2 in cal:
        require(0<=delta<.1 and arg1==arg2>=0 and 0<=d1==d2<10, "Calibration failed")
    index = {job["id"]:job for job in grid}
    obs, lengths, cost = {},{},defaultdict(Counter)
    for packet in data["batches"]:
        block = packet["batch"]
        require(packet["version"]==spec and packet["sha"]==sha(block), "Bad packet")
        n = len(block["records"])
        require(1<=n<=4 and type(block["prefill"]) is int and block["prefill"]>0 and
                0<block["seconds"]<=block["with_tail"]<math.inf,"Batch metadata")
        modes = set()
        for r in block["records"]:
            idx = r["id"]
            require(idx in index and idx not in obs,"Unknown or repeated row")
            mode,prompt = index[idx]["mode"],index[idx]["prompt"]
            modes.add(mode)
            require(lengths.setdefault(prompt,block["prefill"])==block["prefill"] and
                    block["out"]==len(data["plans"][mode]),"Unequal token counts")
            require(re.fullmatch("[0-9]{6}",r["digits"]) and type(r["ended"]) is bool and
                    type(r["count"]) is int, "Malformed prediction")
            e = r["expression"]
            require(e=="invalid" or e==[] or (isinstance(e,list) and len(e)==2 and
                    all(type(x) is int and 0<=x<=999 for x in e)),"Malformed projected arithmetic")
            if mode in FRAMES:
                require(1<=r["count"]<=12 and (r["ended"] or r["count"]==12),"Suffix count")
            else:
                require(r["count"]==0 and not r["ended"] and e==[],"Unexpected suffix on selection task")
            obs[idx] = r
        require(len(modes)==1,"Mixed batch")
        group = mode if mode in FRAMES else mode.split(".")[1]
        cost[group].update(calls=n,inp=n*block["prefill"],out=n*block["out"],
                           seconds=block["seconds"],with_tail=block["with_tail"])
    require(obs.keys()==index.keys(),"Incomplete grid")
    for x,y in (FRAMES,("short","given")):
        require(all(cost[x][k]==cost[y][k] for k in ("calls","inp","out")),"Budget mismatch")

    table,_ = sa.design()
    by_mode = {}
    totals = {}
    for mode in FRAMES:
        values = []
        for idx in selected():
            targets = sa.variants(table[idx][1])
            rows = {k:obs[f"{idx}/{k}/{mode}"] for k in targets}
            values.append(family(targets,rows))
        by_mode[mode] = values
        totals[mode] = {k:sum(r[k] for r in values) for k in values[0]}
    contrasts = {k:sa.paired(*[[r[k] for r in by_mode[m]] for m in FRAMES])
                 for k in ("strict","complete","continued")}
    borrows = []
    for q in ba.questions():
        idx = q["id"]
        answers = {mode:triple(obs[idx+"/"+mode]) for mode in READS}
        ab = tuple(sum(q[k][:2]) for k in "ab")
        borrows.append(readout(ab,pairs[idx],answers))
    strict = sa.paired([r["short_strict"] for r in borrows],[r["given_strict"] for r in borrows])
    return dict(cost=cost,totals=totals,contrasts=contrasts,strict=strict,
                readouts={k:sum(r[k] for r in borrows) for k in borrows[0]})


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input",type=Path,default=ROOT/"results/dense.json")
    cli.add_argument("--binding",type=Path,default=ROOT/"results/binding.json")
    cli.add_argument("--compare",type=Path)
    args = cli.parse_args()
    measured = audit(json.loads(args.input.read_text()),sources(args.binding))
    if args.compare:
        sa.compare(json.loads(args.compare.read_text()),measured)
    print(json.dumps(measured,indent=2,sort_keys=True))
