"""Exact toy models around the headline numbers of COVER-DDI
(arXiv:2612.40359): a 931-pair label-audited benchmark over four DrugBank
coverage regimes, ten methods, five LLMs, and a regime-only rule reaching
held-out MCC 0.543.

Only the abstract was read. Nothing here reproduces the benchmark, the
methods, the LLMs or the paper's measurements; every model below is a
self-built formalisation of what the headline numbers alone imply.
Exact rational arithmetic (Fraction) wherever the algebra allows it.
"""

from fractions import Fraction
from math import atanh, exp, log, sqrt

F = Fraction

# Headline numbers from the abstract.
PAIRS = 931
REGIMES = 4
METHODS = 10
LLMS = 5
REGIME_ONLY_MCC = F(543, 1000)


# ---------------------------------------------------------------- MCC core
def mcc_squared(tp, fp, fn, tn):
    """Exact MCC^2 for a confusion quadruple (ints or Fractions)."""
    tp, fp, fn, tn = F(tp), F(fp), F(fn), F(tn)
    num = (tp * tn - fp * fn) ** 2
    den = (tp + fp) * (tp + fn) * (tn + fp) * (tn + fn)
    if den == 0:
        return None  # MCC undefined (a margin is empty)
    return num / den


def mcc(tp, fp, fn, tn):
    """Signed MCC as float; None when undefined."""
    sq = mcc_squared(tp, fp, fn, tn)
    if sq is None:
        return None
    sign = 1 if F(tp) * F(tn) >= F(fp) * F(fn) else -1
    return sign * sqrt(float(sq))


def accuracy(tp, fp, fn, tn):
    tp, fp, fn, tn = F(tp), F(fp), F(fn), F(tn)
    return (tp + tn) / (tp + fp + fn + tn)


def f1(tp, fp, fn):
    tp, fp, fn = F(tp), F(fp), F(fn)
    return 2 * tp / (2 * tp + fp + fn)


# ------------------------------------------------- regime-only rule algebra
def regime_rule_confusion(weights, priors, preds):
    """Normalised confusion of a rule that predicts per regime only.

    weights: regime shares (sum 1); priors: P(label=1 | regime);
    preds: 0/1 prediction issued for every pair in the regime.
    Returns (tp, fp, fn, tn) as exact Fractions summing to 1.
    Within every regime this rule has zero discrimination by construction.
    """
    tp = fp = fn = tn = F(0)
    for w, p, d in zip(weights, priors, preds):
        w, p = F(w), F(p)
        if d:
            tp += w * p
            fp += w * (1 - p)
        else:
            fn += w * p
            tn += w * (1 - p)
    return tp, fp, fn, tn


def two_regime_symmetric_mcc(p):
    """Two equal regimes with priors p and 1-p, predict the majority label.

    MCC collapses to exactly 2p - 1: the whole headline can be prior spread.
    """
    p = F(p)
    conf = regime_rule_confusion([F(1, 2)] * 2, [p, 1 - p], [1, 0])
    return conf


def prior_needed_for_mcc(m):
    """Symmetric two-regime prior p with 2p - 1 = m."""
    return (1 + F(m)) / 2


def graded_four_regime(d):
    """Four equal regimes, priors 1/2 + d*(3/2, 1/2, -1/2, -3/2),
    predict positive on the top two. Returns normalised confusion."""
    d = F(d)
    priors = [F(1, 2) + d * k for k in (F(3, 2), F(1, 2), F(-1, 2), F(-3, 2))]
    return regime_rule_confusion([F(1, 4)] * 4, priors, [1, 1, 0, 0])


def independent_within_regime_confusion(weights, priors, pred_rates):
    """Predictor independent of the label inside each regime (within-regime
    MCC exactly 0 wherever defined) but with regime-dependent positive rate.
    Pooling still manufactures MCC out of the prior spread alone."""
    tp = fp = fn = tn = F(0)
    for w, p, r in zip(weights, priors, pred_rates):
        w, p, r = F(w), F(p), F(r)
        tp += w * p * r
        fp += w * (1 - p) * r
        fn += w * p * (1 - r)
        tn += w * (1 - p) * (1 - r)
    return tp, fp, fn, tn


def regime_rule_count(regimes=REGIMES):
    """Distinct deterministic regime-only rules: 2^regimes (incl. trivial)."""
    return 2 ** regimes


# ------------------------------------------------------- baselines / priors
def always_yes_f1(prevalence):
    """F1 of predicting interaction for every pair: 2pi/(1+pi)."""
    pi = F(prevalence)
    return 2 * pi / (1 + pi)


def prevalence_for_always_yes_f1(target):
    """Invert always-YES F1: pi = f/(2-f)."""
    f = F(target)
    return f / (2 - f)


def symmetric_mcc(prevalence, sens_spec):
    """MCC when sensitivity = specificity = s at prevalence pi.
    Returns exact MCC^2 and the sign-carrying numerator factor."""
    pi, s = F(prevalence), F(sens_spec)
    tp, fn = pi * s, pi * (1 - s)
    tn, fp = (1 - pi) * s, (1 - pi) * (1 - s)
    return mcc_squared(tp, fp, fn, tn)


def balanced_accuracy_for_mcc(m):
    """Balanced classes + symmetric errors: accuracy = (1+MCC)/2 exactly."""
    return (1 + F(m)) / 2


# ------------------------------------------------------------- abstention
def abstention_full_accuracy(coverage, answered_accuracy):
    """Abstention-as-error accuracy = coverage * answered accuracy."""
    return F(coverage) * F(answered_accuracy)


def answered_accuracy_needed(coverage, full_target):
    return F(full_target) / F(coverage)


def selective_risk_bounds(coverage, answered_error):
    """Full-set error if abstentions were forced to answer: between
    coverage*answered_error (all abstentions would be right) and that
    plus (1-coverage) (all wrong). Exact interval."""
    c, e = F(coverage), F(answered_error)
    return c * e, c * e + (1 - c)


# ------------------------------------------------- inference around 0.543
def rounding_interval(m, digits=3):
    """Interval of true values rounding to m at `digits` decimals."""
    half = F(1, 2 * 10 ** digits)
    return F(m) - half, F(m) + half


def chi_square(m, n):
    """For a 2x2 table chi^2 = n * MCC^2 (MCC is the phi coefficient)."""
    return F(n) * F(m) ** 2


def fisher_z_se(n):
    """SE of atanh(MCC) ~ 1/sqrt(n-3) under the correlation analogy."""
    return 1.0 / sqrt(n - 3)


def mcc_ci_fisher(m, n, z=1.959964):
    centre, half = atanh(float(m)), z * fisher_z_se(n)
    lo, hi = centre - half, centre + half
    return (exp(2 * lo) - 1) / (exp(2 * lo) + 1), (exp(2 * hi) - 1) / (exp(2 * hi) + 1)


def evaluations(pairs=PAIRS, llms=LLMS, methods=METHODS):
    """Pair x LLM evaluations per method, and across all methods."""
    return pairs * llms, pairs * llms * methods


def expected_max_z(cells):
    """Rough E[max of `cells` iid standard normals] ~ sqrt(2 ln cells):
    the winner's-curse scale when the best of many cells is headlined."""
    return sqrt(2 * log(cells))


def factor_pairs(n=PAIRS):
    """Divisors of the pair count (exact split arithmetic)."""
    return [d for d in range(1, n + 1) if n % d == 0]


# ------------------------------------------------------------------ census
def census_prior_spread(steps=20):
    """Two symmetric regimes, p = 1/2 + k/(2*steps): share of the grid whose
    zero-discrimination regime rule already reaches MCC >= 0.543."""
    hits = total = 0
    for k in range(steps + 1):
        p = F(1, 2) + F(k, 2 * steps)
        total += 1
        if 2 * p - 1 >= REGIME_ONLY_MCC:
            hits += 1
    return hits, total


def census_graded_four(steps=30):
    """Graded four-regime priors, d = k/(3*steps) keeping priors in [0,1]:
    share reaching MCC >= 0.543 with zero within-regime discrimination."""
    hits = total = 0
    for k in range(steps + 1):
        d = F(k, 3 * steps)
        conf = graded_four_regime(d)
        val = mcc(*conf)
        total += 1
        if val is not None and val >= float(REGIME_ONLY_MCC):
            hits += 1
    return hits, total


def census_abstention(steps=10):
    """Coverage x answered-accuracy grid: share where abstention-as-error
    accuracy still beats a coin-flip full-set accuracy of 1/2."""
    hits = total = 0
    for i in range(1, steps + 1):
        for j in range(steps + 1):
            c, a = F(i, steps), F(j, steps)
            total += 1
            if abstention_full_accuracy(c, a) > F(1, 2):
                hits += 1
    return hits, total
