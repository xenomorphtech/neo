import hashlib
import random
import unittest

import numpy as np

from planted import contexts, g0, g1, g2, sha256


class HashTests(unittest.TestCase):
    def test_scalar(self):
        rng = random.Random(719)
        for size in range(201):
            msg = rng.randbytes(size)
            self.assertEqual(sha256(msg), hashlib.sha256(msg).digest(), size)

    def test_batch(self):
        c = contexts(42, 19)
        for rounds, altered in [(r, False) for r in (1, 2, 3, 4, 64)] + [(64, True)]:
            expected = [sha256(row.tobytes() + (i % 21).to_bytes(8, 'big'),
                               rounds, altered) for i, row in enumerate(c)]
            self.assertEqual(g2(c, rounds, altered).tobytes(), b''.join(expected))
        np.testing.assert_array_equal(g2(c, 64), g0(c))
        self.assertFalse(np.array_equal(g2(c, 64, True), g0(c)))

    def test_overwrite(self):
        c = contexts(16384, 7)
        y = g1(c, 7)
        self.assertLess(abs(np.mean((y[:, 0] ^ c[:, 0]) & 1) - 0.125), .015)
        self.assertLessEqual(int((y ^ g0(c)).max()), 1)


if __name__ == '__main__':
    unittest.main()
