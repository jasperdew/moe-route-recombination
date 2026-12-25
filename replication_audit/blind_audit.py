"""Reconstruct three blinded source tasks with Python's standard library.

No model calls, tokenizer, or imports from the experiment under review.
The generator is checked a second time by parsing the rendered task and
exhaustively testing digit assignments against its printed constraints.
"""
import argparse
import copy
import itertools
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from .divergence_audit import dispatch
    from .sprint_audit import ROOT, sha, require, paired, compare
else:
    from divergence_audit import dispatch
    from sprint_audit import ROOT, sha, require, paired, compare

HEADS = {
    "logic":"For A and B, find the only digit common to the two lists.",
    "plan":"For A and B, choose the smallest available slot number strictly above the cutoff.",
    "docs":"Use both records. Find the room for each client A and B via their desk.",
}
DIGITS = tuple(range(1,10))


def seed(*parts):
    return int(sha([876529,*parts])[:8],16)


def domain(q):
    return q["kind"]


def questions():
    rows = []
    for kind in HEADS:
        for i in range(128):
            idx = f"test-{kind}-{i:03d}"
            rng = random.Random(seed(idx))
            parts = []
            for _ in "AB":
                perm = rng.sample(DIGITS,9)
                if kind=="logic":
                    s,t = perm[:4],[perm[0],*perm[4:7]]
                    rng.shuffle(s)
                    rng.shuffle(t)
                elif kind=="docs":
                    s,t = rng.sample(list("KLMN"),4),perm[:4]
                else:
                    while True:
                        s,t = rng.sample(DIGITS,5),rng.randrange(1,7)
                        if 1<=sum(v<=t for v in s)<=3:
                            break
                parts.append([s,t])
            rows.append(dict(id=idx,kind=kind,data=parts,order=rng.sample([0,1,2],3)))
    random.Random(seed("layout","test")).shuffle(rows)
    return rows


def unique(solutions):
    choices = list(solutions)
    require(len(choices)==1,"Expected exactly one solution")
    return choices[0]


def expected(q):
    gold = []
    for s,t in q["data"]:
        if domain(q)=="logic":
            gold.append(unique(set(s).intersection(t)))
        elif domain(q)=="plan":
            gold.append(min(v for v in s if v>t))
        else:
            gold.append(dict(zip("KLMN",t))[s[0]])
    return "".join(map(str,gold))


def edit(q,j):
    alt = copy.deepcopy(q)
    s,t = alt["data"][j]
    if domain(q)=="logic":
        t[t.index(int(expected(q)[j]))] = next(v for v in s if v not in t)
    elif domain(q)=="plan":
        alt["data"][j][1] = int(expected(q)[j])
    else:
        s[:2] = s[1::-1]
    return alt


def problem(q,view=0):
    kind = domain(q)
    lines = []
    if kind=="docs":
        owners,rooms = [],[]
        for person,keys,(s,t) in zip("AB",("KLMN","PQRS"),q["data"]):
            desk = keys["KLMN".index(s[0])]
            owners.append(f"{person} desk {desk}")
            rooms.extend(f"{k}={v}" for k,v in zip(keys,t))
        if view==1:
            owners.reverse()
            rooms.reverse()
        lines = ["Registry: "+", ".join(owners),"Desk to room: "+", ".join(rooms)]
        if view==2:
            lines.reverse()
    else:
        for person,(s,t) in zip("AB",q["data"]):
            src = ", ".join(map(str,s))
            parts = [src,", ".join(map(str,t))] if kind=="logic" else ["slots "+src,"cutoff "+str(t)]
            lines.append(person+": "+" / ".join(parts[::-1] if view==2 else parts))
        if view==1:
            lines.reverse()
    return "\n".join([HEADS[kind],*lines])


def read_problem(text):
    """Solve only what a reader sees, including reversed lists and registries."""
    title,first,second = text.splitlines()
    kind = unique(k for k,v in HEADS.items() if v==title)
    constraints = {}
    if kind=="docs":
        rows = dict(s.split(": ") for s in (first,second))
        links = [s.split(" desk ") for s in rows["Registry"].split(", ")]
        directory = [s.split("=") for s in rows["Desk to room"].split(", ")]
        require(len(directory)==8 and set(k for k,v in directory)==set("KLMNPQRS"),"Desk conflict")
        require(len(links)==2 and {p for p,k in links}==set("AB"),"Registry conflict")
        for person,desk in links:
            constraints[person] = {int(room) for k,room in directory if k==desk}
    else:
        for line in (first,second):
            who,contents = line.split(": ")
            parts = contents.split(" / ")
            require(len(parts)==2 and who not in constraints,"Missing or repeated problem part")
            if kind=="logic":
                lists = [list(map(int,p.split(", "))) for p in parts]
                require(all(len(s)==len(set(s))==4 for s in lists),"Non-distinct digits")
                constraints[who] = {d for d in DIGITS if all(d in s for s in lists)}
            else:
                fields = dict(p.split(" ",1) for p in parts)
                slots = list(map(int,fields["slots"].split(", ")))
                t = int(fields["cutoff"])
                require(len(slots)==len(set(slots))==5 and t in DIGITS,"Invalid timetable")
                constraints[who] = {d for d in slots if d>t and not any(t<x<d for x in slots)}
    require(set(constraints)==set("AB"),"Missing client")
    return unique(f"{a}{b}" for a,b in itertools.product(DIGITS,repeat=2)
                  if a in constraints["A"] and b in constraints["B"])


def solve(q):
    return read_problem(problem(q))


def synthesis(q,pool,mode="forward"):
    order = q["order"][::-1] if mode=="reverse" else q["order"]
    lines = [problem(q),"Unverified guesses (0 means missing):"]
    for j,key in enumerate("AB"):
        col = 1-j if mode=="swap" else j
        values = ["0" if mode in ("fresh",f"mask{i}") else pool[i][col] for i in order]
        lines.append(key+": "+", ".join(values))
    return "\n".join([*lines,"Check the problem yourself. Give A and B."])


def design_report():
    qs = questions()
    all_views = set()
    totals = {k:Counter() for k in HEADS}
    hist = {k:Counter() for k in HEADS}
    for q in qs:
        kind = domain(q)
        truth = expected(q)
        stats = totals[kind]
        stats["n"] += 1
        stats["equal_digits"] += truth[0]==truth[1]
        hist[kind][truth]+=1
        require(set(q["order"])=={0,1,2},"Not a permutation")
        for view in range(3):
            text = problem(q,view)
            require(read_problem(text)==truth,"Rendered truth differs")
            require(text not in all_views,"Repeated prompt")
            all_views.add(text)
            require(not re.search(r"[0-9]{2}|\b(short|long|trusted|reliable|correct|prefer)\b",text,re.I),
                    "Consequential hint or printed pair")
        for j in (0,1):
            alt = edit(q,j)
            alt_truth = solve(alt)
            require(alt_truth==expected(alt) and alt_truth[j]!=truth[j] and alt_truth[1-j]==truth[1-j],
                    "Invalid task intervention")
            stats["unique_edits"] += 1
    for kind,c in hist.items():
        totals[kind].update(distinct_answers=len(c),modal_count=max(c.values()))
    return dict(n=len(qs),grid=sha(qs),distinct_views=len(all_views),domains=totals)


CANDIDATES = ["o0","o1","o2","r1","r2","s1","s2","p1","p2"]
READERS = list("ORSPFXVU")
EXTRA = ["M0","M1","M2","C0","C1"]


def pools(d):
    return {k:[d["o0"],d[k.lower()+"1"],d[k.lower()+"2"]] for k in "ORSP"}


def render(q,key,groups):
    if key in CANDIDATES or key=="U":
        return problem(q,int(key[1]) if key.startswith("p") else 0)+"\nGive A and B."
    if key in groups:
        return synthesis(q,groups[key])
    if key in ("C0","C1"):
        return synthesis(edit(q,int(key[-1])),groups["R"])
    mode = {"F":"fresh","X":"swap","V":"reverse","M0":"mask0","M1":"mask1","M2":"mask2"}[key]
    return synthesis(q,groups["R"],mode)


def opportunity(g,pool):
    return g not in pool and g[0] in {v[0] for v in pool} and g[1] in {v[1] for v in pool}


def vote(pool):
    return "".join(max(col,key=col.count) for col in zip(*pool))


def measure(q,d):
    gold = expected(q)
    groups = pools(d)
    source = groups["R"]
    eligible = opportunity(gold,source)
    require(set(d)==set(CANDIDATES+READERS+(EXTRA if eligible else [])),"Unexpected opportunity selection")
    z = {k:d[k]==gold for k in READERS}
    for arm,raw in groups.items():
        pool = [raw[i] for i in q["order"]]
        nearest = min(pool,key=lambda p:sum(p[i]!=d[arm][i] for i in (0,1)))
        z.update({arm+"_wrong":gold not in pool,arm+"_oracle":gold in pool,
                  arm+"_opportunity":opportunity(gold,pool),arm+"_vote":vote(pool)==gold,
                  arm+"_choose":nearest==gold,arm+"_four":vote(pool+[d["U"]])==gold,
                  arm+"_repeat":len(set(pool))!=3})
    z.update(source_diagnostics(q,source,d))
    return z


def source_diagnostics(q,source,d):
    gold = expected(q)
    eligible = opportunity(gold,source)
    groups = {"R":source}
    z = {k:d[k]==gold for k in ("R","V","F","U","X")}
    z["R_wrong"] = gold not in source
    owners = [{i for i,row in enumerate(source) if row[j]==gold[j]} for j in (0,1)]
    recovered = eligible and z["R"]
    stable = recovered and z["V"]
    broken = {i for i in range(3) if eligible and d[f"M{i}"]!=gold}
    dependent = stable and all(bool(ix&broken) for ix in owners)
    single = dependent and all(len(ix)==1 for ix in owners)
    edits = dependent and all(d[f"C{j}"]==expected(edit(q,j)) for j in range(2))
    strong = edits and not any(z[k] for k in "FUX")
    swapped = render(q,"X",groups)!=render(q,"R",groups)
    reversed_input = render(q,"V",groups)!=render(q,"R",groups)
    z.update(recovered=recovered,reversed=stable,dependent=dependent,unique=single,
             edited=edits,strong=strong,specific=strong and single and len(broken)==2 and swapped and reversed_input,
             reverse_changed=reversed_input,swap_changed=swapped,
             swap_distinguishable=swapped and gold[0]!=gold[1],
             swap_exact_distinguishable=swapped and gold[0]!=gold[1] and z["X"],
             reverse_correct_changed=reversed_input and z["V"],
             strong_change_both=strong and swapped and reversed_input,
             corrected_without_coverage=z["R"] and z["R_wrong"] and not eligible)
    return {k:v for k,v in z.items() if k not in ("R","V","F","U","X","R_wrong")}


def summarize(qs,values):
    require(len(qs)==len(values)==384,"Sample count")
    def contrast(x,y,rows=values):
        return paired([r[x] for r in rows],[r[y] for r in rows]) if rows else None
    def totals(rows):
        return {k:sum(r[k] for r in rows) for k in rows[0]}
    effects = {k:contrast("R",k) for k in ("F","U","X","O","P","S","R_vote","R_four","R_choose","V")}
    effects["coverage"] = contrast("R_opportunity","O_opportunity")
    effects["conditional"] = contrast("R","F",[r for r in values if r["R_wrong"]])
    effects["both_wrong"] = contrast("R","O",[r for r in values if r["R_wrong"] and r["O_wrong"]])
    parts = {}
    for kind in HEADS:
        rows = [r for q,r in zip(qs,values) if domain(q)==kind]
        parts[kind] = dict(totals(rows),contrast=contrast("R","F",rows))
    return dict(n=len(qs),totals=totals(values),effects=effects,domains=parts,
                examples=[q["id"] for q,r in zip(qs,values) if r["dependent"]])


def locked():
    spec = json.loads((ROOT/"blind/lock.json").read_text())
    files = ("blind/PROTOCOL.md","blind/design.py","blind/scoring.py","blind/granite.py",
             "sprint/run.py","sprint/measure.py","sprint/analysis.py","sprint/design.py",
             "research/model.py","research/core.py","research/quant.py","research/manifest.json",
             "research/requirements.lock","divergence/execution.py")
    require((spec["n"],spec["grid"])==(384,sha(questions())),"Granite grid changed")
    require(spec["files"]=={k:sha((ROOT/k).read_bytes()) for k in files}, "Granite source changed")
    return sha(spec)


def replay(items):
    expected_ids = {(f"fixture-{kind}-000",key) for kind in HEADS for key in ("r1","s1")}
    require(len(items)==6 and {(r["id"],r["k"]) for r in items}==expected_ids,"Incomplete replay")
    for record in items:
        require(dispatch(record["trace"])>0,"No membership difference")
        delta = record["deltas"]
        require(len(delta)==4 and all(0<=v<math.inf for v in delta) and max(delta)>0,"Invalid logit deltas")
        require(record["k"]!="r1" or delta[:2]==[0,0],"Changed before first digit intervention")
        require(len(record["weights"])==48,"Replay weights missing")
        for w in record["weights"]:
            require(len(w)==8 and all(0<=v<=1 for v in w) and abs(math.fsum(w)-1)<1e-5,
                    "Invalid mixture")


def granite_rows(qs,rows):
    """Fixed lengths from the pinned Granite vocabulary including its conversation wrapper."""
    require(len(qs)==len(rows)>0,"Incomplete study")
    cost = defaultdict(Counter)
    scores = []
    for q,r in zip(qs,rows):
        require(r["id"]==q["id"],"Problem order changed")
        calls = r["calls"]
        d = {k:v["pred"] for k,v in calls.items()}
        require(set(CANDIDATES+READERS)<=set(d) and all(re.fullmatch("[1-9]{2}",v) for v in d.values()),
                "Missing call or invalid digit")
        score = measure(q,d)
        scores.append(score)
        groups = pools(d)
        base = {"logic":96,"plan":89,"docs":95}[q["kind"]]
        for k,rec in calls.items():
            i = int(k[1]) if k in CANDIDATES else 3
            active = k in ("r1","r2","s1","s2")
            raw = base if k=="U" or i<3 else base+37
            require(rec["prompt"]==sha(render(q,k,groups).encode()),"Unexpected input "+q["id"]+"/"+k)
            require((rec["raw"],rec["inp"],rec["out"])==(raw,base if i<3 else base+37,12),"Token budget")
            require((rec["seed"],rec["route"])==(seed("sample",q["id"],i),
                    seed("dispatch",q["id"],i) if active else None),"Seed or route mismatch")
            require(0<rec["seconds"]<math.inf and len(rec["prob"])==2 and all(0<=v<=1 for v in rec["prob"]),
                    "Timing or probability")
            if active:
                require(dispatch(rec["trace"])==rec["changed"],"False dispatch count")
            else:
                require(rec["changed"]==0 and rec["trace"]==[],"Unexpected routing")
            cost[k].update(calls=1,inp=rec["inp"],out=rec["out"],seconds=rec["seconds"],
                           changed=rec["changed"],dispatch=len(rec["trace"]),raw=raw)
        # Algorithmically identical prompt, seed and ordinary routing must replicate.
        matched = {}
        for k in set(d)-set(CANDIDATES):
            require(matched.setdefault(calls[k]["prompt"],d[k])==d[k],"Inconsistent repeat")
    return scores,cost


def holm(effects):
    """Family of two planned secondary tests. Do not mix in the single primary."""
    tests = ("conditional","O")
    valid = [k for k in tests if effects[k] is not None]
    result = dict.fromkeys(tests)
    adjusted = 0.
    for i,k in enumerate(sorted(valid,key=lambda k:effects[k]["p"])):
        adjusted = max(adjusted,min(1.,(2-i)*effects[k]["p"]))
        result[k] = adjusted
    return result


def charges(cost):
    out = {}
    for key in READERS:
        source = key.lower() if key in "ORSP" else "r"
        positions = ["o0",source+"1",source+"2",key]
        out[key] = {k:sum(cost[p][k] for p in positions) for k in ("calls","inp","out","seconds")}
    require(len({(v["calls"],v["inp"],v["out"]) for v in out.values()})==1,"Unmatched costs")
    return out


def granite(data):
    require(data["version"]==locked(),"Unknown Granite version")
    replay(data["replay"])
    qs = questions()
    scores,cost = granite_rows(qs,data["rows"])
    result = summarize(qs,scores)
    result.update(cost=cost,charged=charges(cost),holm_secondary=holm(result["effects"]),
                  design=design_report())
    return result



def transfer_groups(model,primary,local):
    def group(records,letter):
        return [records["o0"],records[letter+"1"],records[letter+"2"]]
    result = {"R":group(primary,"r"),"O":group(primary,"o"),"N":group(local,"o")}
    if model=="minimind":
        result["T"] = group(local,"r")
    return result


def transfer_reads(q,groups):
    g = expected(q)
    names = {"F","U"}
    for family,pool in groups.items():
        names.update((family,family+"V",family+"X"))
        if opportunity(g,pool):
            names.update(family+k for k in EXTRA)
    return names


def transfer_text(q,k,groups):
    if k in ("F","U","o0","o1","o2","r1","r2"):
        return render(q,k,{"R":groups["R"]})
    return render(q,k[1:] or "R",{"R":groups[k[0]]})


def mini_dispatch(trace,pos_a,pos_b):
    require(len(trace)==16 and [step[0] for step in trace]==[pos_a,pos_b]*8,"Wrong dispatch positions")
    changed = 0
    for _,local,actual in trace:
        for ids in (local,actual):
            require(len(ids)==2 and len(set(ids))==2 and all(type(i) is int and 0<=i<4 for i in ids),
                    "Invalid MiniMind expert IDs")
        require(local[0]==actual[0],"Leading expert changed")
        changed += local[1]!=actual[1]
    return changed


def transfer_metrics(q,groups,d):
    require(set(d)-set(CANDIDATES)==transfer_reads(q,groups),"Wrong diagnostic selection")
    gold = expected(q)
    z = {k:d[k]==gold for k in "FU"}
    for family,source in groups.items():
        aligned = {k:d[family+k] for k in ["V","X",*EXTRA] if family+k in d}
        aligned.update(R=d[family],F=d["F"],U=d["U"])
        shown = [source[i] for i in q["order"]]
        nearest = min(shown,key=lambda p:sum(p[i]!=d[family][i] for i in range(2)))
        flags = source_diagnostics(q,source,aligned)
        flags.update(vote=vote(shown)==gold,four=vote(shown+[d["U"]])==gold,
                     choose=nearest==gold,wrong=gold not in source,opportunity=opportunity(gold,source),
                     reverse=aligned["V"]==gold,swap=aligned["X"]==gold)
        z[family] = d[family]==gold
        z.update({family+"_"+k:v for k,v in flags.items()})
    return z


def transfer_summary(model,qs,values):
    require(len(qs)==len(values)==384,"Sample count")
    def contrast(x,y,rows=values):
        return paired([r[x] for r in rows],[r[y] for r in rows]) if rows else None
    def totals(rows):
        return {k:sum(r[k] for r in rows) for k in rows[0]}
    effects = {"R-O":contrast("R","O")}
    arms = ["R","O","N"]
    if model=="minimind":
        effects["T-N"] = contrast("T","N")
        arms.append("T")
    for a in arms:
        for b in ("F","U",a+"_vote",a+"_four",a+"_choose"):
            effects[a+"-"+b] = contrast(a,b)
        effects[a+"-conditional"] = contrast(a,"F",[r for r in values if r[a+"_wrong"]])
    domains = {k:totals([r for q,r in zip(qs,values) if q["kind"]==k]) for k in HEADS}
    return dict(n=len(qs),totals=totals(values),effects=effects,domains=domains)


def transfer_lock():
    d = json.loads((ROOT/"blind/transfer-lock.json").read_text())
    files = ("blind/transfer.py","blind/minimind.py","blind/readers.py","blind/TRANSFER.md",
             "external_check/weights.py")
    require(d["base"]==locked() and d["files"]=={k:sha((ROOT/k).read_bytes()) for k in files},
            "Transfer source or base study changed")
    return sha(d)


def transfer_rows(model,qs,rows,src,frame):
    require(len(qs)==len(rows)>0 and model in ("minimind","qwen"),"Transfer sample size or model")
    mini = model=="minimind"
    candidates = CANDIDATES[:5 if mini else 3]
    h,t = frame
    values = []
    cost = defaultdict(Counter)
    for q,r in zip(qs,rows):
        require(r["id"]==q["id"],"Problem order changed")
        calls = r["calls"]
        d = {k:v["pred"] for k,v in calls.items()}
        require(set(candidates)<=set(d) and all(re.fullmatch("[1-9]{2}",v) for v in d.values()),
                "Missing candidate or invalid digit")
        groups = transfer_groups(model,src[q["id"]],d)
        require(set(d)==set(candidates)|transfer_reads(q,groups),"Missing or extra readout")
        base = ({"logic":84,"plan":98,"docs":109} if mini else
                {"logic":101,"plan":94,"docs":97})[domain(q)]
        full = base+(37 if mini else 35)
        for k,rec in calls.items():
            i = int(k[1]) if k in candidates else 3
            active = k in ("r1","r2")
            raw = base if k=="U" or i<3 else full
            require(rec["prompt"]==sha(transfer_text(q,k,groups).encode()),"Unexpected input "+q["id"]+"/"+k)
            require((rec["raw"],rec["inp"],rec["out"])==(raw,base if i<3 else full,h+t+2),"Token budget")
            require((rec["seed"],rec["route"])==(seed("sample",q["id"],i),
                    seed("dispatch",q["id"],i) if active else None),"Seed or route mismatch")
            require(0<rec["seconds"]<math.inf and len(rec["prob"])==2 and all(0<=v<=1 for v in rec["prob"]),
                    "Timing or probability")
            if active:
                changed = mini_dispatch(rec["trace"],rec["inp"]+h-1,rec["inp"]+h+t)
            else:
                require(rec["trace"]==[],"Unexpected routing")
                changed = 0
            cost[k].update(calls=1,inp=rec["inp"],out=rec["out"],seconds=rec["seconds"],
                           changed=changed,dispatch=len(rec["trace"]),raw=raw)
        values.append(transfer_metrics(q,groups,d))
    return values,cost


def transfer_calibration(model,cal):
    require(len(cal["copy"])==24 and all(re.fullmatch("[1-9]{2}",v) for v in cal["copy"])
            and 0<=cal["delta"]<.1,"Invalid copy test or batching calibration")
    copies = random.Random(16093).sample([f"{a}{b}" for a,b in itertools.product(DIGITS,repeat=2)],24)
    if model=="qwen":
        require(cal["frame"]==[5,4] and 0<=cal["cache_delta"]<.1,"Qwen cache or frame")
    else:
        require(cal["frame"]==[8,4] and cal["replay"] and 0<cal["logit_change"]<math.inf,"MoE replay")
        probe = cal["dispatch"]
        require(probe["revision"]=="72268267a8f778df4c8caf2947df5e2d6a499938"
                and probe["tokens"]==28 and probe["top_k"]==2 and probe["shared"]==1
                and probe["dispatch_matches"] and len(probe["layers"])==8,"MiniMind calibration")
        for i,layer in enumerate(probe["layers"]):
            counts,ids = layer["counts"],layer["last_experts"]
            require(layer["dispatch_matches"] and layer["layer"]==f"model.layers.{i}.mlp."
                    and len(counts)==4 and all(type(n) is int and 0<=n<=28 for n in counts)
                    and sum(counts)==56 and len(ids)==len(set(ids))==2
                    and all(0<=v<4 and counts[v]>0 for v in ids),"Invalid dispatch census")
        traces = cal["traces"]
        require(len(traces)==4 and all(len(row)==8 for row in traces),"Replay coverage")
        changed = 0
        for trace in traces:
            for pos,local,actual in trace:
                require(pos==55 and local[0]==actual[0] and all(len(v)==len(set(v))==2
                        and set(v)<=set(range(4)) for v in (local,actual)),"Replay expert IDs")
                changed += local!=actual
        require(changed==cal["changed"]>0,"Calibration change count")
    return sum(a==b for a,b in zip(copies,cal["copy"]))



def transfer_charges(model,local,upstream):
    """Charge the same source calls to each readout within an arm, including F and U."""
    out = {}
    for family in ("RONT" if model=="minimind" else "RON"):
        origin = upstream if family in "RO" else local
        mode = "r" if family in "RT" else "o"
        candidates = [origin[k] for k in ("o0",mode+"1",mode+"2")]
        contrasts = {}
        for arm in (family,"F","U"):
            contrasts[arm] = {k:sum(r[k] for r in candidates+[local[arm]])
                              for k in ("calls","inp","out","seconds")}
        require(len({(v["calls"],v["inp"],v["out"]) for v in contrasts.values()})==1,
                "Transfer budget mismatch")
        out[family] = contrasts
    return out

def transfer(model,data,upstream):
    require(data["model"]==model and data["version"]==transfer_lock(),"Transfer lock")
    upstream_cost = granite(upstream)['cost']
    source = {r["id"]:{k:r["calls"][k]["pred"] for k in CANDIDATES[:5]} for r in upstream["rows"]}
    require(sha(source)==data["source"],"Incorrect upstream candidates")
    ncopy = transfer_calibration(model,data["calibration"])
    qs = questions()
    values,cost = transfer_rows(model,qs,data["rows"],source,data["calibration"]["frame"])
    result = transfer_summary(model,qs,values)
    result.update(copy=ncopy,qualified=ncopy>=18,cost=cost,charged=transfer_charges(model,cost,upstream_cost))
    return result

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model",nargs="?",default="granite",choices=("granite","minimind","qwen"))
    cli.add_argument("--granite",type=Path,default=ROOT/"results/blind-granite.json",
                     help="Upstream Granite release for a downstream comparison")
    cli.add_argument("--input",type=Path)
    cli.add_argument("--compare",type=Path,help="Primary scorer JSON report")
    cli.add_argument("--design",action="store_true",help="Verify all task views and interventions only")
    args = cli.parse_args()
    if args.design:
        measured = design_report()
    else:
        source = args.input or ROOT/f"results/blind-{args.model}.json"
        data = json.loads(source.read_text())
        measured = (granite(data) if args.model=="granite" else
                    transfer(args.model,data,json.loads(args.granite.read_text())))
    if args.compare:
        compare(json.loads(args.compare.read_text()),measured)
    print(json.dumps(measured,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
