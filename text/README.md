# Portfolio Monte Carlo Simulation: Plain-English Guide

This guide explains `monte_carlo.py` (the simulation and chart) and every borrowed tool (from the libraries pandas, numpy, yfinance and matplotlib) it uses. It is written so you don't need to be an engineer to follow it.

---

## 1. What does this do?

You hold a mix of investments (a global fund, Meta, Nvidia, etc.). Nobody knows what they'll be worth in 30 years, but history tells us two useful things about each one:

1. **How much it grew on average** (the *average return*).
2. **How bumpy the ride was** (the *volatility*), and **which holdings tend to bump together** (the *correlation*).

A **Monte Carlo simulation** uses those facts to "roll dice" thousands of times. Each roll plays out one possible 30-year future. Do that 10,000 times and you get a *spread* of futures: some great, some poor, most in the middle. That spread is more honest than a single "you'll have £X" number.

The script then draws a chart with three pictures:

| Panel | What it shows |
|---|---|
| **Top (fan chart)** | The range of possible portfolio values year by year. The dark line is the middle outcome; the shaded bands cover most of the futures. |
| **Bottom left (histogram)** | How many of the 10,000 futures ended at each final value after 30 years. |
| **Bottom right (heatmap)** | How closely each pair of holdings moves together. Red = move together, blue = move opposite, grey = unrelated. |

---

## 2. How to run it

1. Put `getData.py` and `monte_carlo.py` in the **same folder**.
2. Install the libraries once (in a terminal): `pip install numpy pandas yfinance matplotlib`
3. Make the one small fix in section 3 below.
4. Run: `python monte_carlo.py`

It prints a summary table, prints the headline results, saves `monte_carlo_results.png`, and opens the chart.

---

## 3. One required fix in `getData.py`

Your `shock()` function builds the correlated random numbers, but its last line is `shocks = Z @ L.T` and then it ends without **handing the result back**. In programming, a function only gives something back if it says `return`. Add this as the very last line inside `shock()`:

```python
    return shocks
```

Without it, `monte_carlo.py` stops with a message telling you the same thing.

Two smaller notes, which don't break anything:
- `shock(cov, method="yearly")` has a `method` setting that nothing uses. It's harmless.
- `get_data()` calculates a summary table but never returns it (no `return summary`). The simulation script doesn't need it, so it is left alone.

---

## 4. The big picture, step by step

1. **Download** price history for each holding.
2. **Measure** each holding's average yearly return and volatility, and how the holdings move together.
3. **Generate** 10,000 × 30 years of random "surprises" for every holding, but arranged so they move together in the same way the real ones historically did.
4. **Combine** the surprises with the average growth to get each holding's return in each simulated year.
5. **Blend** the holdings using your weights (50% global fund, 10% Meta and so on) to get the portfolio's return each year.
6. **Compound** the yearly returns (growth builds on previous growth) to get a value for every year of every future.
7. **Plot** the results.

---

## 5. Plain-English glossary

- **Return**: how much an investment gained or lost, as a percentage. +10% means £100 became £110.
- **Average (arithmetic mean) return**: add up the returns and divide by how many there are.
- **Volatility**: how widely returns swing around the average. Higher = bumpier.
- **Variance**: volatility squared. Maths often uses this instead.
- **Covariance**: a number describing whether two investments tend to rise and fall together. The "covariance matrix" is a grid of that number for every pair.
- **Correlation**: the same idea rescaled to run from −1 (opposites) through 0 (unrelated) to +1 (identical).
- **Percentile**: the 5th percentile is the value that 5% of outcomes fall below. The 95th is the value only 5% exceed. The 50th is the median (the middle).
- **Compounding**: gains earning further gains. +10% twice is +21%, not +20%.
- **Rebalancing**: selling winners and buying losers to return to your target weights. This script assumes you do it once a year.
- **Array**: a grid of numbers. A 1-D array is a list, a 2-D array is a table, a 3-D array is a cube of numbers.

---

## 6. Reference: every external-library method used

These are the borrowed "tools". Each is listed with what it does, in plain English. (I list the ones in `getData.py` too, since `monte_carlo.py` relies on them.)

### numpy (`np`): fast maths on grids of numbers

| Method | What it does |
|---|---|
| `np.random.seed(n)` | Fixes the starting point of the random number generator, so the "random" numbers come out identical each run. Like shuffling a deck in the same way every time. Handy for checking your work. |
| `np.random.standard_normal(shape)` | Produces random numbers that follow the classic "bell curve": mostly near 0, occasionally far from it. `shape` sets the grid size. Used in `shock()` to create the raw randomness. |
| `np.linalg.cholesky(matrix)` | A maths trick (the "Cholesky decomposition") that splits the covariance table into a "square root" of itself. Multiplying raw random numbers by it makes them move together like the real assets. Used in `shock()`. |
| `np.sqrt(x)` | Square root. Turns variance back into volatility. |
| `np.diag(matrix)` | Pulls the diagonal (top-left to bottom-right) out of a table. In a covariance table that diagonal is each asset's own variance. |
| `np.outer(a, b)` | Multiplies every item of list `a` by every item of list `b`, making a table. Used in `get_correlation_matrix` to divide covariance by both volatilities. |
| `np.array(list)` | Turns an ordinary list into a numpy array so maths works on the whole thing at once. |
| `np.exp(x)` | "e to the power x." Converts a log return (e.g. 0.095) into a growth multiplier (≈1.10). |
| `np.cumprod(array, axis=1)` | "Cumulative product" along the years: multiplies year 1 × year 2 × year 3… giving the compounded growth to date. |
| `np.hstack([a, b])` | Sticks two tables side by side. Used to add a "year 0" column at the start. |
| `np.full(shape, value)` | Makes a table where every cell is the same `value`. Used for the starting £10,000 column. |
| `np.percentile(array, [5, 25, ...], axis=0)` | Finds the value below which that % of results fall. `axis=0` means "work this out separately for each year". |
| `np.median(array)` | The middle value. |
| `np.arange(n)` | Makes the list 0, 1, 2 … n−1. Used for the years on the chart's x-axis. |
| `array.sum()` / `array.mean()` | Adds up / averages everything in the array. |
| `array.shape` | Reports the grid dimensions, e.g. `(10000, 30, 9)` = 10,000 futures × 30 years × 9 holdings. |
| `a @ b` | Matrix multiplication: a fast way to say "multiply and add up" across whole tables. It is used to correlate the shocks (`Z @ L.T`) and to apply your weights (`growth @ w`). |
| `.T` | Transposes a table (flips rows and columns). |

### pandas (`pd`): tables of data (like a spreadsheet in code)

| Method | What it does |
|---|---|
| `pd.DataFrame(...)` | Creates a table with named columns and rows. |
| `.dropna()` | Deletes any row that has a missing value. Here it keeps only dates where every holding has a price. |
| `.pct_change()` | For each row, calculates the percentage change from the previous row. Turns prices into daily returns. |
| `.mean()` | The average of each column. |
| `.std(ddof=1)` | The standard deviation (volatility) of each column. `ddof=1` is the "sample" version, which is the standard choice when you have a sample of history rather than every possible day. |
| `.cov()` | Builds the covariance table for every pair of columns. |
| `.index` | The row labels, which here are dates. `.index[0]` is the first date. |
| `.columns` | The column labels, which here are tickers. |
| `.values` | Strips the labels and gives back the plain numpy numbers. |
| `.round(2)` | Rounds numbers to 2 decimal places for display. |
| `.to_string()` | Converts a table to text so it prints in full without being cut off. |
| `.date()` | Turns a full timestamp into just the date. |
| `.resample("YE").last()` *(getData.py)* | Groups daily data into calendar years and keeps the last price of each. |
| `.groupby(...).last()` *(getData.py)* | Same idea: groups rows (by year) and keeps the last of each group. |
| `.shift(1)` *(getData.py)* | Slides values down one row so each year can be compared with the previous year. |
| `.iloc[...]` *(getData.py)* | Picks rows or values by position (first row, last row, etc.). |
| `.get_level_values(0)` *(getData.py)* | Flattens a two-layer column header into one, since yfinance labels columns with both the type and the ticker. |

### yfinance (`yf`): downloads market data from Yahoo Finance

| Method | What it does |
|---|---|
| `yf.download(ticker, start, end, auto_adjust=True, progress=False)` | Downloads daily prices between two dates. `auto_adjust=True` corrects old prices for stock splits and dividends so growth is measured fairly. `progress=False` hides the progress bar. Called inside `get_stock_data()`. |

### matplotlib (`plt`): draws charts

| Method | What it does |
|---|---|
| `plt.figure(figsize=(w, h))` | Opens a blank canvas, sized in inches. |
| `GridSpec(rows, cols, ...)` | Divides the canvas into a grid so you can place panels. `height_ratios` makes the top row taller than the bottom. |
| `fig.add_subplot(...)` | Creates one panel ("axes") in a chosen spot on the grid. |
| `ax.plot(x, y, ...)` | Draws lines. |
| `ax.fill_between(x, low, high, ...)` | Shades the area between two lines. This makes the percentile bands. |
| `ax.axhline(y)` / `ax.axvline(x)` | Draws a horizontal / vertical reference line (the start amount, the median). |
| `ax.hist(data, bins=80)` | Draws a histogram: sorts data into 80 buckets and draws a bar for how many fall in each. |
| `ax.imshow(table, cmap, vmin, vmax)` | Paints a table of numbers as coloured squares. This is the heatmap. `vmin`/`vmax` fix the colour range to −1…+1. |
| `ax.text(x, y, "label")` | Writes text on the chart (the numbers inside the heatmap squares). |
| `ax.set_yscale("log")` | Makes the vertical axis logarithmic, so equal steps mean equal *percentage* growth. This stops big winners squashing the rest of the chart. |
| `ax.set_xlabel / set_ylabel / set_title` | Adds the axis labels and the panel title. |
| `ax.set_xticks / set_yticks` | Chooses where tick marks go. |
| `ax.set_xticklabels / set_yticklabels` | Chooses the text printed at those ticks (the tickers). |
| `ax.yaxis.set_major_formatter(...)` | Controls how the main tick numbers are written (adding £ and commas). |
| `ax.yaxis.set_minor_formatter(NullFormatter())` | Hides the small extra tick labels on a log axis, which would clutter it. |
| `FuncFormatter(function)` | Wraps our own small formatting recipe so matplotlib can use it. |
| `ax.legend()` | Draws the key explaining the lines and colours. |
| `ax.grid(alpha=0.3)` | Draws faint gridlines. |
| `fig.colorbar(image, ax=...)` | Adds the colour scale next to the heatmap. |
| `fig.tight_layout()` | Nudges panels so labels don't overlap. |
| `fig.savefig(name, dpi=150)` | Saves the chart as an image file. |
| `plt.show()` | Opens the chart in a window. |

---

## 7. `monte_carlo.py` explained line by line

### The imports (top of the file)

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import FuncFormatter, NullFormatter
```
Loads the toolboxes described above. `as np` etc. are nicknames to save typing.

```python
from getData import (tickers, weights, get_stock_data, arithmetical_mean,
                     convert_to_log_cagr, covariance_matrix,
                     get_correlation_matrix, shock)
```
Borrows your own tools from `getData.py`: your list of holdings and weights, and the functions that download data, average returns, build the covariance and correlation tables, convert average to log growth, and generate correlated random shocks.

### The settings

```python
START_VALUE = 10_000
TRADING_DAYS = 252
SEED = 42
LOG_SCALE = True
SAMPLE_PATHS = 40
OUTPUT_PNG = "monte_carlo_results.png"
```
Knobs you can turn. `START_VALUE` is the pretend starting pot. `TRADING_DAYS` is how many days markets are open per year (about 252), used to convert daily numbers to yearly. `SEED` makes results repeatable (set to `None` for different dice each time). `LOG_SCALE` toggles the logarithmic chart axis. `SAMPLE_PATHS` is how many individual example futures are drawn faintly. `OUTPUT_PNG` is the image file name.

### `build_price_table(ticker_list)`

```python
closes = {}
```
Starts an empty "notebook" to store each holding's prices.

```python
for t in ticker_list:
    try:
        closes[t] = get_stock_data(t)["Close"]
    except ValueError as err:
        print(f"Skipping {t}: {err}")
```
Goes through the holdings one by one. For each, it downloads the data and keeps just the "Close" (end-of-day price) column. If a download fails, it prints a message and moves on instead of crashing.

```python
return pd.DataFrame(closes)
```
Joins all the price lists into one table: dates down the side, one column per holding.

### `main()`: Step 0, repeatability

```python
if SEED is not None:
    np.random.seed(SEED)
```
If you chose a seed, lock the random number generator so the run is repeatable.

### Step 1, get the data

```python
prices = build_price_table(tickers)
prices = prices.dropna()
```
Download everything, then remove any date where some holding has no price. This means all holdings are compared over the same period. (Your newest holding limits how far back the history goes.)

```python
weight_lookup = dict(zip(tickers, weights))
kept = list(prices.columns)
w = np.array([weight_lookup[t] for t in kept], dtype=float)
w = w / w.sum()
```
Matches each ticker to its weight, keeps only the tickers that downloaded successfully, and turns the weights from percentages (50, 10, 5…) into fractions that add up to 1 (0.50, 0.10, 0.05…).

```python
if len(kept) < len(tickers):
    print("Some tickers were skipped...")
```
Warns you if any holding was dropped.

```python
print(f"Using {len(prices)} trading days: ...")
```
Tells you how much history the whole analysis is based on.

### Step 2, measure each holding

```python
daily_returns = prices.pct_change().dropna()
```
Converts prices to daily percentage changes. The first row is blank (nothing to compare with), so it's removed.

```python
mu = arithmetical_mean(daily_returns) * TRADING_DAYS
```
Averages the daily returns per holding, then multiplies by 252 to get an approximate average **yearly** return.

```python
cov = covariance_matrix(prices, method="daily")
```
Builds the yearly covariance table: how every holding moves with every other. `"daily"` is used rather than `"yearly"` because yearly returns give only a handful of data points, which is too few for nine holdings to produce a usable table.

```python
sigma = np.sqrt(np.diag(cov))
```
Takes each holding's own variance (the diagonal) and square-roots it to get its **yearly volatility**.

```python
corr = get_correlation_matrix(cov)
```
Rescales the covariance table to run from −1 to +1. Used for the heatmap.

```python
log_drift = convert_to_log_cagr(mu.values, sigma)
```
Applies your formula, *average − (volatility²)/2*. This adjustment reflects that bumpy returns compound to less than their simple average (a +50% then −50% leaves you down 25%, not flat). The result is the steady "pull" each holding gets in the simulation.

```python
stats = pd.DataFrame({...}, index=kept)
print(stats.round(2).to_string())
```
Builds and prints a summary table (weight, average return, volatility, log growth) so you can sanity-check the inputs.

### Step 3, run the simulation

```python
shocks = shock(cov)
```
Your function. Produces a cube of correlated random surprises: 10,000 futures × 30 years × 9 holdings.

```python
if shocks is None:
    raise SystemExit("...add `return shocks`...")
```
Safety net: stops with a helpful message if you haven't made the fix from section 3.

```python
n_sims, years, _ = shocks.shape
```
Reads the cube's dimensions: how many futures, how many years. (The `_` ignores the third, the number of holdings.)

```python
log_returns = log_drift + shocks
```
Each holding's steady pull plus its random surprise, for every year of every future.

```python
growth = np.exp(log_returns)
```
Converts to growth multipliers (e.g. 1.12 means +12% that year).

```python
portfolio_growth = growth @ w
```
Blends the holdings by your weights. For each year of each future, this is: 50% × the fund's growth + 10% × Meta's growth + … This assumes you **rebalance yearly** back to your target mix.

```python
paths = START_VALUE * np.cumprod(portfolio_growth, axis=1)
```
Compounds the yearly growth across the years, starting from £10,000. Result: the pot's value at the end of each year, for each future.

```python
paths = np.hstack([np.full((n_sims, 1), START_VALUE), paths])
```
Adds a "year 0" column holding the starting £10,000 so the chart begins at the start amount.

```python
final = paths[:, -1]
```
Picks the last column: the value after 30 years in each of the 10,000 futures.

```python
pct = np.percentile(paths, [5, 25, 50, 75, 95], axis=0)
```
For each year, finds the 5th, 25th, 50th, 75th and 95th percentile across all futures. These make the shaded bands and median line.

```python
median_cagr = (np.median(final) / START_VALUE) ** (1 / years) - 1
```
Works out the steady yearly growth rate that would turn £10,000 into the median final value over the 30 years.

The `print` lines show the bad-luck (5th percentile), middle (median) and good-luck (95th percentile) outcomes, the median growth rate, and the percentage of futures that ended below the starting amount (`(final < START_VALUE).mean() * 100`).

### Step 4, draw the chart

```python
money = FuncFormatter(lambda x, _: f"£{x:,.0f}")
x = np.arange(years + 1)
```
A recipe for writing numbers as `£1,234,567`, and the list 0…30 for the x-axis.

```python
fig = plt.figure(figsize=(14, 10))
grid = GridSpec(2, 2, height_ratios=[1.4, 1], figure=fig)
```
Opens the canvas and divides it into 2 rows × 2 columns, with the top row a bit taller.

**Panel A (fan chart)**
```python
ax1 = fig.add_subplot(grid[0, :])
```
A panel spanning the whole top row.
```python
ax1.plot(x, paths[:SAMPLE_PATHS].T, ...)
```
Draws the first 40 individual futures as faint grey lines to give a feel for real, jagged paths.
```python
ax1.fill_between(x, pct[0], pct[4], ...)   # 5th to 95th percentile
ax1.fill_between(x, pct[1], pct[3], ...)   # 25th to 75th percentile
ax1.plot(x, pct[2], ...)                   # the median
ax1.axhline(START_VALUE, ...)              # red dashed "break-even" line
```
Light blue band: 90% of futures fall in here. Darker band: the middle 50%. Dark line: the median. Red dashed line: your starting amount.
The remaining lines set the log axis, £ formatting, labels, title, key and gridlines.

**Panel B (histogram)**
```python
cap = np.percentile(final, 99)
ax2.hist(final[final <= cap], bins=80, ...)
```
Finds the value that 99% of outcomes fall below and draws the histogram only up to it. A few extreme jackpot outcomes would otherwise stretch the chart so far that the rest would be unreadable.
```python
ax2.axvline(np.median(final), ...)
ax2.axvline(np.percentile(final, 5), ...)
```
Marks the median (solid) and the 5th percentile (dashed red).

**Panel C (heatmap)**
```python
image = ax3.imshow(corr.values, cmap="coolwarm", vmin=-1, vmax=1)
```
Paints the correlation table as coloured squares.
```python
for i in range(len(kept)):
    for j in range(len(kept)):
        ax3.text(j, i, f"{corr.values[i, j]:.2f}", ...)
```
Loops through every square and writes its number on it.
The tick lines put ticker names along the edges, and `fig.colorbar` adds the colour key.

```python
fig.tight_layout()
fig.savefig(OUTPUT_PNG, dpi=150)
plt.show()
```
Tidies spacing, saves the image, then opens it on screen.

```python
if __name__ == "__main__":
    main()
```
Means "only run `main()` if this file was launched directly." It stops the simulation from running accidentally if another file ever imports this one.

---

## 8. Limitations worth knowing

These are simplifications, not bugs, but they matter when reading the results.

- **The past is not the future.** The average returns come from the last decade or so, a period that was very kind to the big US tech names in your list (Nvidia, Meta, Palantir). Projecting those averages 30 years forward is optimistic. Try replacing `mu` with more conservative figures to see how sensitive the result is.
- **Short history for some holdings.** The common history is limited by your newest ticker, so the analysis may cover fewer years than you expect (the script prints the date range).
- **Currencies are ignored.** Prices are used as quoted (US stocks in dollars, London-listed funds in sterling). Exchange-rate movements aren't modelled, so the results are indicative rather than a precise sterling forecast.
- **Bell-curve assumption.** Real markets have bigger crashes than a bell curve predicts. The 5th percentile here is likely friendlier than a real bad outcome.
- **Rebalancing, fees and tax** are simplified: yearly rebalancing is assumed for free, with no fees, tax or contributions.
- **Constant risk.** Volatility and correlation are assumed fixed for 30 years, whereas in real crises assets tend to fall together.

This is a learning and exploration tool, not financial advice. I'm not a financial advisor.


---

## 9. Mathematics used in `src/optimise.ipynb`

Run the notebook cells in order from `src`. It uses the original project's NumPy, pandas, yfinance and matplotlib dependencies. SciPy is used only by the offline test script. `sigma` remains an annual variance cap, so `0.025` corresponds to approximately 15.81% annual volatility.

### Original data and objective

`optimise_portfolio` calls `get_data(tickers)` and takes `Arith mean (yearly) %`, divided by 100, as the expected annual return vector. It calls `covariance_matrix(build_price_table(tickers), method="daily")` for annual covariance and orders its rows and columns by the original ticker list. These inputs are fetched once per optimisation and held fixed throughout DFS. Their original estimation methods and date defaults are retained.

$$
\max_w \mu^\top w \quad\text{subject to}\quad
\mathbf1^\top w=1,\quad w_i\ge0,\quad w^\top\Sigma w\le\texttt{sigma}.
$$

### Original branch calculation

`solve_branch` applies your original algebra to each active subset. Excluded weights are fixed at zero. Let the symbols below refer to the active means and covariance submatrix.

$$
\mathcal L=\mu^\top w-\gamma(\mathbf1^\top w-1)
-\lambda(w^\top\Sigma w-\texttt{sigma})+\eta^\top w.
$$

$$
A=\mathbf1^\top\Sigma^{-1}\mathbf1,\quad
B=\mu^\top\Sigma^{-1}\mathbf1,\quad
C=\mu^\top\Sigma^{-1}\mu.
$$

For the binding-risk branch, calculate

$$
a=A^2\texttt{sigma}-A,\quad b=2B-2AB\texttt{sigma},\quad
c=\texttt{sigma} B^2-C,\quad
\gamma_{1,2}=\frac{-b\pm\sqrt{b^2-4ac}}{2a}.
$$

For each root, calculate \(\lambda=(B-A\gamma)/2\). Select a positive multiplier, then calculate

$$
w=\frac{\Sigma^{-1}(\mu-\gamma\mathbf1)}{2\lambda}.
$$

A cap below the branch minimum variance \(1/A\) makes that branch infeasible. Equal-return branches use the minimum-variance weights \(\Sigma^{-1}\mathbf1/A\) and a zero risk multiplier. Before DFS, single-asset portfolios are checked against the full KKT system to handle slack-risk maximum-return solutions.

### DFS and backtracking

`re_trial` keeps active original indices on a stack. It branches on currently negative weights, explores the most negative first, and backtracks after a feasible candidate fails KKT. A visited set avoids duplicate subsets. Parent indices, weights and statuses are recorded in `search_history`. Restoring a parent automatically restores its asset universe. The original ticker list is preserved.

There is no default node limit. An optional `max_nodes` limit raises an error if reached without certification. Singular covariance, a degenerate minimum-variance boundary or numerical failure can leave a branch unsupported. The search tries other pending branches, but raises an explicit error if no certified result is found. These cases use no alternate solver.

### KKT checks

`check_kkt` first checks the budget, long-only and variance inequalities. It then calculates

$$
m_i=\mu_i-2\lambda(\Sigma w)_i,\qquad
\eta_i=\gamma-m_i.
$$

It checks the following complete system,

$$
\mathbf1^\top w=1,\quad w_i\ge0,\quad w^\top\Sigma w\le V_{\max},
$$
$$
\lambda\ge0,\quad\eta_i\ge0,\quad
\mu_i-2\lambda(\Sigma w)_i-\gamma+\eta_i=0,
$$
$$
\lambda(V_{\max}-w^\top\Sigma w)=0,\qquad\eta_iw_i=0.
$$

Stationarity holds by construction when recovering \(\eta\). Its sign and complementary-slackness checks test whether those recovered multipliers are valid. Equivalently, a positive-weight asset requires \(m_i=\gamma\), and a zero-weight asset requires \(m_i\le\gamma\). The default absolute tolerance is `1e-7` for each residual. The returned diagnostics show which conditions failed. Numerical checks establish optimality to the chosen accuracy. Exact KKT conditions are sufficient for global optimality because covariance is positive semidefinite and the objective is linear.


### Outputs

`optimise_portfolio(tickers, sigma)` retains the `(W, lambda_, gamma)` return pattern, with a full column vector including excluded zeros. `return_details=True` returns weights, original inputs, expected return, variance, volatility, KKT diagnostics and the DFS trace. Optional `mu` and `cov` allow offline demos using both supplied arrays.

`display_portfolio` reports expected return \(\mu^\top w\), variance \(w^\top\Sigma w\), and volatility \(\sqrt{w^\top\Sigma w}\). Every returned portfolio passes the full KKT check within the requested tolerance. The notebook assumes valid input data and nonsingular covariance for its inverse-based branches. It retains the original quoted currencies and historical estimation approach.

Run `python src/test_optimise.py` to reproduce the offline checks. Live Yahoo downloads have not been verified in this review.
