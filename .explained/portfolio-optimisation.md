# Portfolio optimisation with DFS and KKT

[`optimise.ipynb`](../src/optimise.ipynb) looks for the mix with the highest estimated annual return under a risk cap. The weights must sum to 100% and be zero or higher, so there is no short selling. The notebook estimates each asset's return from its calendar-year returns and estimates annual covariance from daily returns on shared dates. It holds those inputs fixed while searching.

If `w` is the weight vector, `mu` the estimated returns, and `cov` the annual covariance, the expected return is `mu @ w` and annual variance is `w @ cov @ w`. The notebook's `sigma` parameter caps **variance**. Its square root is the corresponding maximum annual volatility.

## DFS finds candidate portfolios

**Depth-first search (DFS)** explores which holdings receive zero weight. The notebook first checks single-asset portfolios in descending order of expected return. A single holding can be optimal when the highest-return option fits within the cap.

If those checks fail, `re_trial()` starts with all holdings available. `solve_branch()` solves the return-maximisation equations for the current subset. When the equations give a holding a negative weight, the search creates a branch that fixes that holding's weight at zero and solves again with the remaining holdings. It tries the most negative weight first and follows that branch before trying alternatives. If a branch is infeasible or yields a candidate that fails the optimality checks, the search backtracks to another pending branch. A visited set prevents it from solving the same subset twice.

On an ordinary branch where the variance cap is binding, the calculation uses the inverse of the subset's covariance matrix and solves a quadratic for the budget multiplier `gamma`. It chooses a root with a positive risk multiplier `lambda_` and recovers the weights from those two multipliers. A cap below the subset's minimum variance rules out that branch. Equal estimated returns let the branch use its minimum-variance weights. Singular covariance or an exact minimum-variance boundary can make the branch equations unusable. If the search exhausts its branches without certifying a solution, it raises an error.

## KKT checks the whole portfolio

The **Karush–Kuhn–Tucker (KKT) conditions** test both feasibility and optimality. `check_kkt()` checks the budget, the variance cap, and the lower bound of zero on every weight. It also checks how much each holding adds at the margin after accounting for its contribution to portfolio risk. Holdings with positive weights must have the same risk-adjusted marginal value. A zero-weight holding may have a lower value. If its value is higher, leaving it out violates the optimality conditions.

In the code, those marginal values are `mu - 2 * lambda_ * (cov @ w)` and `gamma` is the common value for holdings with a positive weight. The multiplier for each holding's lower bound is `gamma` minus that holding's marginal value. The check requires the risk and lower-bound multipliers to be nonnegative and verifies that a constraint with room to spare has a zero multiplier. These conditions certify optimality for the model with positive semidefinite covariance, within the default numerical tolerance of `1e-7`.

The notebook's offline example uses estimated returns of **12%, 8%, and 2%**, variance `0.04` for each asset, and zero covariance between them. With a variance cap of `0.025`, weights of **75%, 25%, and 0%** pass the check. Change the third return to **10%** and the same weights still meet the budget and risk limits, but the third asset's risk-adjusted marginal value is now too high to leave it at zero. This is why the notebook checks against the full ticker list, including holdings excluded from the current branch.

## Outputs and offline use

The basic call `optimise_portfolio(tickers, sigma)` returns the weight column vector and the two multipliers, `lambda_` and `gamma`. Weights are in the original ticker order, including zeros. With `return_details=True`, the result also includes expected return, variance, volatility, KKT diagnostics and `search_history`. The history records which subsets were visited and their available diagnostics. The `dfs_kkt` certificate records that the returned allocation passed the full check, including when the initial single-asset check finds the solution.

Pass both `mu` and `cov` to use supplied estimates without downloading prices. Use decimal returns in `mu` and annual covariance in `cov`, both in the supplied ticker order. The notebook's **Offline demonstration** shows a complete example.

[Back to the user guide](../README.md)
