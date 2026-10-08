import numpy as np
import pandas as pd
import yfinance as yf


def get_stock_data(ticker, start="2016-01-01", end="2026-10-01"):
    df = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError(f"No data for {ticker}")
    df.columns = df.columns.get_level_values(0)  # flatten (Price, Ticker) -> Price
    return df


def get_yearly_returns(data):
    """Return per calendar year as a decimal (last year is year-to-date)."""
    close = data["Close"]
    year_end = close.groupby(close.index.year).last()
    prev = year_end.shift(1)
    prev.iloc[0] = close.iloc[0]
    return year_end / prev - 1


def get_daily_returns(data):
    return data["Close"].pct_change().dropna()


def arithmetic_mean(returns):
    """Sum of periodic returns / number of periods."""
    return returns.sum() / len(returns)


def std_dev(returns):
    """Sample standard deviation (n - 1)."""
    return returns.std(ddof=1)


def geometric_mean_cagr(data):
    """(End / Start)^(1/years) - 1, using the actual time span."""
    close = data["Close"]
    years = (close.index[-1] - close.index[0]).days / 365.25
    return (close.iloc[-1] / close.iloc[0]) ** (1 / years) - 1


def annualised_volatility(daily_returns, trading_days=252):
    return std_dev(daily_returns) * np.sqrt(trading_days)


if __name__ == "__main__":
    tickers = ["VWRP.L", "META", "VST", "AMD", "MSFT", "NVDA", "ASML", "PLTR", "BC94.L"]
    rows = {}

    for ticker in tickers:
        try:
            data = get_stock_data(ticker)
        except ValueError as e:
            print(e)
            continue

        yearly = get_yearly_returns(data)
        daily = get_daily_returns(data)

        rows[ticker] = {
            "Start": data.index[0].date(),
            "Arith mean (yearly) %": arithmetic_mean(yearly) * 100,
            "Std dev (yearly) %": std_dev(yearly) * 100,
            "CAGR %": geometric_mean_cagr(data) * 100,
            "Mean daily %": daily.mean() * 100,
            "Std dev (daily) %": std_dev(daily) * 100,
            "Ann. volatility %": annualised_volatility(daily) * 100,
        }

    summary = pd.DataFrame(rows).T
    pd.set_option("display.width", 200)
    print(summary.round(2).to_string())