# Monte Carlo simulation and charts

[`monte_carlo.py`](../src/monte_carlo.py) runs 10,000 possible 10-year paths for a £7,000 starting portfolio by default. Each path repeats the same yearly calculation with fresh random draws.

## From prices to simulated values

1. **Align the data.** Download adjusted closes and keep dates shared by every included ticker. If a download is empty, the script skips the ticker and rescales the remaining weights to sum to 100%. It prints the date range it used.
2. **Estimate annual returns and risk.** Calculate the average daily return for each holding and scale it by 252. Build the annual covariance matrix from daily returns. Take the square roots of its diagonal to get the annual volatilities. These inputs are printed before the simulation runs.
3. **Generate related surprises.** `shock()` draws a standard normal number for each simulation, year and holding. A Cholesky decomposition factors the covariance matrix into `L @ L.T`. Multiplying the independent draws by `L.T` gives them the estimated covariance, so holdings can rise or fall together in a simulated year.
4. **Convert shocks into growth.** For each holding, the model subtracts half the annual variance from the estimated annual return to obtain the log-return drift. It adds the simulated shock and applies the exponential function to get a growth multiplier. A multiplier of `1.10` represents 10% growth.
5. **Rebalance and compound.** Each year's portfolio multiplier is the weighted average of its holdings' multipliers. Using the same weights every year models annual rebalancing. The script multiplies the starting value by the cumulative product of the annual multipliers, so each year's growth builds on the previous year's value.

## Read the output

| Output | What it shows |
| --- | --- |
| Fan chart | The median and central 50% and 90% ranges for each year, with 1,000 example paths by default. On the default logarithmic scale, equal vertical steps represent equal proportional changes. |
| Histogram | How often paths finish in each range. The top 1% is hidden from this panel for readability. The console still uses all paths. |
| Correlation heatmap | The historical correlation of every pair of included holdings. |
| Console summary | The 5th, 50th and 95th percentiles of ending values, the annualised growth rate of the median ending value and the fraction of paths that end below the starting amount. |

The 5th percentile is the value below which about 5% of simulated paths finish. That percentage describes the model given its historical inputs and assumptions. See the [limitations in the user guide](../README.md#limitations).
