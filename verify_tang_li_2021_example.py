"""Check a piecewise-linear example satisfying Theorem 2.1 of Tang-Li (2021).

This checks only the hypotheses of the cited sufficient theorem.
Existence of the continuous square root is the theorem's conclusion,
not a conclusion of this finite rational calculation.
"""
from fractions import Fraction as Q


KNOTS = [Q(k, 5) for k in range(6)]  # c0,...,c5; I=[0,1]
VALUES = [Q(3, 100), Q(8, 100), Q(1, 100), Q(15, 100), Q(0), Q(5, 100)]


def F(x):
    """Piecewise-linear continuous target on [0,1]."""
    for i in range(len(KNOTS) - 1):
        left, right = KNOTS[i], KNOTS[i + 1]
        if left <= x <= right:
            t = (x - left) / (right - left)
            return (1 - t) * VALUES[i] + t * VALUES[i + 1]
    raise ValueError(x)


def main():
    c0, c1, c2, c3, c4, c5 = KNOTS
    y0, y1, y2, y3, y4, y5 = VALUES
    # Consecutive slopes on the five laps.
    slopes = [(VALUES[i + 1] - VALUES[i]) / (KNOTS[i + 1] - KNOTS[i]) for i in range(5)]
    signs = [1 if s > 0 else -1 for s in slopes]
    assert signs == [1, -1, 1, -1, 1]
    # Interior knots with sign change are exactly the four forts.
    forts = [KNOTS[i] for i in range(1, 5) if signs[i - 1] != signs[i]]
    assert forts == [c1, c2, c3, c4]
    # Range lies inside the first lap, so the first lap covers the range.
    assert all(0 <= y <= c1 for y in VALUES)
    # Conditions (2.3) of Theorem 2.1.
    assert c0 < F(c2) < F(c0)
    assert F(c1) < F(c3) < c1
    # cu=c4 is the smallest point in {c4,c5} with F(cu)=c0.
    assert F(c4) == c0 and F(c5) != c0
    # c3 is a maximizer on [c0,c4].
    max_on_first_five_knots = max(VALUES[:5])
    assert max_on_first_five_knots == F(c3) == y3
    # (K_0^+) fails: F reaches c0 at c4, while neither endpoint of K is fixed.
    assert F(c4) == c0 and F(c0) != c0 and F(c1) != c1

    print("knots =", [str(x) for x in KNOTS])
    print("values =", [str(y) for y in VALUES])
    print("lap slope signs =", signs)
    print("forts =", [str(x) for x in forts])
    print("range subset K = [0, 1/5]: yes")
    print("condition (2.3): 0 < F(c2)=1/100 < F(c0)=3/100: yes")
    print("condition (2.3): F(c1)=2/25 < F(c3)=3/20 < c1=1/5: yes")
    print("cu=c4 with F(c4)=c0; F(c5)=1/20 != c0: yes")
    print("F(c3)=3/20 is maximum on [c0,c4]: yes")
    print("endpoint values F(c0)=3/100 != c0, F(c1)=2/25 != c1: yes")
    print("characteristic endpoints condition (K_0^+): fails")
    print("theorem_applicability_checks=PASS")


if __name__ == "__main__":
    main()
