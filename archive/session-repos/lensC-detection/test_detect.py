"""Small independent checks of the vectorized statistics and their calibration."""
import itertools
import math
import unittest

import numpy as np
from scipy.stats import binomtest

import detect as d
import planted


class TestStatistics(unittest.TestCase):
    def test_bit_statistics(self):
        for n in (2, 14, 16, 18, 32, 38, 126, 128, 202, 4096):
            y = planted.contexts(n, 62)
            # Include long constant spans crossing several packed words.
            y[n // 4:, 0] = 0
            y[:, 1] = 255
            y[:n // 2, 2] = 31
            y[:, 3] = np.arange(n) % 2
            x = np.unpackbits(y, axis=1, bitorder='little')
            result = d.t1(y)
            np.testing.assert_array_equal(result['ones'], x.sum(axis=0))
            p = binomtest(int(x[:, result['bit']].sum()), n).pvalue
            self.assertAlmostEqual(result['p'], min(1., 256*p))
            signs = 1 - 2 * x.astype(float)
            lag = np.mean(signs[1:] * signs[:-1], axis=0)
            pair = np.mean(signs[:n//2] * signs[n//2:], axis=0)
            for k, corr in [('lag', lag), ('cross', pair)]:
                s = d.t5(y)[k]
                self.assertAlmostEqual(corr[s['bit']], s['stat'])
                self.assertAlmostEqual(max(abs(corr)), abs(s['stat']))
            longest = [max(np.diff(np.r_[0, np.flatnonzero(a[:-1] != a[1:])+1, n]))
                       for a in x.T]
            np.testing.assert_array_equal(d.t6(y)['lengths'], longest)

    def test_nonconstant_dependence(self):
        y = planted.contexts(512, 11)
        x = np.unpackbits(y, axis=1, bitorder='little')
        comparisons = [('lag', x[1:] ^ x[:-1]), ('cross', x[:256] ^ x[256:])]
        for key, vals in comparisons:
            counts = vals.sum(axis=0, dtype=int)
            bit = np.abs(2 * counts - len(vals)).argmax()
            result = d.t5(y)[key]
            self.assertEqual(result['bit'], bit)
            p = binomtest(counts[bit], len(vals)).pvalue
            self.assertAlmostEqual(result['p'], min(1., 256*p))
        y[256:] = y[:256]
        self.assertEqual(d.t5(y)['cross']['stat'], 1.)
        y[:, 0] = np.arange(len(y)) % 2
        self.assertEqual(d.t5(y)['lag']['stat'], -1.)

    def test_fourth_moment(self):
        # Enumerate the exact null for a tiny alphabet and compare the bound.
        n, k = 6, 3
        values = []
        for data in itertools.product(range(k), repeat=n):
            counts = np.bincount(data, minlength=k)
            chi, p = d._pearson(n, k, counts)
            self.assertAlmostEqual(chi, sum((counts - n/k)**2) * k/n)
            values.append(chi - (k - 1))
        self.assertAlmostEqual(p, np.mean(np.array(values)**4) / values[-1]**4)

    def test_fwht(self):
        counts = np.random.default_rng(5).integers(12, size=(64, 64))
        indices = np.arange(64)
        signs = 1 - 2 * (np.bitwise_count(indices[:, None] & indices) % 2).astype(int)
        np.testing.assert_array_equal(d.fwht(counts), signs @ counts @ signs)
        c = planted.contexts(1024, 73)
        y = planted.contexts(1024, 39)
        parity = np.bitwise_count(c[:, 2] & 21) ^ np.bitwise_count(y[:, 2] & 7)
        y[:, 2] ^= parity & 1
        self.assertEqual(d.t3(c, y)['witness'], [2, 7, 2, 21, 1024])

    def test_birthday_threshold(self):
        n = math.isqrt(60 * 2**256)
        self.assertLess(d.collision_p(n, 48), d.LEVEL)
        self.assertGreater(d.collision_p(n, 47), d.LEVEL)

    def test_run_threshold(self):
        y = planted.contexts(4096, 12)
        y[:30, 4] |= 1
        self.assertTrue(d.t6(y)['reject'])
        self.assertFalse(d.t1(y)['reject'])

    def test_ties(self):
        y = planted.contexts(100, 4)
        y[:, :8] = 0
        self.assertEqual(d.t4(y)['distinct'], 100)
        y[:4] = y[0]
        y[5:7] = y[4]
        s = d.t4(y)
        self.assertEqual((s['stat'], s['distinct']), (9, 95))
        size = s['occupancy']
        self.assertAlmostEqual(size * (1 - (1 - 1 / size)**100), 95)

    def test_round_effects(self):
        c = planted.contexts(4096, 59)
        for r in range(1, 5):
            s = d.suite(c, planted.g2(c, r))
            self.assertEqual(s['T6']['constant'], 64*(4-r))
            self.assertEqual(s['T3']['bias'], .5)
            self.assertTrue(s['T2']['reject'])


if __name__ == '__main__':
    unittest.main()
