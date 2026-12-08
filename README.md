# Portfolio Tracker

Portfolio Tracker is a Python project for exploring investment portfolios with historical market data. It can simulate a fixed allocation over time or calculate an allocation that maximises estimated return under a risk limit.

## Setup

From the repository root, install the dependencies with Python 3. The optimiser runs in a Jupyter notebook. A live run of either workflow needs internet access to download prices from Yahoo Finance.

```sh
python -m pip install numpy pandas yfinance matplotlib jupyter
```

On Windows, use `py` in place of `python` if your installation uses the Python launcher.

## Simulate a portfolio

1. Set the tickers and their matching percentage weights in [`src/getData.py`](src/getData.py). Keep the lists in the same order and give the portfolio a positive total weight. The script normalises the weights to 100%.
2. Set `START_VALUE` in [`src/monte_carlo.py`](src/monte_carlo.py) and the simulation count and horizon in `shock()` in `getData.py` if desired. The defaults are £7,000, 10,000 paths and 10 years. Set `SEED` to an integer to repeat the random draws with the same inputs.
3. Run `python src/monte_carlo.py` from the repository root. The script prints its historical inputs and simulated results, saves `monte_carlo_results.png` in the current directory and opens the plot if a graphical backend is available.

The chart shows the range of simulated values by year, the distribution of ending values and the historical correlations between holdings.

## Optimise an allocation

1. Open [`optimise.ipynb`](src/optimise.ipynb). Set its ticker list and annual variance cap `sigma` in the first code cell. Variance is volatility squared, so the default `0.025` corresponds to about 15.81% annual volatility.
2. Run the cells in order. The live example reports tickers with missing or insufficient Yahoo Finance data and calculates weights for the remaining tickers. It also prints the expected annual return, annual variance, annual volatility and the optimality check. The simulation reads its own weights from `getData.py`. Copy any weights you want to simulate into that file and match them to the ticker order.

For an offline example, run the notebook's imports and function definitions, skip the live-data cell and run the **Offline demonstration** at the bottom. It supplies its own returns and covariance matrix.

## Limitations

- **Past returns do not indicate future gains.** Both workflows estimate inputs from historical prices. The simulated percentiles and the optimiser's expected returns describe the model and depend on the chosen data window.
- **History may be short.** Covariance and the simulator's return estimates use dates shared by all included tickers. A newer listing or gaps in downloaded prices can shorten that history. Even a zero-weight ticker can affect this if it remains in the simulator's ticker list. The download window is set in `get_stock_data()`, with the end date excluded.
- **Risk changes over time.** The simulator assumes the same estimated returns, volatility and correlations each year, with independent draws across years and normally distributed log-return shocks. This can understate the chance of extreme moves and sustained downturns.
- **The model simplifies investing costs and cash flows.** It assumes annual rebalancing at no cost and omits fees, taxes, inflation, contributions and withdrawals. Prices are used in their quoted currencies without modelling exchange rates, even though the charts use the pound symbol.
- **The calculations need usable price data and covariance.** The live optimiser skips the calculation if no tickers remain or they have fewer than three shared closing-price observations. It may fail when the variance cap is infeasible, covariance is singular, or the cap hits a numerical boundary. The simulator's Cholesky calculation needs a positive-definite covariance matrix.

## How the features work

- [Historical prices, returns and risk estimates](.explained/market-data.md)
- [Monte Carlo simulation and charts](.explained/monte-carlo.md)
- [Portfolio optimisation with DFS and KKT](.explained/portfolio-optimisation.md)
