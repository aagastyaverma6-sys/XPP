"""
itertools - Functions Creating Iterators for Efficient Looping for X++ v0.5.2
"""

import itertools as _it
from . import XModule

def chain(*iterables): return list(_it.chain(*iterables))
def combinations(iterable, r): return [list(c) for c in _it.combinations(iterable, int(r))]
def permutations(iterable, r=None): return [list(p) for p in _it.permutations(iterable, int(r) if r is not None else None)]
def product(*iterables, repeat=1): return [list(p) for p in _it.product(*iterables, repeat=repeat)]
def repeat(elem, n=None): return list(_it.repeat(elem, int(n))) if n else _it.repeat(elem)
def islice(iterable, *args): return list(_it.islice(iterable, *args))
def accumulate(iterable, fn=None): return list(_it.accumulate(iterable, fn))

def batched(iterable, n):
    lst = list(iterable)
    n = max(1, int(n))
    return [lst[i:i + n] for i in range(0, len(lst), n)]

def pairwise(iterable):
    lst = list(iterable)
    return [[lst[i], lst[i + 1]] for i in range(len(lst) - 1)]

def flatten(nested):
    out = []
    for item in nested:
        if isinstance(item, (list, tuple)):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out

def unique_everseen(iterable):
    seen = set()
    out = []
    for x in iterable:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

def zip_longest(*iterables, fillvalue=None):
    return [list(t) for t in _it.zip_longest(*iterables, fillvalue=fillvalue)]

EXPORT = XModule(
    "itertools",
    chain=chain, combinations=combinations, permutations=permutations,
    product=product, repeat=repeat, islice=islice, accumulate=accumulate,
    batched=batched, pairwise=pairwise, flatten=flatten,
    unique_everseen=unique_everseen, zip_longest=zip_longest
)
