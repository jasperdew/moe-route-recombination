"""Independent audit of saved two-view routing records. No runtime/model imports.

Run from repository root with python3 replication_audit/divergence_audit.py
Use --compare PATH to verify all fields in a primary scorer JSON report.
The minimum, maximum and positional selectors are post hoc falsification checks.
Hashes establish internal agreement, not authenticity. The raw report lacks
ordinary replay logits and complete model state, so we verify the recorded
dispatch arrays, replay weights, delta timing and prompt hashes only.
"""
import argparse
import json
import math
import random
import re
from collections import Counter

if __package__:
    from .sprint_audit import ROOT, sha, paired, require, compare
else:
    from sprint_audit import ROOT, sha, paired, require, compare

ARMS = ("ordinary","target","sham")
MODES = ("full","reverse","mask0","mask1","none","swap",
         "blind","blind_reverse","blind_mask0","blind_mask1")
COMPARED = ("opportunity","recovered","strict","exact","blind_strict","short_rule_exact")


def seed(stream, item, view):
    return int(sha([271828,stream,item,view])[:8],16)


def questions():
    """Rebuild the balanced carry and presentation-order blocks."""
    rng = random.Random(245877)
    seen = set()
    rows = []
    order = list(range(8))
    for _ in range(8):
        rng.shuffle(order)
        for stratum in order:
            for _ in range(100000):
                left,right = [[rng.randrange(10,27),rng.randrange(10,27),rng.randrange(11,20)]
                              for _ in range(2)]
                carry = [int(u%10+v%10>9) for u,v,_ in (left,right)]
                if 2*carry[0]+carry[1]!=stratum//2:
                    continue
                a,b = sum(left[:2]),sum(right[:2])
                key = tuple(sorted((a,b)))
                if key in seen or key[1]>49 or key[1]-key[0] in (0,3,5):
                    continue
                if a+b+max(left[2],right[2])>99:
                    continue
                visible = set(left+right+[left[0]+left[2],right[0]+right[2]])
                if visible & {a,b,a+b}:
                    continue
                seen.add(key)
                rows.append(dict(id=f"div-{len(rows):02d}",a=left,b=right,reverse=bool(stratum%2)))
                break
            else:
                raise ValueError("Generator exhausted")
    return rows


def locked():
    lock = json.loads((ROOT/"divergence/lock.json").read_text())
    require((lock["n"],lock["calls"],lock["grid"])==(64,2944,sha(questions())), "Task grid")
    files = ("divergence/execution.py","divergence/scoring.py","divergence/study.py",
             "divergence/PROTOCOL.md","divergence/MEASUREMENT.md","sprint/run.py","sprint/design.py",
             "research/quant.py","research/core.py","research/model.py",
             "research/manifest.json","research/requirements.lock")
    require(lock["files"]=={k:sha((ROOT/k).read_bytes()) for k in files}, "Source hash")
    return sha(lock)


def problem(q,view):
    lines = ["Calculate A, B and their sum."]
    for j,key in enumerate(("a","b")):
        u,v,d = q[key]
        body = f"{u} + {v}" if view==j else f"{u+d} + {v} - {d}"
        lines.append(key.upper()+" = "+body)
    return "\n".join(lines)


def evidence(q,pair,mode):
    require(mode in MODES,"Unknown readout")
    blind = mode.startswith("blind")
    instruction = "Use the given estimates below." if blind else "Prefer the short estimates."
    lines = [f"Two estimates per value. {instruction} Give A, B and their sum."]
    flip = bool(q["reverse"]) ^ mode.endswith("reverse")
    for idx in ((1,0) if flip else (0,1)):
        mask = mode=="none" or mode.endswith(f"mask{idx}")
        short_index = 1-idx if mode=="swap" else idx
        fields = []
        for j,k in enumerate("AB"):
            label = "given" if blind else ("short" if j==short_index else "long")
            value = "x_x" if mask else f"{pair[idx][j]:02d}"
            fields.append(f"{k} ({label}) = {value}")
        lines.append(", ".join(fields))
    return "\n".join(lines)


def dispatch(trace):
    require(len(trace)==48, "Two intervention positions across 24 layers required")
    changed = 0
    for local,actual in trace:
        for ids in (local,actual):
            require(len(ids)==len(set(ids))==8 and all(type(i) is int and 0<=i<=31 for i in ids),
                    "Malformed expert IDs")
        require(local[:5]==actual[:5], "Retained experts changed")
        changed += set(local)!=set(actual)
    return changed


def check_replay(items):
    require(len(items)==4 and {(r["arm"],r["i"]) for r in items}==
            {(arm,i) for arm in ("target","sham") for i in range(2)}, "Incomplete replay")
    for r in items:
        require(dispatch(r["trace"])==r["changed"]>0, "Replay dispatch count")
        require(len(r["weights"])==48,"Replay weights missing")
        for group in r["weights"]:
            require(len(group)==8 and all(0<=v<=1 for v in group)
                    and abs(math.fsum(group)-1)<1e-5,"Invalid mixture")
        # Forward calls correspond to two cues and two digits each for A, B and total.
        first = 0 if r["arm"]=="sham" else (2 if r["i"]==1 else 4)
        delta = r["max_deltas"]
        require(len(delta)==8 and all(0<=x<math.inf for x in delta) and
                not any(delta[:first]) and max(delta)>0,"Impossible replay timing or zero effect")


def check_item(item,version,q,arm,job,prompt):
    r = item["row"]
    require((item["q"],item["name"],item["version"],item["sha"])==
            (q["id"],f"{arm}-{job}",version,sha(r)), "Record identity or checksum")
    require(r["prompt"]==sha(prompt.encode()),"Prompt mismatch "+item["q"]+" "+item["name"])
    view = job if type(job) is int else None
    stim = []
    if view is not None and arm!="ordinary":
        stim = ["cue" if arm=="sham" else "BA"[view]]
    route = seed("dispatch",q["id"],view) if stim else None
    require((r["stim"],r["seed"],r["route"])==(stim,seed("sample",q["id"],view),route),
            "Intervention or seed mismatch")
    require((r["inp"],r["out"])==((78,28) if view is None else (55,48)), "Token counts")
    require(0<r["seconds"]<math.inf, "Timing")
    if stim:
        require(dispatch(r["trace"])==r["changed"], "Dispatch count")
    else:
        require(r["trace"]==[] and r["changed"]==0, "Unexpected dispatch trace")
    require(re.fullmatch(r"[0-9]{2} [0-9]{2} [0-9]{2}",r["text"]), "Digit grammar")
    return tuple(map(int,r["text"].split()))


def score(ab,pair,answers):
    require(set(answers)==set(MODES) and len(pair)==2, "Incomplete evidence")
    a,b = ab
    total = a+b
    truth = (a,b,total)
    cols = list(zip(*pair))
    exact_part = [pred[:2]==ab for pred in pair]
    coverage = a in cols[0] and b in cols[1]
    distributed = coverage and not any(exact_part)
    wrong = total not in cols[2]
    leaked = total in cols[0]+cols[1]
    opportunity = wrong and distributed and not leaked
    short = (pair[0][0],pair[1][1])
    long = (pair[1][0],pair[0][1])
    s,t,z = answers["full"]
    exact = (s,t,z)==truth
    def rigorous(blind):
        prefix = "blind_" if blind else ""
        return (opportunity and answers["blind" if blind else "full"]==truth
                and answers[prefix+"reverse"]==truth
                and all(answers[prefix+mask][-1]!=total for mask in ("mask0","mask1")))
    stats = dict(www=wrong,coverage=coverage,individual=any(exact_part),separate=distributed,
                 leak=leaked,opportunity=opportunity,recovered=opportunity and exact,
                 strict=rigorous(False),blind_strict=rigorous(True),
                 blind_recovered=opportunity and answers["blind"]==truth,
                 exact=exact,total_correct=z==total,cancellation=z==s+t==total and not exact,
                 consistent=z==s+t,short_rule_exact=short==ab,short_rule_recovered=opportunity and short==ab,
                 complete_candidate=truth in pair,follows_short=(s,t)==short,
                 follows_swap=answers["swap"]==(*long,sum(long)),from_sources=s in cols[0] and t in cols[1],
                 short_hits=sum(x==y for x,y in zip(short,ab)),long_hits=sum(x==y for x,y in zip(long,ab)),
                 novel_selection=opportunity and exact and short!=ab,
                 both_masked_correct=answers["none"][-1]==total,either_total=not wrong)
    stats.update({mode+"_exact":ans==truth for mode,ans in answers.items()})
    low = tuple(min(v) for v in cols[:2])
    high = tuple(max(v) for v in cols[:2])
    stats.update(min_rule=low==ab,max_rule=high==ab,long_rule=long==ab,
                 blind_strict_min=stats["blind_strict"] and low==ab,
                 blind_recovered_min=stats["blind_recovered"] and low==ab,
                 blind_strict_short=stats["blind_strict"] and short==ab,
                 blind_min_prediction=answers["blind"]==(*low,sum(low)),
                 blind_opportunity_min=opportunity and low==ab)
    return stats


def audit(data):
    version = locked()
    require(data["version"]==version and len(data["entries"])==2944, "Version or size")
    check_replay(data["replay"])
    index = {(entry["q"],entry["name"]):entry for entry in data["entries"]}
    require(len(index)==2944,"Duplicate observation")
    arms = (*ARMS,"planted")
    cost = {k:Counter() for k in (*arms,"diagnostics")}
    rows = {k:[] for k in arms}
    examples = {}
    diagnostics = Counter()
    seen = {}

    def read(q,arm,job,prompt):
        key = (q["id"],f"{arm}-{job}")
        require(key in index,"Missing "+str(key))
        item = index[key]
        pred = check_item(item,version,q,arm,job,prompt)
        r = item["row"]
        group = arm if arm=="planted" or job in (0,1,"full") else "diagnostics"
        cost[group].update(calls=1,interventions=len(r["trace"]),changed=r["changed"],
                           inp=r["inp"],out=r["out"],seconds=r["seconds"])
        if type(job) is str:
            identity = (r["prompt"],r["seed"])
            if identity in seen:
                diagnostics["repeated_prompt_seed"] += 1
                require(pred==seen[identity],"Identical synthesis inputs disagree")
            seen[identity] = pred
        return pred

    for q in questions():
        a,b = (sum(q[k][:2]) for k in ("a","b"))
        pairs = {arm:[read(q,arm,i,problem(q,i)) for i in range(2)] for arm in ARMS}
        pairs["planted"] = [(a,b+5,a+b+5),(a+3,b,a+b+3)]
        orig,routed = pairs["ordinary"],pairs["target"]
        require(orig[0][0]==routed[0][0], "Later B intervention altered earlier A prediction")
        for i,correct in enumerate((b,a)):
            before,after = orig[i][1-i],routed[i][1-i]
            diagnostics["long_changed"] += before!=after
            diagnostics["long_fixed"] += before!=correct==after
            diagnostics["long_lost"] += before==correct!=after
        diagnostics["downstream_short_changed"] += orig[1][1]!=routed[1][1]
        examples[q["id"]] = {}
        for arm,pair in pairs.items():
            responses = {mode:read(q,arm,mode,evidence(q,pair,mode)) for mode in MODES}
            result = score((a,b),pair,responses)
            rows[arm].append(result)
            examples[q["id"]][arm] = {k:result[k] for k in (*COMPARED,"blind_recovered")}

    require(sum(c["calls"] for c in cost.values())==2944, "Budget accounting")
    for arm in ARMS:
        c = cost[arm]
        require((c["calls"],c["inp"],c["out"])==(192,12032,7936), "Unequal primary budget")
        require(c["interventions"]==(0 if arm=="ordinary" else 6144), "Dispatch budget")
    stats = {}
    for arm,values in rows.items():
        total = {k:sum(r[k] for r in values) for k in values[0]}
        opp = total["opportunity"]
        stats[arm] = dict(total,n=len(values),conditional=total["recovered"]/opp if opp else None)
    tests = {}
    for key in COMPARED:
        tests[key] = {arm:paired([r[key] for r in rows["target"]],[r[key] for r in rows[arm]])
                      for arm in ("ordinary","sham")}
    for ordinary,target in zip(rows["ordinary"],rows["target"]):
        if target["recovered"] and not ordinary["recovered"]:
            diagnostics["recovery_wins_already_exact_ordinary"] += ordinary["exact"]
            diagnostics["recovery_wins_new_opportunity"] += not ordinary["opportunity"]
    return dict(stats=stats,cost=cost,contrasts=tests,examples=examples,post_hoc=diagnostics)


if __name__=="__main__":
    from pathlib import Path
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input",type=Path,default=ROOT/"results/divergence.json")
    cli.add_argument("--compare",type=Path,help="Primary scorer JSON report")
    args = cli.parse_args()
    measured = audit(json.loads(args.input.read_text()))
    if args.compare:
        compare(json.loads(args.compare.read_text()),measured)
    print(json.dumps(measured,indent=2,sort_keys=True))
