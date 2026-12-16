# Orbit relabel

Compare two schedules of recurring events. Each event has one successor,
one predecessor and an integer color (its type). How many ways can the
events be renamed while preserving both the successor relation and type?
Get the exact count and a concrete renaming, not just a yes/no answer.

Requires Python 3.10+ and only the standard library. Copy
`orbit_relabel.py` into your project.

~~~pycon
>>> from orbit_relabel import relabel
>>> source = [1, 2, 3, 0]  # one four-cycle
>>> target = [2, 3, 1, 0]  # 0 -> 2 -> 1 -> 3 -> 0
>>> relabel(source, target)
(4, (0, 2, 1, 3))
>>> relabel(source, target, source_colors=[5, 9, 5, 9], target_colors=[5, 5, 9, 9])
(2, (0, 2, 1, 3))
>>> relabel(source, [1, 0, 3, 2])
(0, None)
>>> relabel([], [])
(1, ())

~~~

## Contract

Pass finite iterables of plain Python integers. Arrows must each permute
`range(n)` for their own length. Colors may be negative. A missing color
array means all zeros on that side. Non-integer entries (including booleans)
raise TypeError; malformed permutations and mismatched color lengths raise
ValueError. Two valid schedules with different sizes never match.

For an answer `(count, f)` with positive count, the tuple `f` is a bijection
from source vertices to target vertices satisfying
`f[source[i]] == target[f[i]]` and `source_colors[i] == target_colors[f[i]]`.
The chosen witness is deterministic but need not be lexicographically first.
Reversing a cycle is not an allowed shortcut: direction matters.

## Why the count is exact

Read the colors in successor order around each cycle. An arrow-preserving
map must match cycles with identical words up to rotation. Use the least
rotation as a dictionary key, scanning with two competing starts. For a
key appearing m times per side there are m! bijections of whole cycles.
Each matched pair admits s alignments, where s is the number of rotations
that preserve the word. A prefix-function scan finds its smallest repeating
block and hence s. Multiply m! times s to the power m across independent
groups. Matching in discovery order at the canonical starts gives a witness.

The algorithm uses expected linear dictionary and sequence work and linear
auxiliary storage in the number of vertices, apart from the cost of hashing
large integer labels and exact big-integer counting. It does not enumerate
renamings. With n identical isolated events the count alone is n!.

## Checks

Run `python -B -m unittest -q` and `python -B -m doctest README.md`.
Tests include all 29,523 nonempty ternary words through length nine,
480 seeded comparisons against exhaustive bijection enumeration, and a
case with 1,000 interchangeable two-cycles.
