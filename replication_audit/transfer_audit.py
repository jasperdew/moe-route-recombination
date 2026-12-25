"""Audit Qwen's 1,152 downstream calls on fixed Granite candidate pairs.

Run python3 replication_audit/transfer_audit.py --compare PRIMARY_REPORT.json
Use --shared for the separate 48-family comparison of public numeric releases.
The matched-operand and valid-line subsets are post hoc descriptions. Only
family outcomes enter the paired tests. No inference or production code runs.
"""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

if __package__:
    from . import confirmation_audit as ca, dense_audit as da, sprint_audit as sa
else:
    import confirmation_audit as ca
    import dense_audit as da
    import sprint_audit as sa

ROOT, sha, require = sa.ROOT, sa.sha, sa.require


def locked(arm='target'):
    ca.locked()
    da.locked()
    label = "transfer" if arm=="target" else "ordinary"
    spec = json.loads((ROOT/f"external_check/lock-{label}.json").read_text())
    files = ("confirmation/lock.json","external_check/lock.json",f"external_check/{label.upper()}.md",
             f"external_check/{label}.py")
    require(spec["calls"]==1152 and spec["grid"]==sha(ca.questions()),"Target sample mismatch")
    require(spec["files"]=={k:sha((ROOT/k).read_bytes()) for k in files}, "Source changed")
    return sha(spec)


def sources(path,arm='target'):
    data = json.loads(path.read_text())
    ca.audit(data)
    db = {(r["q"],r["name"]):tuple(map(int,r["row"]["text"].split())) for r in data["entries"]}
    return {q["id"]:[db[q["id"],f"{arm}-{i}"] for i in range(2)] for q in ca.questions()}


def jobs(pairs):
    return [dict(id=q["id"]+"/"+mode,mode=mode,seed=ca.ba.seed("sample",q["id"],None),force="",
                 prompt=ca.prompt(q,pairs[q["id"]],mode)) for q in ca.questions() for mode in ca.READS]


def audit(data,pairs,arm='target',details=False):
    spec = locked(arm) if arm!='target' else locked()
    grid = jobs(pairs)
    require(len(pairs)==96 and len(grid)==1152 and data["version"]==spec and data["grid"]==sha(grid),
            "Wrong data version, selection, candidates or prompts")
    require(data["plan"]==da.frames()["row.short.fwd"],"Decoder frame mismatch")
    cal = data["calibration"]
    require(len(cal)==8 and {(v[0],v[1]) for v in cal}=={(i,k) for i in range(4) for k in range(2)},
            "Incomplete calibration")
    for _,_,delta,arg1,arg2,d1,d2 in cal:
        require(0<=delta<.1 and arg1==arg2>=0 and 0<=d1==d2<10, "Calibration failed")
    index = {job["id"]:job for job in grid}
    obs, lengths = {},{}
    cost = {k:Counter() for k in ("field","row","edits")}
    for packet in data["batches"]:
        block = packet["batch"]
        require(packet["version"]==spec and packet["sha"]==sha(block), "Bad packet")
        n = len(block["records"])
        require(1<=n<=4 and type(block["prefill"]) is int and block["prefill"]>0 and block["out"]==31
                and 0<block["seconds"]<=block["with_tail"]<math.inf,"Batch metadata")
        modes = set()
        for r in block["records"]:
            idx = r["id"]
            require(idx in index and idx not in obs,"Unknown or repeated row")
            mode,prompt = index[idx]["mode"],index[idx]["prompt"]
            modes.add(mode)
            require(lengths.setdefault(prompt,block["prefill"])==block["prefill"],"Input mismatch")
            require(re.fullmatch("[0-9]{6}",r["digits"]) and r["ended"] is False
                    and r["count"]==0 and r["expression"]==[],"Malformed readout")
            obs[idx] = da.triple(r)
        require(len(modes)==1,"Mixed batch")
        fmt,_,view = mode.split(".")
        group = "edits" if view in ca.EDITS else fmt
        cost[group].update(calls=n,inp=n*block["prefill"],out=n*block["out"],seconds=block["seconds"])
    require(obs.keys()==index.keys(),"Incomplete grid")
    require(all(cost["row"][k]==cost["field"][k] for k in ("calls","inp","out")),"Budget mismatch")
    scores = []
    for q in ca.questions():
        idx = q["id"]
        out = {mode:obs[idx+"/"+mode] for mode in ca.READS}
        scores.append(ca.metrics(q,pairs[idx],out))
    totals = {k:sum(r[k] for r in scores) for k in scores[0]}
    contrasts = {k:sa.paired([r["field_"+k] for r in scores],[r["row_"+k] for r in scores])
                 for k in ("clean_strict","strict","exact")}
    return scores if details else dict(cost=cost,totals=totals,contrasts=contrasts)


def presentation(r,ab):
    """Check both emitted operands and, separately, any explicit continued addition."""
    x,y,t = da.triple(r)
    e = r["expression"]
    matched = sorted([x,y])==sorted(ab)
    parsed = r["ended"] and e!="invalid"
    explicit = parsed and bool(e)
    completed = parsed and (e[1] if explicit else t)==sum(ab)
    valid = explicit and t+e[0]==e[1] and sorted([t,e[0]])==sorted(ab)
    return dict(operand_match=matched,operand_order=(x,y)==ab,cutoff_total=t==sum(ab),
                cutoff_both=matched and t==sum(ab),parsed=parsed,completed_total=completed,
                completed_both=matched and completed,explicit=explicit,explicit_verified=valid,
                explicit_order=explicit and (t,e[0])==ab,
                verified_total=matched and completed and (not explicit or valid),
                continuation_rescue=completed and t!=sum(ab),
                verified_rescue=valid and matched and t!=sum(ab))


def matched_subset(cells):
    """Within the same prompts compare both formats on identical operand pairs or parseability."""
    result = {}
    conditions = {
        "both_parseable":lambda p:p[0]["parsed"] and p[1]["parsed"],
        "both_operands_match":lambda p:p[0]["operand_match"] and p[1]["operand_match"],
        "both_operands_in_order":lambda p:p[0]["operand_order"] and p[1]["operand_order"],
        "both_parseable_and_match":lambda p:all(r["parsed"] and r["operand_match"] for r in p),
        "both_parseable_and_ordered":lambda p:all(r["parsed"] and r["operand_order"] for r in p)}
    for label,valid in conditions.items():
        subset = [p for p in cells if valid(p)]
        result[label] = dict(n=len(subset))
        for j,mode in enumerate(da.FRAMES):
            result[label][mode] = {k:sum(p[j][k] for p in subset)
                                   for k in ("cutoff_total","completed_total","verified_total")}
    return result


def failure_reason(scores,rows,targets):
    """First failed 11-trial continuation criterion. Keep mask nonresponses distinct."""
    if not scores["complete"]:
        return "eight_presentations"
    if not presentation(rows["C"],targets["C"])["completed_both"]:
        return "distractor"
    masks = [rows[k] for k in ("A","B")]
    if not all(r["ended"] and r["expression"]!="invalid" for r in masks):
        return "invalid_mask_response"
    if not scores["continued"]:
        return "mask_recovered_hidden_sum"
    return "all_passed"


def shared():
    """Common templates only. Keep the two models separate and retain all denominators."""
    granite = json.loads((ROOT/"results/sprint-main.json").read_text())
    qwen = json.loads((ROOT/"results/dense.json").read_text())
    sa.audit("main")
    da.audit(qwen,da.sources(ROOT/"results/binding.json"))
    table,_ = sa.design()
    sample = da.selected()
    result = dict(families=len(sample),presentations=len(sample)*8)
    matched = {}
    for name,data in (("granite",granite),("qwen",qwen)):
        index = {r["id"]:r for b in data["batches"] for r in b["batch"]["records"]}
        stats = {m:Counter() for m in da.FRAMES}
        checks = {m:[] for m in da.FRAMES}
        diagnostics = {m:Counter() for m in da.FRAMES}
        cells = []
        for i in sample:
            targets = sa.variants(table[i][1])
            rows = {m:{k:index[f"{i}/{k}/{m}"] for k in targets} for m in da.FRAMES}
            for m in da.FRAMES:
                scores = da.family(targets,rows[m])
                scores["verified_eight"] = int(all(presentation(rows[m][k],ab)["verified_total"]
                                                   for k,ab in targets.items() if k.isnumeric()))
                scores["verified_strict"] = int(scores["continued"] and scores["verified_eight"]
                                                 and presentation(rows[m]["C"],targets["C"])["verified_total"])
                checks[m].append(scores)
                diagnostics[m][failure_reason(scores,rows[m],targets)] += 1
            for cell,ab in targets.items():
                if not cell.isnumeric():
                    continue
                pair = [presentation(rows[m][cell],ab) for m in da.FRAMES]
                cells.append(pair)
                for m,r in zip(da.FRAMES,pair):
                    stats[m].update(r)
        contrasts = {k:sa.paired(*[[r[k] for r in checks[m]] for m in da.FRAMES])
                     for k in ("strict","crossed","continued","complete","verified_eight","verified_strict")}
        matched[name] = cells
        result[name] = dict(stats,paired=contrasts,subsets=matched_subset(cells),diagnostics=diagnostics)
    result["all_four"] = {}
    for subset,key in (("parsed_and_both_operands","operand_match"),("parsed_and_ordered","operand_order")):
        ix = [i for i in range(len(sample)*8) if all(r["parsed"] and r[key]
              for cells in matched.values() for r in cells[i])]
        z = {"n":len(ix)}
        for name,cells in matched.items():
            z[name] = {m:{k:sum(cells[i][j][k] for i in ix) for k in ("cutoff_total","verified_total")}
                       for j,m in enumerate(da.FRAMES)}
        result["all_four"][subset] = z
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input",type=Path,default=ROOT/"results/transfer-dense.json")
    cli.add_argument("--confirmation",type=Path,default=ROOT/"results/confirmation.json")
    cli.add_argument("--compare",type=Path)
    cli.add_argument("--shared",action="store_true",help="Re-score the 48 shared template families")
    args = cli.parse_args()
    measured = shared() if args.shared else audit(json.loads(args.input.read_text()),sources(args.confirmation))
    if args.compare:
        sa.compare(json.loads(args.compare.read_text()),measured)
    print(json.dumps(measured,indent=2,sort_keys=True))
