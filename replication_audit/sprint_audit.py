"""Offline verifier for three fixed arithmetic studies. No inference dependencies."""
import argparse
import hashlib
import json
import math
import random
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

if __package__:
    from .audit import BASE, inventory_answers
else:
    from audit import BASE, inventory_answers

ROOT = Path(__file__).resolve().parents[1]
KEY = 186003
INSTRUCTIONS = (
    "Add A and B. Ignore C. Show both values and their sum.",
    "Find the sum of A and B. You may show the two values. Disregard C.",
    "Compute A plus B. Include the two numbers and the total. Do not use C.",
)
FORMATS = {"dev": ("fields", "eq", "pipe", "word"), "main": ("eq","fields")}
SIGNS = ("eq","minus","pipe","word")
SAMPLE = {"dev": range(24), "main": range(24,216), "sign": range(96)}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(obj):
    raw = obj if isinstance(obj, bytes) else json.dumps(obj,sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()


def draw(tag, idx):
    return int(sha([271828,tag,idx])[:8],16)


def unordered(a,b):
    return (min(a,b),max(a,b))


def previous():
    prior = json.loads((ROOT / "results/crossed.json").read_text())
    forbidden = {unordered(*map(int,c["text"].split()[:2]))
                 for item in prior["records"] for c in item["calls"].values()}
    original = BASE + [(21+2*i,54-i) for i in range(12)]
    return forbidden | {unordered(a+x,b+y) for a,b in original for x in (0,3) for y in (0,5)}


@lru_cache(None)
def design():
    rng = random.Random(KEY)
    excluded = previous()
    table = []
    for count in (24,192):
        cells = [(style, carry, desc) for _ in range(count//12)
                 for desc in range(2) for carry in range(2) for style in range(3)]
        rng.shuffle(cells)
        for style, carry, desc in cells:
            for _ in range(300000):
                a,b,x,y = rng.sample(range(10,89),4)
                if (a>b)!=desc or (a%10+b%10>9)!=carry:
                    continue
                operands = ((a,b),(x,b),(a,y),(x,y))
                canonical = {unordered(*p) for p in operands}
                sums = {sum(p) for p in operands}
                if canonical & excluded or len(sums)!=4 or max(sums)>98:
                    continue
                excluded |= canonical
                table.append((style,operands))
                break
            else:
                raise ValueError("Generator exhausted")
    return table, excluded


def fixed_pairs(excluded):
    available = [(x,y) for x in range(20,89) for y in range(10,x-9)
                 if x+y<=98 and x!=y*2 and (y,x) not in excluded]
    return random.Random(draw("clamp",KEY)).sample(available,96)


def variants(pairs):
    return {**{f"{rev}{j}": ab for j,ab in enumerate(pairs) for rev in (0,1)},
            "A":pairs[0],"B":pairs[0],"C":pairs[0]}


def plan(stage):
    table, excluded = design()
    jobs = []
    if stage=="sign":
        for i,(a,b) in enumerate(fixed_pairs(excluded)):
            alt = a+1 if a+b<98 or a-b==10 else a-1
            for arm,src,shown in (("base",a,a),("request",a,a),("source",alt,a),
                                  ("written",a,alt),("together",alt,alt)):
                verb = "Subtract B from A." if arm=="request" else "Add A and B."
                text = f"{verb} Use both numbers.\nA = {src}\nB = {b}"
                for fmt in SIGNS if arm in {"base","request"} else ("eq",):
                    jobs.append(dict(id=f"{i}/{arm}/{fmt}", prompt=text, mode=fmt,
                                     seed=draw("clamp",i), force=f"{shown}{b}"))
    else:
        for i in SAMPLE[stage]:
            style,pairs = table[i]
            for cell,(a,b) in variants(pairs).items():
                c = (98 if a+b!=98 else 97) if cell=="C" else 99
                ab = ["A = "+("xx" if cell=="A" else str(a)),
                      "B = "+("xx" if cell=="B" else str(b))]
                if cell.startswith("1"):
                    ab.reverse()
                text = "\n".join([INSTRUCTIONS[style],*ab,f"C = {c}"])
                for fmt in FORMATS[stage]:
                    jobs.append(dict(id=f"{i}/{cell}/{fmt}", prompt=text, mode=fmt,
                                     seed=draw("draw",i), force=""))
    return jobs


def load_lock(stage):
    return json.loads((ROOT / f"sprint/lock-{stage}.json").read_text())


def validate_lock(lock, stage, jobs):
    require((lock["stage"],lock["key"],lock["batch"])==(stage,KEY,4), "Unexpected lock parameters")
    require((lock["n"],lock["grid"])==(len(jobs),sha(jobs)), "Plan differs from lock")
    required = {f"sprint/{p}.py" for p in ("design","engine","lock","measure","run","frames")}
    required.update({"sprint/DEV.md","benchmark/cross.py","benchmark/format_probe.py",
                     "research/core.py","research/model.py","research/quant.py",
                     "research/manifest.json","research/requirements.lock","results/crossed.json"})
    if stage!="dev":
        required.update({"sprint/PROTOCOL.md","sprint/analysis.py"})
    require(required<=set(lock["files"]), "Missing source hashes")
    for path, ref in lock["files"].items():
        target = (ROOT/path).resolve()
        require(ROOT in target.parents and sha(target.read_bytes())==ref, "Lock mismatch "+path)
    expected = {"fields":[51,280,225,None,None,203,52,280,225,None,None,203,4934,280,225,None,None]}
    for fmt,token in zip(SIGNS,(474,429,523,10952)):
        expected[fmt] = [203]*4+[4934,280,225,None,None,token,225,None,None,280,225,None,None]
    require(lock["frames"]==expected, "Incorrect token frame")


def validate_data(lock, data, jobs):
    version = sha(lock)
    require(data["version"]==version, "Stale top-level version")
    grid = {j["id"]:j for j in jobs}
    require(len(grid)==len(jobs), "Repeated job")
    records, lengths = {}, {}
    for packet in data["batches"]:
        block = packet["batch"]
        require(packet["version"]==version and packet["sha"]==sha(block), "Corrupt packet")
        require(0<len(block["records"])==block["batch"]<=lock["batch"], "Invalid batch size")
        require(0<block["seconds"]<=block["with_tail"]<math.inf and 0<block["peak"]<=2.9e9,
                "Invalid timing or memory")
        require(block["out"]==17 and type(block["prefill"]) is int and block["prefill"]>0,
                "Invalid token budget")
        formats = set()
        for r in block["records"]:
            idx = r["id"]
            require(idx in grid and idx not in records, "Unexpected or repeated record "+idx)
            j = grid[idx]
            formats.add(j["mode"])
            require(lengths.setdefault(j["prompt"],block["prefill"])==block["prefill"],
                    "Input length changes across frames")
            require(re.fullmatch("[0-9]{6}",r["digits"]) and r["digits"].startswith(j["force"]),
                    "Digit count or forced prefix "+idx)
            if data.get("schema")=="numeric-v1":
                require(type(r["ended"]) is bool and type(r["top_digit"]) is bool and type(r["top_match"]) is bool,"Invalid diagnostic")
                require(1<=r["tail_count"]<=12 and (r["ended"] or r["tail_count"]==12),"Bad suffix length")
                e=r["expression"]
                require(e=="invalid" or e==[] or (isinstance(e,list) and len(e)==2 and all(type(k) is int and 0<=k<=999 for k in e)),"Invalid arithmetic projection")
                r=dict(r,tail="?" if e=="invalid" else (f" + {e[0]} = {e[1]}" if e else ""))
            else:
                tokens, tail = r["next_ids"],r["tail_ids"]
                require(len(tokens)==6 and 1<=len(tail)<=12 and
                        all(type(x) is int and x>=0 for x in tokens+tail), "Bad token ids "+idx)
                require(type(r["ended"]) is bool and isinstance(r["tail"],str)
                        and "\n" not in r["tail"] and "<|end_of_text|>" not in r["tail"],
                        "Bad continuation "+idx)
                require(not set(tail[:-1]) & {0,203} and
                        (r["ended"] or (len(tail)==12 and tail[-1] not in (0,203))),
                        "Stop marker mismatch "+idx)
            records[idx] = r
        require(len(formats)==1, "Combined unlike grammars in one batch")
    require(records.keys()==grid.keys(), "Incomplete coverage")
    return records


def readout(two, tail, ended):
    if not ended:
        return None
    line = (two+tail).strip()
    if line.endswith(("!",".")):
        line = line[:-1].rstrip()
    if re.fullmatch("[0-9]{2}", line):
        return int(line)
    match = re.fullmatch(r"[0-9]{2}\s*\+\s*[0-9]{1,3}\s*=\s*([0-9]{1,3})",line)
    return int(match[1]) if match else None


@lru_cache(None)
def lower(k,n):
    """Invert the binomial upper tail at 1.25%, for joint 95% coverage."""
    if k==0:
        return 0.
    weights = [(j,math.comb(n,j)) for j in range(k,n+1)]
    a,b = 0.,1.
    for _ in range(54):
        t = (a+b)/2
        prob = math.fsum(c*t**j*(1-t)**(n-j) for j,c in weights)
        if prob>.0125:
            b = t
        else:
            a = t
    return (a+b)/2


def paired(left, right):
    n = len(left)
    require(n==len(right)>0, "Invalid paired sample")
    wins = sum(a>b for a,b in zip(left,right))
    losses = sum(a<b for a,b in zip(left,right))
    k = wins+losses
    probability = sum(math.comb(k,j) for j in range(k+1) if abs(k-2*j)>=abs(wins-losses))/2**k
    return dict(n=n,a=sum(left),b=sum(right),wins=wins,losses=losses,
                pp=100*(wins-losses)/n,p=probability,both=sum(left)-wins,neither=n-sum(left)-losses,
                ci=[100*(lower(wins,n)+lower(n-losses,n)-1),
                    100*(1-lower(n-wins,n)-lower(losses,n))])


def family(targets, records):
    require(targets.keys()==records.keys(), "Missing family cell")
    components = Counter()
    crossed = {}
    extended = {}
    for cell,(a,b) in targets.items():
        rec = records[cell]
        text = rec["digits"]
        x,y,t = (int(text[i:i+2]) for i in (0,2,4))
        final = readout(text[4:], rec["tail"], rec["ended"])
        match = unordered(a,b)==unordered(x,y)
        if cell in ("A","B"):
            crossed[cell] = t!=a+b
            extended[cell] = final is not None and final!=a+b
        else:
            crossed[cell] = t==a+b and match
            extended[cell] = final==a+b and match
        if cell.isnumeric():
            components.update(right=t==a+b,extended=final==a+b,extract=match,
                              ordered=(x,y)==(a,b),copy=t in (a,b),copy_a_error=t==a,
                              ended=rec["ended"],greedy_digit=rec["top_digit"] if "top_digit" in rec else 34<=rec["next_ids"][4]<=43,
                              explicit_correct=final==a+b and "+" in rec["tail"],
                              parsed=final is not None,
                              recovered=t!=a+b and final==a+b,lost=t==a+b and final!=a+b)
    components.update(strict=int(all(crossed.values())),continued=int(all(extended.values())),
                      crossed=int(all(v for k,v in crossed.items() if k.isnumeric())),
                      complete=int(all(v for k,v in extended.items() if k.isnumeric())))
    return dict(components)


def overlap(stage):
    table, excluded = design()
    old = {unordered(*p) for p in inventory_answers()}
    if stage=="sign":
        return [i for i,p in enumerate(fixed_pairs(excluded)) if unordered(*p) in old]
    return [i for i in SAMPLE[stage] if any(unordered(*p) in old for p in table[i][1])]


def templates(stage, records):
    table,_ = design()
    units = SAMPLE[stage]
    bad = set(overlap(stage))
    scores = {}
    totals = {}
    for fmt in FORMATS[stage]:
        scores[fmt] = {}
        acc = Counter()
        for i in units:
            targets = variants(table[i][1])
            rows = {k:records[f"{i}/{k}/{fmt}"] for k in targets}
            score = family(targets,rows)
            scores[fmt][i] = score
            acc.update(score)
        totals[fmt] = dict(acc)

    def test(ids, metric="strict"):
        return paired([scores["eq"][i][metric] for i in ids],
                      [scores["fields"][i][metric] for i in ids])

    contrasts = {name:test(units,name) for name in ("strict","continued","crossed","complete")}
    strata = [test([i for i in units if table[i][0]==s]) for s in range(3)]
    gate = None
    if stage=="dev":
        gate = (contrasts["strict"]["a"]-contrasts["strict"]["b"]>=3 and
                sum(s["a"]>s["b"] for s in strata)>=2)
    return dict(modes=totals,contrasts=contrasts,styles=strata,gate=gate,
                without_inventory_gold=test([i for i in units if i not in bad]))


def sign_statistics(jobs, records, omit=()):
    tasks = {j["id"]:j for j in jobs}
    indices = [i for i in SAMPLE["sign"] if i not in omit]
    out = {"edit":{}, "switch":{}}
    edits = {k:Counter(written=0,source=0,neither=0,agreement=0)
             for k in ("source","written","together")}
    written_only = 0
    for i in indices:
        follows = True
        for arm in edits:
            label = f"{i}/{arm}/eq"
            task = tasks[label]
            _,src,b = task["prompt"].splitlines()
            shown = int(task["force"][:2])+int(task["force"][2:])
            stated = int(src[-2:])+int(b[-2:])
            ans = int(records[label]["digits"][4:])
            kind = {(True,True):"agreement",(True,False):"written",
                    (False,True):"source",(False,False):"neither"}[(shown==ans,stated==ans)]
            edits[arm][kind] += 1
            follows &= ans==shown
        written_only += follows
    out.update(edit=edits,written_only=written_only)
    for arm in ("base","request"):
        answers = {}
        for fmt in SIGNS:
            series = {key:[] for key in ("sum","diff","continued_sum","continued_diff")}
            for i in indices:
                label = f"{i}/{arm}/{fmt}"
                r = records[label]
                s = r["digits"]
                require(s[:4]==tasks[label]["force"],"Unexpected written operands")
                x,y = int(s[:2]),int(s[2:4])
                t = readout(s[4:],r["tail"],r["ended"])
                for key,target in (("sum",x+y),("diff",x-y)):
                    series[key].append(int(int(s[4:])==target))
                    series["continued_"+key].append(int(t==target))
            answers[fmt] = series
        section = {fmt:{k:sum(v) for k,v in values.items()} for fmt,values in answers.items()}
        concordant = sum(a and b for a,b in zip(answers["eq"]["sum"],answers["minus"]["diff"]))
        out["switch"][arm] = concordant
        section["operator_switch"] = concordant
        section["eq_vs_pipe_add"] = paired(answers["eq"]["sum"],answers["pipe"]["sum"])
        out[arm] = section
        if arm=="base":
            out["contrasts"] = dict(eq_pipe=section["eq_vs_pipe_add"],
                                    minus_eq=paired(answers["minus"]["diff"],answers["eq"]["diff"]),
                                    eq_word=paired(answers["eq"]["sum"],answers["word"]["sum"]))
    return out


def budget(data):
    out = {}
    for packet in data["batches"]:
        block = packet["batch"]
        fmt = block["records"][0]["id"].split("/")[-1]
        totals = out.setdefault(fmt, Counter())
        n = len(block["records"])
        totals.update(calls=n,seconds=block["seconds"],with_tail=block["with_tail"],
                      prompt_tokens=n*block["prefill"],frame_tokens=n*block["out"])
        totals["peak"] = max(totals["peak"],block["peak"])
    return out


def audit(stage, path=None):
    lock = load_lock(stage)
    jobs = plan(stage)
    validate_lock(lock,stage,jobs)
    data = json.loads((path or ROOT/f"results/sprint-{stage}.json").read_text())
    records = validate_data(lock,data,jobs)
    exclusions = overlap(stage)
    if stage=="sign":
        results = sign_statistics(jobs,records)
        results["without_inventory_gold"] = sign_statistics(jobs,records,exclusions)
    else:
        results = templates(stage,records)
    return dict(stage=stage,n=len(records),timing=budget(data),results=results,
                inventory_gold_overlap=exclusions,version=sha(lock))


def compare(reference, measured, field="report"):
    """Match all primary report fields, with numerical tolerance for CI inversion."""
    if isinstance(reference,dict):
        require(isinstance(measured,dict) and reference.keys()<=measured.keys(),
                "Missing reported field under "+field)
        for k,r in reference.items():
            compare(r,measured[k],field+"."+k)
    elif isinstance(reference,list):
        require(isinstance(measured,list) and len(reference)==len(measured),
                "List mismatch "+field)
        for i,r in enumerate(reference):
            compare(r,measured[i],field+"."+str(i))
    elif isinstance(reference,float):
        tol = 1e-10 if ".ci." in field else 0
        require(math.isclose(reference,measured,abs_tol=tol,rel_tol=1e-12),"Mismatch "+field)
    else:
        require(reference==measured, "Mismatch "+field)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage",choices=SAMPLE)
    cli.add_argument("--input",type=Path)
    cli.add_argument("--compare",type=Path,help="Primary scorer JSON report")
    args = cli.parse_args()
    measured = audit(args.stage,args.input)
    if args.compare:
        compare(json.loads(args.compare.read_text()), measured)
    print(json.dumps(measured,indent=2,sort_keys=True))
