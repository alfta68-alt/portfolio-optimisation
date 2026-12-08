# Historical prices, returns and risk estimates

[`getData.py`](../src/getData.py) holds the simulation's ticker list and weights and provides the historical data used by both workflows. `get_stock_data()` downloads prices from Yahoo Finance through yfinance, requests adjustments for splits and dividends, and flattens the column labels so the caller can access `Close`. It raises `ValueError` if the download supplies no usable closing prices. The date window comes from the function's `start` and `end` arguments, with the end date excluded.

## Returns per holding

- **Daily return** measures the percentage change between successive closing prices.
- **Calendar-year return** compares the last available close of a year with the previous year's last close. The first year starts at the first available close. The last year ends at the latest available close, so either can represent a partial year.
- **Arithmetic mean** gives each return observation equal weight. The simulation multiplies the average of the aligned daily returns by 252. The optimiser uses the average of each holding's calendar-year returns from `get_data()`, including any partial years.
- **Compound annual growth rate (CAGR)** is the constant annual growth rate that would take the first price to the last price over the actual elapsed time. `get_data()` reports it alongside the arithmetic means and volatility figures.
- **Volatility** measures how widely returns vary around their average. The summary includes sample standard deviations for daily and calendar-year returns. It also estimates annual volatility by multiplying daily volatility by the square root of 252.

## How holdings move together

`build_price_table()` in [`monte_carlo.py`](../src/monte_carlo.py) puts each ticker's adjusted closes in a separate column. The optimiser gets its summary and price table from the same downloads through `get_data()`. `covariance_matrix()` keeps only dates with data for every included ticker. By default it calculates the covariance of daily returns and multiplies it by 252 to express it on an annual scale. The optional `yearly` method uses returns between successive year-end closes. Both live workflows use the daily method.

The covariance matrix gives each holding's variance on the diagonal. Its other entries measure how pairs of holdings move together. `get_correlation_matrix()` divides each covariance by the product of the two holdings' volatilities, giving a scale from −1 to +1. Positive correlation means the holdings have tended to move in the same direction, and negative correlation means they have tended to move in opposite directions. A value near zero indicates little linear relationship in the sample.

[Back to the user guide](../README.md)
