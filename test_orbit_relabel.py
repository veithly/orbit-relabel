from itertools import permutations, product
from math import factorial
import random
import unittest

from orbit_relabel import _rotation, _stabilizer, relabel


def valid(s, t, x, y, f):
    return (sorted(f) == list(range(len(t)))
            and all(f[s[i]] == t[f[i]] and x[i] == y[f[i]]
                    for i in range(len(s))))


class TestRelabel(unittest.TestCase):
    def test_against_brute_force(self):
        rng = random.Random(903)
        cases = 0
        for n in range(8):
            for _ in range(30):
                vertices = list(range(n))
                s, t = rng.sample(vertices, n), rng.sample(vertices, n)
                x = rng.choices(range(3), k=n)
                y = rng.choices(range(3), k=n)
                h = rng.sample(vertices, n)
                s1, y1 = [0] * n, [0] * n
                for v in vertices:
                    s1[h[v]], y1[h[v]] = h[s[v]], x[v]
                for dst, colors in ((t, y), (s1, y1)):
                    count, f = relabel(s, dst, source_colors=x, target_colors=colors)
                    brute = sum(valid(s, dst, x, colors, g) for g in permutations(vertices))
                    self.assertEqual(count, brute)
                    self.assertIs(f is None, brute == 0)
                    if brute:
                        self.assertTrue(valid(s, dst, x, colors, f))
                    cases += 1
        self.assertEqual(cases, 480)

    def test_period_and_orientation(self):
        a = [1, 2, 3, 0]
        self.assertEqual(relabel(a, a, source_colors=[1, 2, 1, 2],
                                 target_colors=[2, 1, 2, 1])[0], 2)
        self.assertEqual(relabel(a, a, source_colors=[0, 1, 2, 3],
                                 target_colors=[0, 3, 2, 1]), (0, None))

    def test_all_small_words(self):
        for n in range(1, 10):
            for w in product(range(3), repeat=n):
                rotations = [w[i:] + w[:i] for i in range(n)]
                self.assertEqual(rotations[_rotation(w)], min(rotations))
                self.assertEqual(_stabilizer(w), rotations.count(w))

    def test_many_copies(self):
        a = [i ^ 1 for i in range(2000)]
        self.assertEqual(relabel(a, iter(a)), (factorial(1000) * 2**1000, tuple(range(2000))))
        self.assertEqual(relabel([], []), (1, ()))
        self.assertEqual(relabel([0], []), (0, None))
        self.assertEqual(relabel([1, 0, 2, 3, 4, 5], [1, 0, 3, 2, 4, 5]), (0, None))

    def test_validation(self):
        for a in ([0, 0], [1, 2], [-1]):
            with self.assertRaises(ValueError):
                relabel(a, [])
        for a in ([False], [0.0], ["0"]):
            with self.assertRaises(TypeError):
                relabel(a, [0])
        with self.assertRaises(TypeError):
            relabel([0], [0], source_colors=[False])
        with self.assertRaises(ValueError):
            relabel([], [], target_colors=[0])


if __name__ == "__main__":
    unittest.main()
