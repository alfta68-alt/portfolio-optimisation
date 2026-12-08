import numpy as np
import pandas as pd
import yfinance as yf
"""When user inputs tickers and weights this will be stored as a 2d array in the form of [[ticker, weight], ...]
    for now use temporary hardcoded tickers and weights to get the mean returns for the portfolio."""

tickers = ["abvc5", "META", "VST", "AMD", "MSFT", "NVDA", "ASML", "PLTR", "BC94.L"]
weights = [76.516813,0,2.555799,4.143724,4.737224,7.610569,0,4.435871,0]

def get_stock_data(ticker, start="2016-01-01", end="2026-12-08"):
    """Get stock data from Yahoo Finance, auto-adjusted for splits/dividends"""
    df = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError("No price data returned by Yahoo Finance.")
    df.columns = df.columns.get_level_values(0)  # flatten (Price, Ticker) -> Price
    if "Close" not in df:
        raise ValueError("No closing prices returned by Yahoo Finance.")
    df = df.dropna(subset=["Close"])
    if df.empty:
        raise ValueError("No usable closing prices returned by Yahoo Finance.")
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


def std_dev(returns):
    """Sample standard deviation (n - 1)."""
    return returns.std(ddof=1)


def geometric_mean_cagr(data):
    """(End / Start)^(1/years) - 1, using the actual time span."""
    close = data["Close"]
    years = (close.index[-1] - close.index[0]).days / 365.25
    return (close.iloc[-1] / close.iloc[0]) ** (1 / years) - 1

def arithmetical_mean(returns):
    """Arithmetic mean of a series of periodic returns (as decimals)."""
    return returns.mean()

def annualised_volatility(daily_returns, trading_days=252):
    return std_dev(daily_returns) * np.sqrt(trading_days)


def get_data(tickers, *, return_prices=False):
    """Return summary statistics, optionally with the matching closing price table."""
    rows = {}
    closes = {}

    for ticker in tickers:
        try:
            data = get_stock_data(ticker)
        except ValueError as e:
            print(f"Skipping {ticker}: {e}")
            continue
        if len(data) < 2:
            print(f"Skipping {ticker}: Yahoo Finance returned fewer than two closing prices.")
            continue

        yearly = get_yearly_returns(data)
        daily = get_daily_returns(data)

        rows[ticker] = {
            "Start": data.index[0].date(),
            "Std dev (yearly) %": std_dev(yearly) * 100,
            "Arith mean (yearly) %": arithmetical_mean(yearly) * 100,
            "CAGR %": geometric_mean_cagr(data) * 100,
            "Mean daily %": daily.mean() * 100,
            "Std dev (daily) %": std_dev(daily) * 100,
            "Ann. volatility %": annualised_volatility(daily) * 100,
        }
        if return_prices:
            closes[ticker] = data["Close"]

    summary = pd.DataFrame(rows).T
    pd.set_option("display.width", 200)
    if return_prices:
        return summary, pd.DataFrame(closes)
    return summary
    

# def get_mean(data):
#     """This is to get mean returns for whole portfolio weighted properly. 
#        Will then be converted to log CAGR form in a separate function"""
#     #weights={}
#     weighted_avg=0
#     i=0
#     for _, row in data.iterrows():
#         weighted_avg+=row["Arith mean (yearly) %"]*weights[i]
#         i+=1
#     return weighted_avg

def convert_to_log_cagr(mean,stdv):
    """Convert arithmetic mean to log CAGR form"""
    CAGR=mean-((stdv**2)/2)
    return CAGR

def covariance_matrix(data, method="daily"):
    """Annual covariance matrix for the tickers in `data` (prices, one column per ticker).

    method="yearly": covariance of calendar-year returns (what your comment describes)
    method="daily":  covariance of daily returns, scaled by 252 to annual
    """
    prices = data.dropna()   # common date range for every ticker

    if method == "yearly":
        yearly_prices = prices.resample("YE").last()
        returns = yearly_prices.pct_change().dropna()
        return returns.cov()                 # already annual, ddof=1

    if method == "daily":
        returns = prices.pct_change().dropna()
        return returns.cov() * 252           # variance scales linearly with time

    raise ValueError("method must be 'yearly' or 'daily'")

def get_correlation_matrix(cov):
    sigma = np.sqrt(np.diag(cov))          # std dev of each asset
    corr = cov / np.outer(sigma, sigma)    # divide every cell by σᵢ·σⱼ
    return corr

def shock(cov,method="yearly"):
    n_sims, years = 10_000, 10
    n_assets = cov.shape[0] #takes the number of rows in cov

    """breaks down a symmetric, positive-definite matrix 
    (like a covariance matrix) into a lower triangular matrix and its transpose
    C=LLᵀ (cov=lower triangular x upper triangular), where L is lower
    triangular. This is useful for generating correlated random variables."""

    L = np.linalg.cholesky(cov.values) #return lower triangular matrix of cov

    """Z is a 3D array of shape (n_sims, years, n_assets) filled with standard 
    normal random variables. A cube of numbers. Picture x=simulations, y=years, z=assets. 
    """

    Z = np.random.standard_normal((n_sims, years, n_assets)) 

    """generate a vector of random shocks for each asset, for each simulation, for each year.
    The shocks are correlated according to the covariance matrix by multiplying by
    lower triangular matrix L."""

    shocks = Z @ L.T                                       # shape (n_sims, years, n_assets)
    return shocks
        
    


