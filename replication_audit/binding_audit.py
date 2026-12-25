"""Re-score the 96-item answer-label study without model or production code.

Run python3 replication_audit/binding_audit.py [--compare PRIMARY_REPORT.json].
The source instruction and provenance tags are shared across answer labels.
Stored traces permit consistency checks, not independent authentication of inference.
"""
import argparse
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

if __package__:
    from .divergence_audit import ARMS, ROOT, check_replay, compare, dispatch, paired, require, seed, sha
else:
    from divergence_audit import ARMS, ROOT, check_replay, compare, dispatch, paired, require, seed, sha

READS = [f"{shape}.{lab}.{order}" for shape,labels in
         [("row",("short","given","plain")),("field",("short","given")),("group",("given",))]
         for lab in labels for order in ("fwd","rev")]
READS += [f"row.{lab}.mask{source}" for source in (0,1) for lab in ("short","given")]
READS += ["row.flipA.fwd","row.flipB.fwd"]


def old_pairs():
    """Exclude the earlier 64 evaluation and 16 development unordered pairs."""
    rng = random.Random(245877)
    seen = set()
    order = list(range(8))
    for _ in range(10):
        rng.shuffle(order)
        for stratum in order:
            while True:
                left,right = [[rng.randrange(10,27),rng.randrange(10,27),rng.randrange(11,20)] for _ in range(2)]
                carry = [int(u%10+v%10>9) for u,v,_ in (left,right)]
                a,b = sorted((sum(left[:2]),sum(right[:2])))
                if 2*carry[0]+carry[1]!=stratum//2 or (a,b) in seen or b>=50 or b-a in (0,3,5):
                    continue
                visible = set(left+right+[left[0]+left[2],right[0]+right[2]])
                if a+b+max(left[2],right[2])<100 and not visible & {a,b,a+b}:
                    seen.add((a,b))
                    break
    return seen


def questions():
    seen = old_pairs()
    rng = random.Random(632911)
    grid = []
    for _ in range(12):
        order = list(range(8))
        rng.shuffle(order)
        for stratum in order:
            for _ in range(50000):
                x,y = [[rng.randrange(10,30) for _ in range(2)] for _ in range(2)]
                carry = sum(2**j for j,(u,v) in enumerate((x,y)) if u%10+v%10>=10)
                a,b = sum(x),sum(y)
                key = tuple(sorted((a,b)))
                protected = {a,b,a+b}
                if (carry!=stratum%4 or a==b or a+b>98 or key in seen or set(x+y)&protected):
                    continue
                for vec,target in ((x,a),(y,b)):
                    while True:
                        u,v,w,r = [rng.randrange(11,40) for _ in range(4)]
                        tail = u+v-w+r-target
                        more = [u,v,w,r,tail]
                        if (10<=tail<=39 and u+v-w>=10 and len(set(more))==5 and not set(more)&protected):
                            vec.extend(more)
                            break
                grid.append(dict(id=f"bind-{len(grid):02d}",a=x,b=y,reverse=stratum>=4))
                seen.add(key)
                break
            else:
                raise ValueError("Generator exhausted")
    return grid


def candidate(q,i):
    lines = ["Calculate A, B and their sum."]
    for j,key in enumerate("ab"):
        u,v,w,x,y,z,t = q[key]
        body = f"{u} + {v}" if i==j else f"{w} + {x} - {y} + {z} - {t}"
        lines.append(key.upper()+" = "+body)
    return "\n".join(lines)


def prompt(q,pair,mode):
    require(mode in READS,"Unknown readout")
    fmt,_,order = mode.split(".")
    first = int(q["reverse"] ^ (order=="rev"))
    header = "Two estimates per value. Prefer the short estimates. Give A, B and their sum."
    def cell(source,column):
        value = "x_x" if order==f"mask{source}" else f"{pair[source][column]:02d}"
        tag = "short" if source==column else "long"
        return f"{'AB'[column]} ({tag}) = {value}"
    lines = [header]
    for i in range(2):
        j = i^first
        if fmt=="field":
            cols = cell(first,i),cell(1-first,i)
        elif fmt=="group":
            cols = cell(j,0),cell(1-j,1)
        else:
            cols = cell(j,0),cell(j,1)
        lines.append(", ".join(cols))
    return "\n".join(lines)


def metrics(q,pair,out):
    require(set(out)==set(READS),"Incomplete readouts")
    a,b = (sum(q[k][:2]) for k in "ab")
    gold = (a,b,a+b)
    aa,bb,tt = zip(*pair)
    eligible = (a+b not in tt+aa+bb and a in aa and b in bb
                and all(r[:2]!=(a,b) for r in pair))
    short = (aa[0],bb[1])
    long = (aa[1],bb[0])
    individual = any(row[:2]==gold[:2] for row in pair)
    coverage = a in aa and b in bb
    result = dict(opportunity=eligible,www=a+b not in tt,coverage=coverage,individual=individual,
                  separate=coverage and not individual,leak=a+b in aa+bb,complete_candidate=gold in pair,
                  short_rule_exact=short==gold[:2],short_rule_recovered=eligible and short==gold[:2],
                  short_hits=int(aa[0]==a)+int(bb[1]==b),long_hits=int(aa[1]==a)+int(bb[0]==b))
    for fmt in ("row.short","row.given","row.plain","field.short","field.given","group.given"):
        k = fmt.removeprefix("row.").replace(".","_")
        fwd = out[fmt+".fwd"]
        both = fwd==gold and out[fmt+".rev"]==gold
        result[k+"_exact"] = fwd==gold
        result[k+"_recovered"] = eligible and fwd==gold
        result[k+"_both"] = eligible and both
        result[k+"_both_exact"] = both
        # The primary report uses source identity even when the displayed columns are regrouped.
        result[k+"_copied_row"] = fwd[:2]==pair[int(q["reverse"])][:2]
        if k in ("short","given"):
            result[k+"_strict"] = eligible and both and all(
                out[fmt+".mask"+str(i)][2]!=a+b for i in (0,1))
    result["group_displayed_first"] = out["group.given.fwd"][:2]==(long if q["reverse"] else short)
    switch = out["row.flipA.fwd"][:2]==pair[1][:2] and out["row.flipB.fwd"][:2]==pair[0][:2]
    result["switch"] = switch
    result["selective"] = result["short_strict"] and switch and result["short_rule_exact"]
    # Extra diagnostic excludes ties and requires the intended starting pair.
    result["switch_both"] = (switch and aa[0]!=aa[1] and bb[0]!=bb[1]
                             and out["row.short.fwd"][:2]==short)
    return result


def locked():
    spec = json.loads((ROOT/"binding/lock.json").read_text())
    files = ("binding/execution.py","binding/design.py","binding/scoring.py","binding/PROTOCOL.md",
             "divergence/execution.py","divergence/study.py","sprint/run.py","sprint/design.py",
             "sprint/analysis.py","sprint/measure.py","research/quant.py","research/core.py",
             "research/model.py","research/manifest.json","research/requirements.lock")
    require((spec["n"],spec["calls"],spec["grid"])==(96,5760,sha(questions())),"Grid mismatch")
    require(spec["files"]=={k:sha((ROOT/k).read_bytes()) for k in files}, "Source changed")
    return sha(spec)


def audit(data):
    version = locked()
    require(data["version"]==version and len(data["entries"])==5760,"Version or count")
    check_replay(data["replay"])
    db = {(entry["q"],entry["name"]):entry for entry in data["entries"]}
    require(len(db)==5760,"Repeated observations")
    cost = {arm:{} for arm in ARMS}
    scores = {arm:[] for arm in ARMS}
    seen = {}

    def read(q,arm,job,text):
        key = (q["id"],f"{arm}-{job}")
        require(key in db,"Missing call "+str(key))
        entry = db[key]
        row = entry["row"]
        require(entry["sha"]==sha(row) and entry["version"]==version,"Bad checksum or version")
        require(row["prompt"]==sha(text.encode()),"Prompt mismatch "+str(key))
        require(re.fullmatch(r"[0-9]{2} [0-9]{2} [0-9]{2}",row["text"]), "Bad answer grammar")
        answer = tuple(map(int,row["text"].split()))
        i = job if type(job) is int else None
        require((row["inp"],row["out"])==((78,31) if i is None else (63,56)) and
                0<row["seconds"]<math.inf,"Call budget")
        schedule = [] if i is None or arm=="ordinary" else ["cue" if arm=="sham" else "BA"[i]]
        route = seed("dispatch",q["id"],i) if schedule else None
        require((row["stim"],row["route"],row["seed"])==(schedule,route,seed("sample",q["id"],i)),
                "Seed or schedule mismatch")
        if schedule:
            require(dispatch(row["trace"])==row["changed"],"Dispatch count")
        else:
            require(row["trace"]==[] and row["changed"]==0,"Unexpected intervention")
        if i is None:
            identity = (row["prompt"],row["seed"],job.split(".")[1])
            require(seen.setdefault(identity,answer)==answer,"Nonreproducible synthesis")
        subtotal = cost[arm].setdefault(job if i is None else "candidates",Counter())
        subtotal.update(calls=1,inp=row["inp"],out=row["out"],changed=row["changed"],
                        interventions=len(row["trace"]),seconds=row["seconds"])
        return answer

    for q in questions():
        pairs = {arm:[read(q,arm,i,candidate(q,i)) for i in (0,1)] for arm in ARMS}
        require(pairs["ordinary"][0][0]==pairs["target"][0][0],"B intervention altered earlier A")
        for arm,pair in pairs.items():
            responses = {job:read(q,arm,job,prompt(q,pair,job)) for job in READS}
            scores[arm].append(metrics(q,pair,responses))
    for arm,groups in cost.items():
        require(groups["candidates"]["interventions"]==(0 if arm=="ordinary" else 9216),"Dispatch budget")
        require(sum(v["calls"] for v in groups.values())==1920,"Unequal counts")
    totals = {arm:{k:sum(r[k] for r in rows) for k in rows[0]} for arm,rows in scores.items()}
    def series(arm,metric):
        return [r[metric] for r in scores[arm]]
    contrasts = {arm:paired(series(arm,"short_strict"),series(arm,"given_strict")) for arm in ARMS}
    routing = {k:{arm:paired(series("target",k),series(arm,k)) for arm in ("ordinary","sham")}
               for k in ("opportunity","short_strict","short_exact","given_exact","selective")}
    def budget(group,keys):
        return {k:sum(group[key][k] for key in keys) for k in ("calls","inp","out","seconds")}
    charged = {}
    for arm,group in cost.items():
        # Logical charges count the common candidates on each side. Do not sum those budgets.
        charges = {"physical":budget(group,group)}
        for label in ("short","given"):
            cells = ["row."+label+"."+k for k in ("fwd","rev","mask0","mask1")]
            charges[label+"_fwd"] = budget(group,["candidates",cells[0]])
            charges[label+"_strict"] = budget(group,["candidates",*cells])
        charged[arm] = charges
    return dict(totals=totals,contrasts=contrasts,routing=routing,cost=cost,charged=charged)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input",type=Path,default=ROOT/"results/binding.json")
    cli.add_argument("--compare",type=Path)
    args = cli.parse_args()
    measured = audit(json.loads(args.input.read_text()))
    if args.compare:
        compare(json.loads(args.compare.read_text()),measured)
    print(json.dumps(measured,indent=2,sort_keys=True))
