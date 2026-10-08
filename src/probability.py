import numpy as np
from scipy.stats import norm

mu, sigma = 0.11180929, 0.09732612   # annual expected return and volatility (edit these)

def p_below(x_pct):
    """P(R < x), x given in percent."""
    return norm.cdf((x_pct / 100 - mu) / sigma)

## ---- Part 1: the probabilities you asked for ----
#print("Cumulative lower tail")
#for x in [-20, -15, -10, -5, 0]:
#    print(f"P(R < {x:>4}%)        = {p_below(x):7.3%}")
#
#print("\n5% bins from 0 to 100")
#for a in range(0, 100, 5):
#    b = a + 5
#    print(f"P({a:>3}% < R < {b:>3}%) = {p_below(b) - p_below(a):7.3%}")
#
#print(f"\nP(R > 100%)           = {1 - p_below(100):7.3%}")
#
## ---- Part 2: non-overlapping buckets for E(R) ----
edges = [-np.inf] + list(range(-20, 101, 5)) + [np.inf]   # in percent
total_p, er = 0, 0
print("\nDisjoint buckets (for E(R))")
for a, b in zip(edges[:-1], edges[1:]):
    za = -np.inf if a == -np.inf else (a / 100 - mu) / sigma
    zb = np.inf if b == np.inf else (b / 100 - mu) / sigma
    p = norm.cdf(zb) - norm.cdf(za)
    if p < 1e-12:
        continue
    cond_mean = mu + sigma * (norm.pdf(za) - norm.pdf(zb)) / p
    total_p += p
    er += p * cond_mean
    print(f"{a:>5} to {b:>5}: p = {p:7.3%}, avg return = {cond_mean:7.2%}")

print(f"\nSum of probabilities = {total_p:.4f}")
print(f"E(R) = {er:.4%}   (should match mu = {mu:.2%})")