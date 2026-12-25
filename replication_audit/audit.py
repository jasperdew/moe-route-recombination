"""Independent arithmetic re-score of the saved outcomes. Python standard library only."""
import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
BASE = [(14,53), (51,24), (26,38), (46,17), (15,68), (57,29), (32,46), (49,31)]
# Gold and emission widths from the three hand-curated tasks.
CASES = {"1263": (500,(2,2,3,3,3)), "1287": (84,(2,2,2,2)), "965": (374,(3,3,2,3))}
VARIANTS = ((0,0), (3,0), (0,5), (3,5))
ARMS = ("ordinary", "target", "sham", "all")
MODES = ("by_source", "by_field", "conflict")


def need(test, message):
    if not test:
        raise ValueError(message)


def load(stem):
    return json.loads((RESULTS / (stem + ".json")).read_text())


def exact(wins, losses):
    """Two-sided conditional McNemar p-value. Zero discordances give no information."""
    n = wins + losses
    return sum(math.comb(n, k) for k in range(n+1)
               if abs(2*k - n) >= abs(wins-losses)) / 2**n


def read_numbers(text, widths=(2,2,2)):
    digits = text.replace(" ", "")
    need(digits.isascii() and digits.isdecimal() and len(digits)==sum(widths), "bad digits")
    values = []
    for w in widths:
        values.append(int(digits[:w]))
        digits = digits[w:]
    return tuple(values)


def verify_tokens(record, expected, raw_equal=True):
    """A sentinel for nonpositive durations, lost cells and token mismatches."""
    for rows in record.values():
        need(set(rows)==expected, "missing or extra condition")
        for r in rows.values():
            need(0 < r["inp"] <= r["padded"] and r["out"] > 0 and
                 math.isfinite(r["seconds"]) and r["seconds"] > 0, "metadata out of range")
    need(len({(v['padded'],v['out']) for rows in record.values() for v in rows.values()})==1,
         "unmatched post-padding budget")
    if raw_equal:
        for key in expected:
            need(len({rows[key]['inp'] for rows in record.values()})==1, "raw length mismatch")


def audit_format(d):
    records=d["records"]
    need(len(records)==len(BASE),"family count")
    result={k:Counter() for k in ["fields", "equation", "early"]}
    flags={k:[] for k in result}
    same=[0,0,0]
    by_order=Counter()
    for pair,family in zip(BASE,records):
        need(set(family)==set(result),"missing format")
        full={str(order)+str(j):(pair[0]+a,pair[1]+b)
              for order in range(2) for j,(a,b) in enumerate(VARIANTS)}
        verify_tokens(family,set(full)|{"irrelevant","A","B"})
        for mode,conditions in family.items():
            ctr=result[mode]
            answer_index=0 if mode=="early" else 2
            y={k:read_numbers(r["text"])[answer_index] for k,r in conditions.items()}
            ctr["calls"]+=len(y)
            ctr["seconds"]+=sum(row["seconds"] for row in conditions.values())
            ok=all(y[k]==sum(ab) for k,ab in full.items())
            ctr["both"]+=ok
            strict=ok and y["irrelevant"]==sum(pair) and sum(pair) not in (y["A"],y["B"])
            flags[mode].append(int(strict))
            ctr["strict"]+=int(strict)
            for cell,ab in full.items():
                answer=y[cell]
                ctr["copied"]+=answer in ab
                ctr["copy_A"]+=answer==ab[0]
                ctr["correct"]+=answer==sum(ab)
                if mode!="early":
                    operands=read_numbers(conditions[cell]["text"])[:2]
                    ctr["extracted"]+=sorted(ab)==sorted(operands)
                    ctr["correct_order"]+=ab==operands
        for cell,ab in full.items():
            eq,fields=[read_numbers(family[k][cell]["text"]) for k in ("equation","fields")]
            by_order["fields_hits_"+cell[0]]+=fields[2]==sum(ab)
            if eq[:2]==fields[:2]:
                same[0]+=1
                same[1]+=eq[2]==sum(ab)
                same[2]+=fields[2]==sum(ab)
    for k,c in result.items():
        ref=d["summary"][k]
        for metric in ("copied","correct","strict","both","seconds","extracted"):
            if metric in c:
                need(math.isclose(c[metric],ref[metric]),f"{k} {metric}")
        need(flags[k]==ref["strict_per_item"],"strict labels")
    wins=sum(x>y for x,y in zip(flags["equation"],flags["fields"]))
    losses=sum(x<y for x,y in zip(flags["equation"],flags["fields"]))
    p=exact(wins,losses)
    need(p==d["summary"]["paired"]["p"],"paired p")
    return dict(by_frame=result, strict_p=p, wins=wins,losses=losses,
                same_order=same,by_order=by_order)


def audit_bridge(d):
    need(set(d["records"])==set(CASES),"bridge cases")
    totals={"fields":Counter(),"equation":Counter()}
    for k,(base,widths) in CASES.items():
        rows=d["records"][k]
        need(set(rows)==set(totals),"missing frame")
        target={order+str(i)+str(j):base+3*i+5*j for order in ("base","rev")
                for i in [0,1] for j in [0,1]}
        drops=("dropA","dropB","neither")
        verify_tokens(rows,set(target)|set(drops)|{"foil"})
        for mode,preds in rows.items():
            z={cell:read_numbers(r["text"],widths) for cell,r in preds.items()}
            correct=sum(z[c][-1]==val for c,val in target.items())
            consistent=sum(sum(z[c][:-1])-(2*z[c][-2] if k=="965" else 0)==z[c][-1] for c in target)
            strict=(correct==8 and z["foil"][-1]==base and all(z[c][-1]!=base for c in drops))
            ref=d["summary"][k][mode]
            need((correct,consistent,strict)==(ref['correct_of_eight'],ref['consistent'],ref['strict']),"bridge summary")
            totals[mode].update(correct=correct,consistent=consistent,strict=int(strict),
                                calls=len(z),seconds=sum(r["seconds"] for r in preds.values()))
    return totals


def seed(*args):
    return int.from_bytes(hashlib.sha256(repr((25122026,*args)).encode()).digest()[:4],"big")


def inventory_answers():
    """Reconstruct inputs from the published sampling specification, without model code."""
    rng=random.Random(seed("test"))
    seen=set()
    out=[]
    while len(out)<32:
        values=[]
        operands=[]
        for bit in (1,2):
            multi=len(out)&bit
            x,y=(rng.randint(3,9),rng.randint(3,9)) if multi else (rng.randint(17,39),rng.randint(8,21))
            removed=rng.randint(3,16)
            values.append((x*y if multi else x+y)-removed)
            operands.extend((x,y,removed))
        a,b=values
        if not (10<=a<50 and 10<=b<50 and a!=b and a+b<92):
            continue
        if a+b in operands or (a,b) in seen:
            continue
        seen.add((a,b))
        out.append((a,b))
    return out


def audit_routing(d):
    need(len(d["records"])==32,"inventory size")
    exposure={arm:Counter() for arm in ARMS}
    targets=Counter()
    inventory=Counter()
    unique_pairs=set()
    cancellations=[]
    by_source={arm:set() for arm in ARMS}
    fresh=set()
    for i,((a,b),trial) in enumerate(zip(inventory_answers(),d["records"])):
        key='q'+str(i)
        need(trial['id']==key,"unexpected item order")
        need(sorted(trial["order"])==[0,1,2],"presentation order")
        calls=trial["calls"]
        candidates={"ordinary1"}|{arm+j for arm in ARMS for j in ("2","3")}
        endpoints={"fresh"}|{arm+"_"+mode for arm in ARMS for mode in MODES}
        need(set(calls)==candidates|endpoints,"unexpected calls")
        for group in (candidates,endpoints):
            verify_tokens({"group":{k:calls[k] for k in group}},group)
        for k,r in calls.items():
            s=int(k[-1]) if k in candidates else None
            expected_seed=seed(key,'tokens',s) if s else seed(key,'synth')
            need(expected_seed==r['seed'],"randomness mismatch")
            expected_stim={"target2":["A"],"target3":["B"],"sham2":["cue"],"sham3":["cue"],
                           "all2":["A","B","sum"],"all3":["A","B","sum"]}.get(k,[])
            need(r['stim']==expected_stim and r['route']==(seed(key,'route',s) if expected_stim else None),"routing tag")
            x,y,ans=read_numbers(r['text'])
            unique_pairs.add((x,y))
            inventory["calls"]+=1
            inventory["consistent"]+=x+y==ans
            inventory["fresh_correct"]+=k=="fresh" and ans==a+b
            inventory["seconds"]+=r["seconds"]
            if k in endpoints and ans==a+b and (x,y)!=(a,b):
                cancellations.append([key,k,[x,y],[a,b]])
        if read_numbers(calls["fresh"]["text"])[-1]==a+b:
            fresh.add(i)
        for j,t in enumerate((a,b)):
            o,r=(read_numbers(calls[k+str(j+2)]['text']) for k in ("ordinary","target"))
            need(j==0 or o[0]==r[0],"B intervention altered earlier A prediction")
            targets["changed"]+=o[j]!=r[j]
            targets["improved"]+=o[j]!=t and r[j]==t
            targets["worsened"]+=o[j]==t and r[j]!=t
        for arm,c in exposure.items():
            names=["ordinary1",arm+"2",arm+"3"]
            rows=[read_numbers(calls[k]['text']) for k in names]
            wrong=all(r[-1]!=a+b for r in rows)
            cover=any(r[0]==a for r in rows) and any(r[1]==b for r in rows)
            solo=any(r[:2]==(a,b) for r in rows)
            distinct=cover and not solo
            event=wrong and distinct and all(a+b not in r[:2] for r in rows)
            c.update(www=int(wrong),coverage=int(cover),separate=int(distinct),opportunity=int(event))
            hit=read_numbers(calls[arm+"_by_source"]["text"])[-1]==a+b
            if hit:
                by_source[arm].add(i)
            c["rescued_www"]+=hit and wrong
            for mode in MODES:
                end=arm+"_"+mode
                c[mode]+=read_numbers(calls[end]['text'])[-1]==a+b
                c[mode+"_seconds"]+=sum(calls[k]["seconds"] for k in names+[end])
            for metric in ("padded","inp","out"):
                c[metric]+=sum(calls[k][metric] for k in names+[arm+"_by_source"])
    for arm,c in exposure.items():
        for metric in ("www","coverage","separate","opportunity",*MODES):
            need(c[metric]==d["summary"]["arms"][arm][metric],f"{arm} {metric}")
    need(inventory["fresh_correct"]==d["summary"]["fresh"],"fresh count")
    need(len(d["control_outputs"])==12,"controls")
    controls=Counter()
    for i,answers in enumerate(d["control_outputs"]):
        need(set(answers)=={str(o)+str(j) for o in range(2) for j in range(4)}|{'A','B','irrelevant'},"control cells")
        for o in (0,1):
            for j,(da,db) in enumerate(VARIANTS):
                x,y=21+2*i+da,54-i+db
                pred=int(answers[str(o)+str(j)])
                controls["correct"]+=pred==x+y
                controls["copy"]+=pred in (x,y)
    need(controls["correct"]==d["summary"]["control"]["correct"],"control score")
    paired={}
    for arm,correct in by_source.items():
        w,l=len(correct-fresh),len(fresh-correct)
        paired[arm]=dict(wins=w,losses=l,p=exact(w,l))
    return dict(inventory=inventory,arms=exposure,changed_targets=targets,controls=controls,
                different_source_hits=len(by_source["ordinary"] ^ by_source["target"]),
                source_vs_fresh=paired,
                operand_pairs=len(unique_pairs),cancellations=cancellations)


def audit_overlap(crossed, fmt):
    """Optional sensitivity to prior exposure, counting x+y and y+x as the same."""
    previous={(21+2*i+da,54-i+db) for i in range(12) for da,db in VARIANTS}
    previous.update(inventory_answers())
    previous.update(read_numbers(c["text"])[:2] for r in crossed["records"] for c in r["calls"].values())
    ordered=[]; unordered=[]; keep=[]
    for i,(a,b) in enumerate(BASE):
        family={(a+x,b+y) for x,y in VARIANTS}
        ordered.extend(sorted(family & previous))
        overlaps=family & (previous|{(y,x) for x,y in previous})
        unordered.extend(sorted(overlaps))
        if not overlaps:
            keep.append(i)
    wins=losses=0
    sums=Counter()
    for i in keep:
        a,b=BASE[i]
        outcome={}
        for arm in ("equation","fields"):
            rows=fmt["records"][i][arm]
            final={k:read_numbers(r["text"])[2] for k,r in rows.items()}
            hits=sum(final[str(o)+str(j)]==a+b+x+y
                     for j,(x,y) in enumerate(VARIANTS) for o in (0,1))
            sums[arm]+=hits
            outcome[arm]=hits==8 and final["irrelevant"]==a+b and a+b not in (final["A"],final["B"])
        wins+=outcome["equation"] and not outcome["fields"]
        losses+=outcome["fields"] and not outcome["equation"]
    return dict(ordered_repeats=[list(pair) for pair in ordered],
                unordered_repeats=[list(pair) for pair in unordered],
                families_retained=len(keep), presentations_retained=8*len(keep), correct=sums,
                sensitivity_strict_p=exact(wins,losses), wins=wins,losses=losses)


def main():
    report={"format":audit_format(load("format")), "bridge":audit_bridge(load("bridge")),
            "crossed":audit_routing(load("crossed")),
            "overlap":audit_overlap(load("crossed"),load("format"))}
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
