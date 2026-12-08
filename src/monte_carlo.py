"""
monte_carlo.py
--------------
Runs a 30-year Monte Carlo simulation of your portfolio using the methods in getData.py,
then draws a three-panel chart and saves it as monte_carlo_results.png.

Run it with:   python monte_carlo.py
(getData.py must be in the same folder as this file.)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import FuncFormatter, MaxNLocator, NullFormatter

# Everything below is YOUR code, reused from getData.py
from getData import (
    tickers,               # the list of tickers
    weights,               # the list of weights (in percent)
    get_stock_data,        # downloads one ticker's price history
    arithmetical_mean,     # average of a series of returns
    convert_to_log_cagr,   # mean - (stdv^2)/2
    covariance_matrix,     # how the assets move together
    get_correlation_matrix,# covariance rescaled to -1..+1
    shock,                 # correlated random shocks (10,000 sims x 30 years x assets)
)

# ----------------------------- settings you can change -----------------------------
START_VALUE = 7000  # pretend starting pot (in £)
TRADING_DAYS = 252        # trading days in a year
SEED = None                # fixes the "random" numbers so results are repeatable; set None for fresh randomness
LOG_SCALE = True          # log-scaled money axis makes the fan chart easier to read
SAMPLE_PATHS = 1000         # how many individual example futures to draw faintly
OUTPUT_PNG = "monte_carlo_results.png"
# -----------------------------------------------------------------------------------


def build_price_table(ticker_list):
    """Download each ticker with get_stock_data and line the closing prices up side by side."""
    closes = {}
    for t in ticker_list:
        try:
            closes[t] = get_stock_data(t)["Close"]
        except ValueError as err:
            print(f"Skipping {t}: {err}")
    return pd.DataFrame(closes)


def compact_pounds(value, spacing):
    units = ((1e12, "tn"), (1e9, "bn"), (1e6, "m"), (1e3, "k"), (1, ""))
    for scale, suffix in units:
        if abs(value) >= scale:
            break
    decimals = max(0, int(np.ceil(np.log10(scale / spacing))))
    sign = "-" if value < 0 else ""
    return f"{sign}£{abs(value) / scale:.{decimals}f}{suffix}"


def main():
    if SEED is not None:
        np.random.seed(SEED)   # shock() uses numpy's global random generator, so this makes it repeatable

    # ---------- 1. Get the data ----------
    prices = build_price_table(tickers)
    prices = prices.dropna()   # keep only dates where EVERY asset has a price

    # keep the weights lined up with whichever tickers actually downloaded
    weight_lookup = dict(zip(tickers, weights))
    kept = list(prices.columns)
    w = np.array([weight_lookup[t] for t in kept], dtype=float)
    w = w / w.sum()            # turn percentages into fractions that add up to 1
    if len(kept) < len(tickers):
        print("Some tickers were skipped, so the remaining weights were rescaled to add up to 100%.")

    print(f"Using {len(prices)} trading days: {prices.index[0].date()} to {prices.index[-1].date()}")

    # ---------- 2. Work out each asset's average return and risk ----------
    daily_returns = prices.pct_change().dropna()
    mu = arithmetical_mean(daily_returns) * TRADING_DAYS     # average yearly return per asset
    cov = covariance_matrix(prices, method="daily")          # yearly covariance matrix
    sigma = np.sqrt(np.diag(cov))                            # yearly volatility per asset
    corr = get_correlation_matrix(cov)                       # -1..+1 "move together" table

    # drift used in the simulation: arithmetic mean minus half the variance
    log_drift = convert_to_log_cagr(mu.values, sigma)

    stats = pd.DataFrame({
        "Weight %": w * 100,
        "Avg yearly return %": mu.values * 100,
        "Yearly volatility %": sigma * 100,
        "Log growth %": log_drift * 100,
    }, index=kept)
    print("\nInputs to the simulation:")
    print(stats.round(2).to_string())

    # ---------- 3. Run the simulation ----------
    shocks = shock(cov)   # shape: (simulations, years, assets)
    if shocks is None:
        raise SystemExit(
            "shock() in getData.py returns nothing. Add this as the LAST line inside shock():\n"
            "    return shocks"
        )
    n_sims, years, _ = shocks.shape

    log_returns = log_drift + shocks          # each asset's yearly log return in each simulated year
    growth = np.exp(log_returns)              # turn log returns into growth multipliers (1.10 = +10%)
    portfolio_growth = growth @ w             # weighted average across assets, i.e. rebalanced every year
    paths = START_VALUE * np.cumprod(portfolio_growth, axis=1)           # compound year after year
    paths = np.hstack([np.full((n_sims, 1), START_VALUE), paths])        # add "year 0" at the start

    final = paths[:, -1]
    pct = np.percentile(paths, [5, 25, 50, 75, 95], axis=0)              # percentile bands for every year
    median_cagr = (np.median(final) / START_VALUE) ** (1 / years) - 1

    print(f"\nResults after {years} years, starting with £{START_VALUE:,.0f} ({n_sims:,} simulations):")
    print(f"  5th percentile (bad luck):   £{np.percentile(final, 5):,.0f}")
    print(f"  Median (middle outcome):     £{np.median(final):,.0f}")
    print(f"  95th percentile (good luck): £{np.percentile(final, 95):,.0f}")
    print(f"  Median growth per year:      {median_cagr * 100:.1f}%")
    print(f"  Chance of ending below the start amount: {(final < START_VALUE).mean() * 100:.1f}%")

    # ---------- 4. Draw the chart ----------
    money = FuncFormatter(lambda x, _: f"£{x:,.0f}")
    x = np.arange(years + 1)

    fig = plt.figure(figsize=(14, 10))
    grid = GridSpec(2, 2, height_ratios=[1.4, 1], figure=fig)

    # Panel A: the "fan chart"
    ax1 = fig.add_subplot(grid[0, :])
    ax1.plot(x, paths[:SAMPLE_PATHS].T, color="grey", alpha=0.25, linewidth=0.7)
    ax1.fill_between(x, pct[0], pct[4], color="tab:blue", alpha=0.15, label="5th-95th percentile")
    ax1.fill_between(x, pct[1], pct[3], color="tab:blue", alpha=0.30, label="25th-75th percentile")
    ax1.plot(x, pct[2], color="navy", linewidth=2.5, label="Median")
    ax1.axhline(START_VALUE, color="red", linestyle="--", linewidth=1, label="Starting amount")
    if LOG_SCALE:
        ax1.set_yscale("log")
        ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.yaxis.set_major_formatter(money)
    ax1.set_xlabel("Years from now")
    ax1.set_ylabel("Portfolio value" + (" (log scale)" if LOG_SCALE else ""))
    ax1.set_title(f"{n_sims:,} possible futures for your portfolio over {years} years")
    ax1.legend(loc="upper left")
    ax1.grid(alpha=0.3)

    # Panel B: where the simulations ended up
    ax2 = fig.add_subplot(grid[1, 0])
    cap = np.percentile(final, 99)   # cut off the extreme top 1% so the chart stays readable
    ax2.hist(final[final <= cap], bins=80, color="tab:blue", alpha=0.7)
    ax2.axvline(np.median(final), color="navy", linewidth=2, label=f"Median £{np.median(final):,.0f}")
    ax2.axvline(np.percentile(final, 5), color="red", linestyle="--", label=f"5th pct £{np.percentile(final, 5):,.0f}")
    locator = MaxNLocator(nbins=4)
    ax2.xaxis.set_major_locator(locator)
    ticks = locator.tick_values(*ax2.get_xlim())
    spacing = ticks[1] - ticks[0]
    ax2.xaxis.set_major_formatter(FuncFormatter(lambda value, _: compact_pounds(value, spacing)))
    ax2.set_xlabel(f"Portfolio value after {years} years (top 1% hidden)")
    ax2.set_ylabel("Number of simulations")
    ax2.set_title("Spread of final outcomes")
    ax2.legend()

    # Panel C: correlation heatmap
    ax3 = fig.add_subplot(grid[1, 1])
    image = ax3.imshow(corr.values, cmap="coolwarm", vmin=-1, vmax=1)
    ax3.set_xticks(range(len(kept)))
    ax3.set_yticks(range(len(kept)))
    ax3.set_xticklabels(kept, rotation=45, ha="right")
    ax3.set_yticklabels(kept)
    for i in range(len(kept)):
        for j in range(len(kept)):
            ax3.text(j, i, f"{corr.values[i, j]:.2f}", ha="center", va="center", fontsize=7)
    ax3.set_title("How the holdings move together")
    fig.colorbar(image, ax=ax3, fraction=0.046, pad=0.04)

    fig.tight_layout()
    fig.savefig(OUTPUT_PNG, dpi=150)
    print(f"\nChart saved to {OUTPUT_PNG}")
    plt.show()


if __name__ == "__main__":
    main()
