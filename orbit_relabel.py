"""Count and construct color-preserving conjugacies of finite permutations."""

from collections import defaultdict
from math import factorial
from typing import Iterable


def _integers(values: Iterable[int]) -> tuple[int, ...]:
    result = tuple(values)
    if any(type(x) is not int for x in result):
        raise TypeError("expected plain integer entries")
    return result


def _rotation(word: tuple[int, ...]) -> int:
    """Start of a lexicographically least cyclic shift of a nonempty word."""
    n = len(word)
    a, b, match = 0, 1, 0
    while a < n and b < n and match < n:
        x, y = word[(a + match) % n], word[(b + match) % n]
        if x == y:
            match += 1
            continue
        if x > y:
            a += match + 1
            if a == b:
                a += 1
        else:
            b += match + 1
            if b == a:
                b += 1
        match = 0
    return min(a, b)


def _stabilizer(word: tuple[int, ...]) -> int:
    """Number of shifts fixing a nonempty word, via its prefix function."""
    n = len(word)
    border = [0] * n
    for i in range(1, n):
        j = border[i - 1]
        while j and word[j] != word[i]:
            j = border[j - 1]
        border[i] = j + int(word[j] == word[i])
    period = n - border[-1]
    return n // period if n % period == 0 else 1


def _cycles(arrows: Iterable[int], colors: Iterable[int] | None):
    p = _integers(arrows)
    n = len(p)
    if set(p) != set(range(n)):
        raise ValueError("arrows must be a permutation of range(n)")
    c = (0,) * n if colors is None else _integers(colors)
    if len(c) != n:
        raise ValueError("supply one color per vertex")
    seen = bytearray(n)
    groups = defaultdict(list)
    for start in range(n):
        if seen[start]:
            continue
        cycle = []
        v = start
        while not seen[v]:
            seen[v] = 1
            cycle.append(v)
            v = p[v]
        word = tuple(c[v] for v in cycle)
        cut = _rotation(word)
        groups[word[cut:] + word[:cut]].append(cycle[cut:] + cycle[:cut])
    return n, groups


def relabel(
    source: Iterable[int],
    target: Iterable[int],
    *,
    source_colors: Iterable[int] | None = None,
    target_colors: Iterable[int] | None = None,
) -> tuple[int, tuple[int, ...] | None]:
    """Return the exact number of conjugacies and a deterministic witness.

    The witness maps source indices to target indices, preserving arrows
    and colors. It is None if and only if the count is zero. An omitted
    color array is all zero. Vertices are numbered from zero on each side.
    """
    n, left = _cycles(source, source_colors)
    m, right = _cycles(target, target_colors)
    if n != m or left.keys() != right.keys():
        return 0, None
    count = 1
    mapping = [0] * n
    for key, group in left.items():
        matches = right[key]
        copies = len(group)
        if copies != len(matches):
            return 0, None
        count *= factorial(copies) * _stabilizer(key) ** copies
        for src, dst in zip(group, matches):
            for i, j in zip(src, dst):
                mapping[i] = j
    return count, tuple(mapping)
