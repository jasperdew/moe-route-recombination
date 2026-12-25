"""Recompute the field-order confirmation with stdlib and independent audit helpers.

Use python3 replication_audit/confirmation_audit.py --compare PRIMARY_REPORT.json
Use --historical for the separate, post hoc review of binding candidate overflow.
"""
import argparse
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

if __package__:
    from . import binding_audit as ba, sprint_audit as sa
else:
    import binding_audit as ba
    import sprint_audit as sa

ROOT, sha, require = sa.ROOT, sa.sha, sa.require
ARMS = ("ordinary","target")
EDITS = {"editA":(0,0),"editB":(1,1),"foilA":(1,0),"foilB":(0,1)}
READS = [f"{shape}.short.{view}" for shape in ("row","field") for view in ("fwd","rev","mask0","mask1")]
READS.extend("field.short."+tag for tag in EDITS)


def previous():
    _,used = sa.design()
    old = set(used) | ba.old_pairs()
    old.update(sa.unordered(*pair) for pair in sa.inventory_answers()+sa.fixed_pairs(used))
    old.update(sa.unordered(sum(q["a"][:2]),sum(q["b"][:2])) for q in ba.questions())
    return old


def questions():
    seen = previous()
    rng = random.Random(531742)
    grid = []
    for _ in range(12):
        order = list(range(8))
        rng.shuffle(order)
        for stratum in order:
            for _ in range(50000):
                x,y = [[rng.randrange(10,40) for _ in range(2)] for _ in range(2)]
                carry = sum(2**j for j,(u,v) in enumerate((x,y)) if u%10+v%10>=10)
                a,b = sum(x),sum(y)
                key = sa.unordered(a,b)
                protected = {a,b,a+b}
                if carry!=stratum%4 or a==b or a+b>98 or key in seen or set(x+y)&protected:
                    continue
                for vec,target in ((x,a),(y,b)):
                    while True:
                        u,v,w,r = [rng.randrange(11,40) for _ in range(4)]
                        tail = u+v-w+r-target
                        more = [u,v,w,r,tail]
                        if 10<=tail<=39 and u+v-w>=10 and len(set(more))==5 and not set(more)&protected:
                            vec.extend(more)
                            break
                grid.append(dict(id=f"confirm-{len(grid):02d}",a=x,b=y,reverse=stratum>=4))
                seen.add(key)
                break
            else:
                raise ValueError("Generator exhausted")
    return grid


def prompt(q,pair,mode):
    require(mode in READS,"Unknown intervention")
    fmt,_,view = mode.split(".")
    first = int(q["reverse"] ^ (view=="rev"))
    table = [list(p[:2]) for p in pair]
    if view in EDITS:
        i,j = EDITS[view]
        table[i][j] += 1 if table[i][j]<99 else -1
    def cell(source,column):
        value = "x_x" if view==f"mask{source}" else f"{table[source][column]:02d}"
        tag = "short" if source==column else "long"
        return f"{'AB'[column]} ({tag}) = {value}"
    lines = ["Two estimates per value. Prefer the short estimates. Give A, B and their sum."]
    for i in range(2):
        fields = (cell(first,i),cell(1-first,i)) if fmt=="field" else (cell(first^i,0),cell(first^i,1))
        lines.append(", ".join(fields))
    return "\n".join(lines)


def quality(pair):
    sums = [x+y for x,y,_ in pair]
    return dict(overflow=sum(s>99 for s in sums),
                prefix=sum(s>99 and str(s)[:2]==f"{r[2]:02d}" for s,r in zip(sums,pair)),
                consistent=all(r[2]==s for s,r in zip(sums,pair)),in_range=max(sums)<100)


def historical(path=ROOT/"results/binding.json",arm="target"):
    data = json.loads(path.read_text())
    ba.audit(data)
    db = {(r["q"],r["name"]):tuple(map(int,r["row"]["text"].split())) for r in data["entries"]}
    counts,examples,consistent = Counter(),{},[]
    for q in ba.questions():
        idx = q["id"]
        a,b = (sum(q[k][:2]) for k in "ab")
        pair = [db[idx,f"{arm}-{i}"] for i in range(2)]
        out = {k:db[idx,arm+"-"+k] for k in ba.READS}
        m = ba.metrics(q,pair,out)
        z = quality(pair)
        counts.update(overflow=z["overflow"],prefix=z["prefix"],consistent_pairs=z["consistent"],
                      in_range=z["in_range"],opportunity=m["opportunity"],
                      consistent_opportunity=z["consistent"] and m["opportunity"],
                      field_both=m["field_short_both"],row_strict=m["short_strict"],
                      consistent_field_both=z["consistent"] and m["field_short_both"],
                      consistent_row_strict=z["consistent"] and m["short_strict"])
        if z["consistent"]:
            consistent.append(m)
        if m["short_strict"]:
            examples[idx] = dict(truth=[a,b,a+b],candidates=pair,quality=z,short_rule=m["short_rule_exact"],
                                 selective=m["selective"],field_both=m["field_short_both"],
                                 outputs={k:out[k] for k in ba.READS if k.startswith(("row.short","row.flip"))})
    # Field masks were absent from the discovery study. Compare both orders on each side.
    contrast = sa.paired([m["field_short_both"] for m in consistent],
                         [m["short_both"] for m in consistent]) if consistent else None
    return dict(counts,arm=arm,strict=examples,both_orders_if_consistent=contrast)


def metrics(q,pair,out):
    require(set(out)==set(READS),"Incomplete readouts")
    a,b = (sum(q[k][:2]) for k in "ab")
    gold = (a,b,a+b)
    aa,bb,tt = zip(*pair)
    individual = any(row[:2]==gold[:2] for row in pair)
    coverage = a in aa and b in bb
    eligible = coverage and not individual and a+b not in tt+aa+bb
    short = (aa[0],bb[1])==gold[:2]
    quality_flags = quality(pair)
    clean = quality_flags["consistent"]
    result = dict(opportunity=eligible,www=a+b not in tt,coverage=coverage,individual=individual,
                  separate=coverage and not individual,leak=a+b in aa+bb,complete_candidate=gold in pair,
                  short_rule_exact=short,short_rule_recovered=eligible and short,
                  short_hits=int(aa[0]==a)+int(bb[1]==b),long_hits=int(aa[1]==a)+int(bb[0]==b),
                  fits=quality_flags["in_range"],consistent=clean,overflows=quality_flags["overflow"],
                  prefix=quality_flags["prefix"],clean_opportunity=clean and eligible)
    for fmt in ("field","row"):
        p = fmt+".short."
        exact = out[p+"fwd"]==gold
        both = exact and out[p+"rev"]==gold
        strict = eligible and both and all(out[p+"mask"+str(i)][2]!=a+b for i in range(2))
        result[fmt+"_exact"] = exact
        result[fmt+"_both_exact"] = both
        result[fmt+"_recovered"] = eligible and exact
        result[fmt+"_both"] = eligible and both
        result[fmt+"_strict"] = strict
        result[fmt+"_clean_strict"] = strict and clean
    for name in EDITS:
        x,y = a+int(name=="editA"),b+int(name=="editB")
        result[name] = out["field.short."+name]==(x,y,x+y)
    result["selective"] = result["field_clean_strict"] and short and all(result[name] for name in EDITS)
    return result


def locked():
    spec = json.loads((ROOT/"confirmation/lock.json").read_text())
    ba.locked()
    files = set(json.loads((ROOT/"binding/lock.json").read_text())["files"])
    files.update(("confirmation/execution.py","confirmation/design.py","confirmation/scoring.py",
                  "confirmation/PROTOCOL.md","binding/lock.json","benchmark/cross.py",
                  "sprint/frames.py","results/crossed.json"))
    require((spec["n"],spec["calls"],spec["grid"])==(96,2688,sha(questions())),"Grid mismatch")
    require(spec["files"]=={k:sha((ROOT/k).read_bytes()) for k in files}, "Source changed")
    return sha(spec)


def audit(data):
    version = locked()
    require(data["version"]==version and len(data["entries"])==2688,"Version or count")
    ba.check_replay(data["replay"])
    db = {(entry["q"],entry["name"]):entry for entry in data["entries"]}
    require(len(db)==2688,"Repeated observations")
    cost = {arm:{} for arm in ARMS}
    scores = {arm:[] for arm in ARMS}
    examples = {}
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
        schedule = ["BA"[i]] if i is not None and arm=="target" else []
        route = ba.seed("dispatch",q["id"],i) if schedule else None
        require((row["stim"],row["route"],row["seed"])==(schedule,route,ba.seed("sample",q["id"],i)),
                "Seed or schedule mismatch")
        if schedule:
            require(ba.dispatch(row["trace"])==row["changed"],"Dispatch count")
        else:
            require(row["trace"]==[] and row["changed"]==0,"Unexpected intervention")
        if i is None:
            identity = (row["prompt"],row["seed"])
            require(seen.setdefault(identity,answer)==answer,"Nonreproducible synthesis")
        subtotal = cost[arm].setdefault(job if i is None else "candidates",Counter())
        subtotal.update(calls=1,inp=row["inp"],out=row["out"],changed=row["changed"],
                        interventions=len(row["trace"]),seconds=row["seconds"])
        return answer

    for q in questions():
        pairs = {arm:[read(q,arm,i,ba.candidate(q,i)) for i in (0,1)] for arm in ARMS}
        require(pairs["ordinary"][0][0]==pairs["target"][0][0],"B intervention altered earlier A")
        for arm,pair in pairs.items():
            responses = {job:read(q,arm,job,prompt(q,pair,job)) for job in READS}
            m = metrics(q,pair,responses)
            scores[arm].append(m)
            if m["field_clean_strict"]:
                examples.setdefault(arm,[]).append(q["id"])
    for arm,groups in cost.items():
        require(groups["candidates"]["interventions"]==(0 if arm=="ordinary" else 9216),"Dispatch budget")
        require(sum(v["calls"] for v in groups.values())==1344,"Unequal counts")
    totals = {arm:{k:sum(t[k] for t in values) for k in values[0]} for arm,values in scores.items()}
    def contrast(rows,key):
        return sa.paired([r["field_"+key] for r in rows],[r["row_"+key] for r in rows]) if rows else None
    primary = {arm:contrast(rows,"clean_strict") for arm,rows in scores.items()}
    secondary = {arm:contrast(rows,"strict") for arm,rows in scores.items()}
    fits = {arm:contrast([r for r in rows if r["fits"]],"strict") for arm,rows in scores.items()}
    routing = {k:sa.paired([r[k] for r in scores["target"]],[r[k] for r in scores["ordinary"]])
               for k in ("opportunity","clean_opportunity","field_clean_strict","field_exact",
                         "row_exact","selective")}
    return dict(totals=totals,contrasts=primary,secondary=secondary,fits=fits,routing=routing,
                cost=cost,field_clean_strict_ids=examples)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input",type=Path,default=ROOT/"results/confirmation.json")
    cli.add_argument("--compare",type=Path)
    cli.add_argument("--historical",action="store_true",help="Review the earlier binding sample")
    cli.add_argument("--arm",choices=ba.ARMS,default="target",help="Arm for --historical")
    args = cli.parse_args()
    measured = historical(arm=args.arm) if args.historical else audit(json.loads(args.input.read_text()))
    if args.compare:
        sa.compare(json.loads(args.compare.read_text()),measured)
    print(json.dumps(measured,indent=2,sort_keys=True))
