"""Blind generation of arithmetic views, source ablations and exact outcomes.

For each item, candidate 0 has short A and long B. Candidate 1 has long A
and short B. Both see a complete task. Only the scorer and the artificial
positive control use the reference answers. All code uses the standard library.
"""
import random
import re
from itertools import product

arms = ('ordinary', 'target', 'sham')
modes = ('full', 'mask0', 'mask1', 'swap', 'blind', 'reverse', 'none', 'blind_reverse', 'blind_mask0', 'blind_mask1')
SEED = 245877


def truth(q):
    """The two independent subtotals. Generation never calls this function."""
    return tuple(sum(q[key][:2]) for key in ('a', 'b'))


def tasks(split='test'):
    """Return 64 scored or 16 development items, with no shared unordered totals."""
    if split not in ('test', 'development'):
        raise ValueError('expected test or development')
    rng = random.Random(SEED)
    used = set()
    rows = []
    # Each expression has a two-digit pair. Its expanded form is (u+d)+v-d.
    # Balance the carry operation of each short sum and the source display order.
    cells = list(product((0, 1), repeat=3))
    for block in range(10):
        rng.shuffle(cells)
        for carry_a, carry_b, reverse in cells:
            for _ in range(100000):
                x = [rng.randint(10, 26), rng.randint(10, 26), rng.randint(11, 19)]
                y = [rng.randint(10, 26), rng.randint(10, 26), rng.randint(11, 19)]
                if any((u % 10 + v % 10 >= 10) != carry
                       for (u, v, d), carry in ((x, carry_a), (y, carry_b))):
                    continue
                a, b = sum(x[:2]), sum(y[:2])
                key = tuple(sorted((a, b)))
                if key in used or max(key) >= 50 or abs(a - b) in (0, 3, 5):
                    continue
                if a + b + max(x[2], y[2]) > 99:
                    continue
                shown = set(x + y + [x[0] + x[2], y[0] + y[2]])
                if shown.intersection((a, b, a+b)):
                    continue
                used.add(key)
                rows.append(dict(id=f'div-{len(rows):02d}', a=x, b=y, reverse=bool(reverse)))
                break
            else:
                raise RuntimeError('No valid arithmetic pair for this cell')
    return rows[:64] if split == 'test' else rows[64:]


def _index(i):
    if i not in (0,1):
        raise ValueError('candidate index must be 0 or 1')


def _expr(q, i, j):
    _index(i)
    u, v, d = q[('a','b')[j]]
    return f'{u} + {v}' if i == j else f'{u+d} + {v} - {d}'


def candidate(q, i):
    return ('Calculate A, B and their sum.\nA = ' + _expr(q,i,0) +
            '\nB = ' + _expr(q,i,1))


def pieces(q, i):
    """Fixed strings preceding two sampled digits each. Replace {A}, {B} at runtime."""
    if q is None and i is None:
        labels = ['Values:\nA = ', '\nB = ']
    elif q is None or i is None:
        raise ValueError('pass a problem and candidate index or two None values')
    else:
        labels = ['Values:\nA = ' + _expr(q,i,0) + ' = ',
                  '\nB = ' + _expr(q,i,1) + ' = ']
    return labels + ['\nSum = {A} + {B} = ']


def schedule(arm, i):
    """Intervene on the two long-field predictions or on forced cue positions 1 and 2."""
    _index(i)
    if arm not in arms:
        raise ValueError(arm)
    return {'ordinary':set(), 'target':{('B','A')[i]}, 'sham':{'cue'}}[arm]


def _parse(s):
    if not isinstance(s, str) or not re.fullmatch(r'[0-9]{2} [0-9]{2} [0-9]{2}', s):
        raise ValueError("expected 'AA BB TT', including leading zeroes")
    return tuple(map(int,s.split()))


def _pair(pair):
    if len(pair) != 2:
        raise ValueError('expected exactly two attempts')
    return tuple(_parse(p) for p in pair)


def synthesis(q, pair, mode='full'):
    """No original numbers, reference key or candidate totals are shown."""
    if mode not in modes:
        raise ValueError(mode)
    rows = []
    for i, record in enumerate(_pair(pair)):
        entries=[]
        for j,k in enumerate('AB'):
            tag = 'short' if ((i==j) != (mode=='swap')) else 'long'
            if mode.startswith('blind'):
                tag = 'given'
            value = 'x_x' if mode in ('none', f'mask{i}', f'blind_mask{i}') else f'{record[j]:02d}'
            entries.append(f'{k} ({tag}) = {value}')
        rows.append(', '.join(entries))
    if bool(q['reverse']) != (mode.endswith('reverse')):
        rows.reverse()
    guidance = ('Use the given estimates below.' if mode.startswith('blind')
                else 'Prefer the short estimates.')
    return 'Two estimates per value. '+guidance+' Give A, B and their sum.\n'+'\n'.join(rows)


def control_pair(q):
    """Construct two wrong but internally consistent responses for a separate diagnostic."""
    a,b=truth(q)
    return [f'{a:02d} {b+5:02d} {a+b+5:02d}', f'{a+3:02d} {b:02d} {a+b+3:02d}']


def short_rule(pair, swap=False):
    """Selector baseline using no reference values. It adds its two chosen numbers."""
    rows=_pair(pair)
    a,b=rows[int(swap)][0],rows[int(not swap)][1]
    return f'{a:02d} {b:02d} {a+b:02d}'


def evaluate(q, pair, response):
    """Strict recovery requires exact partial values in their intended roles."""
    (x,y,z),(u,v,w)=_pair(pair)
    s,t,r=_parse(response)
    a,b=truth(q)
    total=a+b
    wrong=z!=total and w!=total
    coverage=a in (x,u) and b in (y,v)
    individual=(x,y)==(a,b) or (u,v)==(a,b)
    distributed=coverage and not individual
    leak=total in (x,y,u,v)
    eligible=wrong and distributed and not leak
    exact=(s,t,r)==(a,b,total)
    rule=(x,v)==(a,b)
    return dict(www=wrong, coverage=coverage, individual=individual, separate=distributed,
                leak=leak, opportunity=eligible, recovered=eligible and exact, exact=exact,
                total_correct=r==total, cancellation=r==total and s+t==r and not exact,
                consistent=s+t==r, short_rule_exact=rule, short_rule_recovered=eligible and rule,
                complete_candidate=(x,y,z)==(a,b,total) or (u,v,w)==(a,b,total),
                follows_short=(s,t)==(x,v), from_sources=s in (x,u) and t in (y,v),
                short_hits=int(x==a)+int(v==b), long_hits=int(y==b)+int(u==a))


def assess_controls(q, pair, answers):
    """Missing diagnostic calls are untested, never counted as failed predictions."""
    if 'full' not in answers or not set(answers).issubset(modes):
        raise ValueError('missing full response or unknown control')
    tests={k:evaluate(q,pair,v) for k,v in answers.items()}
    required={'reverse','mask0','mask1'}
    strict=None
    if required.issubset(tests):
        strict=(tests['full']['recovered'] and tests['reverse']['recovered']
                and not tests['mask0']['total_correct'] and not tests['mask1']['total_correct'])
    follows=None if 'swap' not in answers else answers['swap']==short_rule(pair,swap=True)
    return dict(strict=strict, follows_swap=follows,
                blind_recovered=tests['blind']['recovered'] if 'blind' in tests else None)


def report(rows):
    rows=list(rows)
    totals={k:sum(r[k] for r in rows) for k in rows[0]} if rows else {}
    n=totals.get('opportunity',0)
    return dict(n=len(rows), **totals, conditional=totals['recovered']/n if n else None)
