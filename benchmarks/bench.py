"""Print the tables behind the README findings. Stdlib only."""
import sys
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coverddi_lab import (  # noqa: E402
    REGIME_ONLY_MCC, abstention_full_accuracy, accuracy, always_yes_f1,
    census_abstention, census_graded_four, census_prior_spread, chi_square,
    evaluations, expected_max_z, graded_four_regime,
    independent_within_regime_confusion, mcc, mcc_ci_fisher,
    prior_needed_for_mcc, regime_rule_confusion, selective_risk_bounds,
    symmetric_mcc, two_regime_symmetric_mcc,
)


def table(title, rows):
    print(f"\n## {title}")
    for row in rows:
        print("  " + " | ".join(str(x) for x in row))


table("1. Two symmetric regimes: regime-only MCC = 2p-1 exactly",
      [(f"p={float(p):.4f}", f"MCC={mcc(*two_regime_symmetric_mcc(p)):.3f}",
        f"acc={float(accuracy(*two_regime_symmetric_mcc(p))):.3f}")
       for p in [F(1, 2), F(3, 5), F(7, 10), prior_needed_for_mcc(REGIME_ONLY_MCC),
                 F(4, 5), F(9, 10), F(1)]])

table("2. Four graded regimes (equal weights): MCC = 2d, acc = 1/2 + d",
      [(f"d={float(d):.4f}",
        "priors=" + ",".join(f"{float(F(1,2)+d*k):.3f}"
                             for k in (F(3, 2), F(1, 2), F(-1, 2), F(-3, 2))),
        f"MCC={mcc(*graded_four_regime(d)):.3f}",
        f"acc={float(accuracy(*graded_four_regime(d))):.3f}")
       for d in [F(0), F(1, 10), F(1, 5), F(1, 4), REGIME_ONLY_MCC / 2,
                 F(3, 10), F(1, 3)]])

priors = [F(7, 8), F(5, 8), F(3, 8), F(1, 8)]
table("3. Zero within-regime discrimination, pooled MCC still appears",
      [("regime rule (deterministic)",
        f"MCC={mcc(*regime_rule_confusion([F(1,4)]*4, priors, [1,1,0,0])):.4f}"),
       ("independent coin, pred rate = prior",
        f"MCC={mcc(*independent_within_regime_confusion([F(1,4)]*4, priors, priors)):.4f}"),
       ("independent coin, pred rate = 1/2",
        f"MCC={mcc(*independent_within_regime_confusion([F(1,4)]*4, priors, [F(1,2)]*4)):.4f}")])

table("4. Always-YES F1 = 2pi/(1+pi) (no discrimination at all)",
      [(f"prevalence={float(pi):.2f}", f"F1={float(always_yes_f1(pi)):.4f}")
       for pi in [F(1, 4), F(1, 2), F(3, 5), F(7, 10), F(4, 5), F(9, 10)]])

table("5. Same sens=spec=0.8, MCC moves with prevalence alone",
      [(f"prevalence={float(pi):.2f}",
        f"MCC={sqrt(float(symmetric_mcc(pi, F(4,5)))):.4f}")
       for pi in [F(1, 20), F(1, 10), F(1, 4), F(1, 2), F(3, 4), F(9, 10)]])

table("6. Abstention: answered accuracy vs abstention-as-error accuracy",
      [(f"coverage={float(c):.1f}", "answered acc=0.90",
        f"full={float(abstention_full_accuracy(c, F(9,10))):.3f}",
        "forced-answer error in "
        f"[{float(selective_risk_bounds(c, F(1,10))[0]):.2f}, "
        f"{float(selective_risk_bounds(c, F(1,10))[1]):.2f}]")
       for c in [F(1, 10), F(3, 10), F(1, 2), F(7, 10), F(9, 10), F(1)]])

table("7. Inference around MCC 0.543 (held-out n unknown from abstract)",
      [(f"n={n}", f"chi2={float(chi_square(REGIME_ONLY_MCC, n)):.1f}",
        f"Fisher95=[{mcc_ci_fisher(REGIME_ONLY_MCC, n)[0]:.3f}, "
        f"{mcc_ci_fisher(REGIME_ONLY_MCC, n)[1]:.3f}]")
       for n in [100, 233, 466, 931]])

table("8. Census + scale",
      [("two-regime grid reaching MCC>=0.543", census_prior_spread(100)),
       ("graded four-regime grid reaching MCC>=0.543", census_graded_four(90)),
       ("abstention grid beating 1/2 full accuracy", census_abstention()),
       ("evaluations per method / all methods", evaluations()),
       ("method x LLM cells", 50),
       ("E[max z] over 50 cells ~", f"{expected_max_z(50):.3f}")])
