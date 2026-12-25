"""Offline screen for distributed evidence in archived arithmetic attempts."""
import ast
import json
import operator
import re
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

NUM = r'(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?'
ARMS = dict(O=('O1', 'O2', 'O3'), R=('O1', 'R2', 'R3'),
            P=('P1', 'P2', 'P3'), S=('S1', 'S2', 'S3'))
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def number(s):
    return Decimal(s.replace(',', ''))


def numbers(s):
    # Unsigned as in the original exploratory screen. Includes incidental mentions.
    return frozenset(number(x) for x in re.findall(r'(?<![0-9.])' + NUM, s))


def status(call, target):
    text = call['text']
    if call['cut'] or text.count('FINAL:') != 1:
        return 'X'
    m = re.fullmatch(r'FINAL:\s*([+-]?' + NUM + ')', text.strip().splitlines()[-1].strip())
    return 'X' if not m else 'C' if number(m[1]) == target else 'W'


def facts(text):
    lines, left = [], 180
    for line in text.splitlines():
        content = line[5:].strip()
        if (line.startswith('FACT:') and 'FINAL:' not in line and 0 < len(content) <= left):
            lines.append('FACT: ' + content)
            left -= len(content)
            if len(lines) == 3:
                break
    return '\n'.join(lines)


def equation(s):
    """Match a whole, correct, explicit numeric equation, preserving operand order."""
    s = s.translate(str.maketrans('×÷−', '*/-')).strip()
    if not re.fullmatch(r'[-+/*()0-9. ]{3,180}=[ ]*[+-]?[0-9]+(?:\.[0-9]+)?', s):
        return None
    left, right = s.split('=')
    left = left.strip()

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            n = Fraction(ast.get_source_segment(left, node))
            return n, n
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            n, signature = walk(node.operand)
            return -n, ('negative', signature)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            x, a = walk(node.left)
            y, b = walk(node.right)
            op = type(node.op)
            return OPS[op](x, y), (op, a, b)
        raise ValueError

    try:
        tree = ast.parse(left, mode='eval').body
        value, signature = walk(tree)
        if isinstance(tree, ast.BinOp) and value == Fraction(right.strip()):
            return value, signature
    except (SyntaxError, ValueError, ArithmeticError):
        pass
    return None


class Reference(NamedTuple):
    target: Decimal
    inputs: frozenset
    intermediate: frozenset
    last: frozenset
    checked: frozenset
    final_verified: bool


def reference(question, answer):
    target = number(answer.rsplit('####', 1)[1].strip())
    inputs = numbers(question)
    steps = re.findall('<<([^<>]+)>>', answer)
    intermediate = frozenset().union(*(numbers(x.split('=')[-1]) for x in steps[:-1]))
    intermediate = intermediate - inputs - {target}
    last = frozenset()
    if steps and numbers(steps[-1].split('=')[-1]) == {target}:
        last = numbers(steps[-1].split('=')[0]) & intermediate
    checked = frozenset(filter(None, map(equation, steps[:-1])))
    final = equation(steps[-1]) if steps else None
    return Reference(target, inputs, intermediate, last, checked, bool(final and final[0] == target))


class Note(NamedTuple):
    seen: frozenset
    checked: frozenset


def note(text):
    lines = (s.removeprefix('FACT: ') for s in text.splitlines())
    return Note(numbers(text), frozenset(filter(None, map(equation, lines))))


def evidence(ref, notes):
    notes = [note(x) if isinstance(x, str) else x for x in notes]
    seen = [n.seen for n in notes]
    shown = frozenset().union(*seen)
    leak = ref.target in shown
    clean = not leak and ref.target not in ref.inputs

    def split(values):
        return any(not any(a in s and b in s for s in seen)
                   for a, b in combinations(values & shown, 2))

    # A source is necessary for literal coverage if removing it loses a required value.
    complete = len(ref.last) >= 2 and ref.last <= shown and not any(ref.last <= s for s in seen)
    mandatory = [s - frozenset().union(*(v for j, v in enumerate(seen) if i != j))
                 for i, s in enumerate(seen)]
    essential = complete and clean and sum(bool(s & ref.last) for s in mandatory) >= 2
    checked = {eq[0] for source in notes for eq in source.checked & ref.checked}
    return dict(leak=leak, clean=clean, split_any=split(ref.intermediate),
                split_last=split(ref.last), complete=complete, essential=essential,
                verified=essential and ref.final_verified and ref.last <= checked,
                broad=clean and split(shown - ref.inputs - {ref.target}))


def source_checks(calls, arm, order):
    if sorted(order) != [0, 1, 2]:
        raise ValueError('bad source order')
    entries = [facts(calls[ARMS[arm][i]]['text']) for i in order]
    body = '\n\n'.join(filter(None, entries))
    expected = calls['Fresh']['prompt'] + ('\n\nNotes:\n' + body if body else '')
    if expected != calls[arm + 'parts']['prompt']:
        raise ValueError('stored notes differ from reconstructed sources')


def pool(ref, notes, codes, arm):
    keys = ARMS[arm]
    www = all(codes[k] == 'W' for k in keys)
    ev = evidence(ref, [notes[k] for k in keys])
    hit = www and codes[arm + 'parts'] == 'C'
    return dict(www=www, hit=hit, fresh_also=hit and codes['Fresh'] == 'C',
                eligible=www and len(ref.last) >= 2,
                **{k: www and value for k, value in ev.items()},
                **{'hit_' + k: hit and value for k, value in ev.items()},
                recovered=hit and ev['essential'])


def wrong_pairs(ref, notes, codes):
    wrong = [v for k, v in notes.items() if codes[k] == 'W']
    flags = dict(pair=len(wrong) >= 2, essential=False, verified=False)
    if len(ref.last) >= 2:
        for a, b in combinations(wrong, 2):
            row = evidence(ref, [a, b])
            for k in ('essential', 'verified'):
                flags[k] |= row[k]
    return flags


def count_calls(codes):
    keys = [k for k in codes if re.fullmatch('[ORPS][1-4]', k) and k != 'S1']
    return {v: sum(codes[k] == v for k in keys) for v in 'WCX'}


def compare(pairs):
    counts = Counter(pairs)
    return dict(n=sum(counts.values()), both=counts[True, True], ordinary_only=counts[True, False],
                routed_only=counts[False, True], neither=counts[False, False])


def propose(question, notes):
    """Reference-free screen. Could two sources supply distinct new verified outputs?"""
    given = numbers(question)
    outputs = [{eq[0] for eq in (note(n) if isinstance(n, str) else n).checked} - given
               for n in notes]
    return any(a - b and b - a for a, b in combinations(outputs, 2))


def deletion(calls, target):
    subsets = {'1', '2', '3', '12', '13', '23'}
    if set(calls) != subsets | {'pad' + k for k in subsets} | {'123'}:
        raise ValueError('incomplete ablation')
    codes = {k: status(c, target) for k, c in calls.items()}
    short = {k for k in '123' if codes[k] == 'C'}
    padded = {k for k in '123' if codes['pad' + k] == 'C'}
    return dict(n=1, reproduced=codes['123'] == 'C', single_short=bool(short),
                single_padded=bool(padded), single_both=bool(short & padded),
                single_any=bool(short | padded), **Counter(codes.values()))


def field_status(call, target):
    fields = call['fields']
    if call['cut'] or len(fields) != 4 or any('FINAL:' in s for s in fields):
        return 'X'
    final = fields[-1].strip()
    if not re.fullmatch('[+-]?' + NUM, final):
        return 'X'
    return 'C' if number(final) == target else 'W'


def format_development(folder, keys):
    """Separate eight-item ordinary format check. No incomplete test files are accessed."""
    results = []
    for path in sorted(folder.glob('dev-train-*.json')):
        data = json.loads(path.read_text())
        row = data['row']
        second = json.loads((folder / ('format-' + row['id'] + '.json')).read_text())
        key = keys[row['id']]
        if row != second['row'] or row['kind'] != 'gsm' or row['q'] != key['question']:
            raise ValueError('malformed development row')
        ref = reference(key['question'], key['answer'])
        codes = {'old': status(data['old'], ref.target)}
        notes = {'old': note(facts(data['old']['text']))}
        for mode, call in [('new', data['new']), ('grammar', second['grammar']), ('free', second['free'])]:
            codes[mode] = field_status(call, ref.target)
            notes[mode] = note('\n'.join(call['fields'][:2]))
        results.append(dict(n=1, **Counter(codes.values()), **wrong_pairs(ref, notes, codes)))
    if len(results) != 8:
        raise ValueError('expected eight GSM format checks')
    return totals(results)


def inspect(data, scores, key):
    """Check the archive against the independent reference before scoring evidence."""
    if data['id'] != scores['id'] or data['question'] != key['question']:
        raise ValueError('archive mismatch')
    ref = reference(key['question'], key['answer'])
    calls = data['calls']
    codes = {k: status(c, ref.target) for k, c in calls.items()}
    if codes != scores['codes'] or ref.target != number(scores['answer']):
        raise ValueError('outcome mismatch')
    if 'S1' in calls and calls['S1'] != calls['P1']:
        raise ValueError('unexpected sequential source')
    for i in '23':
        o, r = calls['O' + i], calls['R' + i]
        if o['token_seed'] != r['token_seed'] or o['route'] is not None or r['route'] is None:
            raise ValueError('unpaired attempts')
    notes = {k: note(facts(c['text'])) for k, c in calls.items() if re.fullmatch('[ORPS][1-4]', k)}
    arms = {}
    for arm in ARMS:
        if arm + 'parts' in calls:
            source_checks(calls, arm, data['order'])
            arms[arm] = pool(ref, notes, codes, arm)
    groups = dict(all=[k for k in notes if k != 'S1'], ordinary=ARMS['O'], routed=ARMS['R'],
                  ordinary23=['O2','O3'], routed23=['R2','R3'])
    pairs = {k: wrong_pairs(ref, {n: notes[n] for n in group}, codes) for k, group in groups.items()}
    with_fresh = {k: notes[k] for k in groups['all']}
    with_fresh['Fresh'] = note(facts(calls['Fresh']['text']))
    pairs['including_fresh'] = wrong_pairs(ref, with_fresh, codes)
    # Select pairs without access to the labels or the reference. Evaluate them afterwards.
    proposals = [p for p in combinations(groups['all'], 2)
                 if propose(data['question'], [notes[n] for n in p])]
    selected = [p for p in proposals if all(codes[n] == 'W' for n in p)]
    possible = any(evidence(ref, [notes[n] for n in p])['essential'] for p in selected)
    blind = dict(flag=bool(proposals), both_wrong=bool(selected), essential=possible)
    archived = Counter(v for k, v in codes.items() if k != 'S1')
    return dict(calls=count_calls(codes), arms=arms, pairs=pairs, eligible=len(ref.last) >= 2,
                archived=archived, blind=blind)


def totals(items):
    counts = Counter()
    for item in items:
        counts.update(item)
    return dict(counts)


def summarize(rows):
    joint = [r for r in rows if all(r['arms'][a]['www'] for a in 'OR')]
    metrics = ('eligible', 'hit', 'hit_clean', 'hit_broad', 'hit_split_any', 'hit_split_last',
               'split_last', 'complete', 'essential', 'verified', 'recovered')
    return dict(n=len(rows), eligible=sum(r['eligible'] for r in rows),
                calls=totals(r['calls'] for r in rows),
                archived=totals(r['archived'] for r in rows), blind=totals(r['blind'] for r in rows),
                arms={k: totals(r['arms'][k] for r in rows if k in r['arms']) for k in ARMS},
                joint={m: compare((r['arms']['O'][m], r['arms']['R'][m]) for r in joint) for m in metrics},
                oracle={k: totals(r['pairs'][k] for r in rows) for k in rows[0]['pairs']})


def archive(root, keys):
    rows, seen, out = [], set(), {}
    for stage, expected in [('pilot', 60), ('dev', 150), ('test', 420)]:
        scores = json.loads((root / 'runs' / (stage + '.json')).read_text())
        folder = root / 'runs' / stage
        if len(scores) != expected or {p.stem for p in folder.glob('*-*.json')} != {s['id'] for s in scores}:
            raise ValueError('unexpected archive coverage')
        block = []
        for s in scores:
            ident = s['id']
            if ident in seen:
                raise ValueError('repeated question')
            seen.add(ident)
            data = json.loads((folder / (ident + '.json')).read_text())['result']
            block.append(inspect(data, s, keys[ident]))
        rows.extend(block)
        out[stage] = summarize(block)
    out['combined'] = summarize(rows)
    expected = {s['id'] for s in scores if s['R'] == 'WWW' and s['Rparts']}
    directory = root / 'runs' / 'ablate'
    if {p.stem for p in directory.glob('*.json')} != expected:
        raise ValueError('ablation coverage mismatch')
    checks = []
    for ident in sorted(expected):
        calls = json.loads((directory / (ident + '.json')).read_text())['result']
        key = keys[ident]
        checks.append(deletion(calls, reference(key['question'], key['answer']).target))
    out['deletion'] = totals(checks)
    out['format_development'] = format_development(root / 'fase2' / 'runs', keys)
    return out


if __name__ == '__main__':
    refs = {x['id']: x for x in map(json.loads, sys.stdin)}
    print(json.dumps(archive(Path(sys.argv[1]), refs), indent=2, sort_keys=True))
