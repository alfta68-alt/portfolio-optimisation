# Revised optimisation change report

## Requested revision

Removed `solve_long_only`, `solve_problem`, `load_portfolio_data`, `validate_inputs` and the CVXPY dependency. Restored the original `get_data` yearly-return estimates, `covariance_matrix(build_price_table(...), method="daily")`, matrix inverse, A/B/C quantities, quadratic gamma roots, positive lambda selection and weight equation.

The data-loading statements now sit inside `optimise_portfolio`, as in the original notebook. Original means and covariance are retained throughout the search. Covariance rows and columns are ordered by tickers. The input-validation layer and covariance eigenvalue adjustments are removed.

## Additions retained

Separate functions provide branch calculation, KKT checking, DFS backtracking and result display. The search preserves the ticker list, records parent nodes and diagnostics, avoids duplicate subsets and restores excluded assets through backtracking. The original return tuple remains available. An optional detailed result contains the full weight vector and search history.

The existing `test_kkt` name remains as a wrapper for `check_kkt`. Every successful result passes budget, variance, long-only and multiplier checks, with absolute tolerance `1e-7`. Eta is recovered from stationarity. Means and covariance can be supplied together for offline use.

Single-asset candidates are checked first for slack-risk optima. Equal-return branches use minimum-variance weights with lambda zero. The most-negative-first DFS continues for ordinary branches. There is no default node limit; an explicit limit stops with an error if no certificate was found.

## Supported scope

The notebook uses the original inverse-based method and assumes valid inputs. Singular covariance and the exact minimum-variance boundary can prevent the original equations from producing a solution. Such branches are recorded as unsupported; other pending branches are tried. If the search finishes without a certified solution, it raises an explicit error. Infeasible branches are skipped. No alternate optimiser is invoked.

The previous daily-mean estimation change is reverted. The README now explains only the equations used by the revised notebook and preserves its older content. The report, tests and review bundle supersede the previous convex-fallback version.

## Verification

All offline checks passed against the revised notebook functions. They include the known 75%/25%/0% example, individual KKT failures, the original data-helper entry point with controlled outputs, preserved ticker order, and a fixed regression where DFS backtracks after a feasible branch fails KKT. Sixty random problems agree with independent SciPy SLSQP results, with maximum expected-return difference `9.48e-11`.

Live Yahoo downloads remain unverified. No actual-ticker allocation is claimed. Original helper defaults and quoted currencies remain in use. Very small numerical negative weights can pass within tolerance.

## Approval status

The GitHub notebook was rechecked and still has blob SHA `e22a779a522ebc141c501883d0778438dfcf20a5`. The user approved publishing the revised code and README on 13 November 2026. This report accompanies the approved changes.
