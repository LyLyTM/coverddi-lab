import unittest
from fractions import Fraction as F
from math import sqrt

from coverddi_lab import (
    LLMS, METHODS, PAIRS, REGIMES, REGIME_ONLY_MCC,
    abstention_full_accuracy, accuracy, always_yes_f1,
    answered_accuracy_needed, balanced_accuracy_for_mcc, census_abstention,
    census_graded_four, census_prior_spread, chi_square, evaluations,
    expected_max_z, f1, factor_pairs, fisher_z_se, graded_four_regime,
    independent_within_regime_confusion, mcc, mcc_ci_fisher, mcc_squared,
    prevalence_for_always_yes_f1, prior_needed_for_mcc, regime_rule_confusion,
    regime_rule_count, rounding_interval, selective_risk_bounds,
    symmetric_mcc, two_regime_symmetric_mcc,
)


class TestHeadline(unittest.TestCase):
    def test_constants(self):
        self.assertEqual((PAIRS, REGIMES, METHODS, LLMS), (931, 4, 10, 5))
        self.assertEqual(REGIME_ONLY_MCC, F(543, 1000))
        self.assertEqual(REGIME_ONLY_MCC ** 2, F(294849, 1000000))

    def test_evaluations(self):
        self.assertEqual(evaluations(), (4655, 46550))
        self.assertEqual(METHODS * LLMS, 50)

    def test_factor_pairs(self):
        self.assertEqual(factor_pairs(), [1, 7, 19, 49, 133, 931])
        self.assertEqual(49 * 19, 931)


class TestMccCore(unittest.TestCase):
    def test_perfect_and_chance(self):
        self.assertEqual(mcc(50, 0, 0, 50), 1.0)
        self.assertEqual(mcc(25, 25, 25, 25), 0.0)
        self.assertEqual(mcc(0, 50, 50, 0), -1.0)

    def test_undefined_margin(self):
        self.assertIsNone(mcc_squared(10, 0, 5, 0))
        self.assertIsNone(mcc(10, 0, 5, 0))

    def test_exact_square(self):
        self.assertEqual(mcc_squared(2, 1, 1, 2), F(1, 9))
        self.assertAlmostEqual(mcc(2, 1, 1, 2), 1 / 3)

    def test_accuracy_f1(self):
        self.assertEqual(accuracy(3, 1, 1, 3), F(3, 4))
        self.assertEqual(f1(3, 1, 1), F(3, 4))


class TestRegimeRule(unittest.TestCase):
    def test_two_regime_mcc_is_2p_minus_1(self):
        conf = two_regime_symmetric_mcc(F(4, 5))
        self.assertEqual(conf, (F(2, 5), F(1, 10), F(1, 10), F(2, 5)))
        self.assertEqual(mcc_squared(*conf), F(9, 25))
        self.assertAlmostEqual(mcc(*conf), 0.6)

    def test_prior_needed_for_headline(self):
        p = prior_needed_for_mcc(REGIME_ONLY_MCC)
        self.assertEqual(p, F(1543, 2000))  # 0.7715
        self.assertAlmostEqual(mcc(*two_regime_symmetric_mcc(p)), 0.543)

    def test_graded_four_mcc_is_2d(self):
        for d, want in [(F(1, 10), 0.2), (F(1, 4), 0.5), (F(1, 3), 2 / 3)]:
            self.assertAlmostEqual(mcc(*graded_four_regime(d)), want)
        self.assertEqual(accuracy(*graded_four_regime(F(1, 4))), F(3, 4))

    def test_graded_priors_for_headline(self):
        d = REGIME_ONLY_MCC / 2
        priors = [F(1, 2) + d * k for k in (F(3, 2), F(1, 2), F(-1, 2), F(-3, 2))]
        self.assertEqual(priors[0], F(3629, 4000))   # 0.90725
        self.assertEqual(priors[3], F(371, 4000))    # 0.09275
        self.assertAlmostEqual(mcc(*graded_four_regime(d)), 0.543)

    def test_extreme_priors(self):
        conf = regime_rule_confusion([F(1, 4)] * 4, [F(1), F(1), F(0), F(0)],
                                     [1, 1, 0, 0])
        self.assertEqual(mcc(*conf), 1.0)
        conf = regime_rule_confusion([F(1, 4)] * 4,
                                     [F(1), F(1, 2), F(1, 2), F(0)], [1, 1, 0, 0])
        self.assertAlmostEqual(mcc(*conf), 0.5)
        self.assertEqual(accuracy(*conf), F(3, 4))

    def test_weighted_regimes_dilute(self):
        conf = regime_rule_confusion(
            [F(4, 10), F(3, 10), F(2, 10), F(1, 10)],
            [F(7, 8), F(5, 8), F(3, 8), F(1, 8)], [1, 1, 0, 0])
        self.assertEqual(conf, (F(43, 80), F(13, 80), F(7, 80), F(17, 80)))
        self.assertEqual(conf[0] + conf[2], F(5, 8))  # prevalence
        self.assertAlmostEqual(mcc(*conf), 0.4507, places=4)

    def test_rule_count(self):
        self.assertEqual(regime_rule_count(), 16)
        self.assertEqual(regime_rule_count() - 2, 14)  # nontrivial

    def test_independent_within_regime_still_pools(self):
        priors = [F(7, 8), F(5, 8), F(3, 8), F(1, 8)]
        conf = independent_within_regime_confusion([F(1, 4)] * 4, priors, priors)
        self.assertEqual(conf, (F(21, 64), F(11, 64), F(11, 64), F(21, 64)))
        self.assertEqual(mcc_squared(*conf), F(25, 256))
        self.assertAlmostEqual(mcc(*conf), 0.3125)


class TestBaselines(unittest.TestCase):
    def test_always_yes_f1(self):
        self.assertEqual(always_yes_f1(F(1, 2)), F(2, 3))
        self.assertEqual(always_yes_f1(F(7, 10)), F(14, 17))
        self.assertEqual(always_yes_f1(F(4, 5)), F(8, 9))

    def test_always_yes_inverse(self):
        self.assertEqual(prevalence_for_always_yes_f1(F(2, 3)), F(1, 2))
        self.assertEqual(prevalence_for_always_yes_f1(F(864, 1000)), F(54, 71))

    def test_symmetric_mcc_depends_on_prevalence(self):
        s = F(4, 5)
        self.assertAlmostEqual(sqrt(float(symmetric_mcc(F(1, 2), s))), 0.6)
        self.assertAlmostEqual(sqrt(float(symmetric_mcc(F(1, 4), s))),
                               0.5447, places=4)
        self.assertAlmostEqual(sqrt(float(symmetric_mcc(F(1, 10), s))),
                               0.4104, places=4)
        # symmetric in pi <-> 1-pi
        self.assertEqual(symmetric_mcc(F(1, 4), s), symmetric_mcc(F(3, 4), s))

    def test_balanced_accuracy(self):
        self.assertEqual(balanced_accuracy_for_mcc(REGIME_ONLY_MCC),
                         F(1543, 2000))


class TestAbstention(unittest.TestCase):
    def test_full_accuracy_product(self):
        self.assertEqual(abstention_full_accuracy(F(1, 2), F(9, 10)), F(9, 20))
        self.assertLess(abstention_full_accuracy(F(1, 2), F(9, 10)), F(1, 2))

    def test_answered_needed(self):
        self.assertEqual(answered_accuracy_needed(F(3, 5), F(3, 5)), 1)
        self.assertGreater(answered_accuracy_needed(F(1, 2), F(3, 5)), 1)

    def test_risk_bounds(self):
        self.assertEqual(selective_risk_bounds(F(1, 2), F(1, 10)),
                         (F(1, 20), F(11, 20)))


class TestInference(unittest.TestCase):
    def test_rounding_interval(self):
        lo, hi = rounding_interval(REGIME_ONLY_MCC)
        self.assertEqual((lo, hi), (F(217, 400), F(1087, 2000)))
        self.assertEqual(prior_needed_for_mcc(lo), F(617, 800))
        self.assertEqual(prior_needed_for_mcc(hi), F(3087, 4000))

    def test_chi_square(self):
        self.assertEqual(chi_square(REGIME_ONLY_MCC, 931),
                         F(274504419, 1000000))

    def test_fisher_ci(self):
        lo, hi = mcc_ci_fisher(REGIME_ONLY_MCC, 931)
        self.assertAlmostEqual(lo, 0.496, places=3)
        self.assertAlmostEqual(hi, 0.587, places=3)
        lo2, hi2 = mcc_ci_fisher(REGIME_ONLY_MCC, 233)
        self.assertLess(lo2, lo)
        self.assertGreater(hi2, hi)
        self.assertAlmostEqual(fisher_z_se(931), 0.03283, places=5)

    def test_winners_curse_scale(self):
        self.assertAlmostEqual(expected_max_z(50), 2.797, places=3)


class TestCensus(unittest.TestCase):
    def test_census_prior_spread(self):
        self.assertEqual(census_prior_spread(), (10, 21))
        self.assertEqual(census_prior_spread(100), (46, 101))

    def test_census_graded_four(self):
        self.assertEqual(census_graded_four(), (6, 31))
        self.assertEqual(census_graded_four(90), (17, 91))

    def test_census_abstention(self):
        self.assertEqual(census_abstention(), (19, 110))

    def test_simpson_accuracy_reversal(self):
        # A beats B in each regime (9/10>8/10, 6/10>5/10) yet loses pooled
        # when the two methods answer different regime mixes.
        self.assertGreater(F(9, 10), F(8, 10))
        self.assertGreater(F(6, 10), F(5, 10))
        self.assertEqual(F(9 + 60, 10 + 100), F(69, 110))
        self.assertEqual(F(80 + 5, 100 + 10), F(17, 22))
        self.assertLess(F(69, 110), F(17, 22))


if __name__ == "__main__":
    unittest.main()
