import json


def add_stock():
    ticker = input("Enter the ticker symbol of the stock: ").strip().upper()
    price = float(input("Enter the price of the stock: "))
    quantity = int(input("Enter the quantity of the stock: "))

    add_to_holdings({"ticker": ticker, "price": price, "quantity": quantity})


def add_to_holdings(stock):
    try:
        with open("holdings.json", "r") as file:
            holdings = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        holdings = {}                      # start fresh if missing or empty

    holdings[stock["ticker"]] = stock      # add to the existing dict

    with open("holdings.json", "w") as file:
        json.dump(holdings, file, indent=4)

def delete_from_holdings(ticker):
    try:
        with open("holdings.json", "r") as file:
            holdings = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        print("Holdings file not found or is empty.")
        return

    if ticker in holdings:
        del holdings[ticker.upper()]
        with open("holdings.json", "w") as file:
            json.dump(holdings, file, indent=4)
        print(f"Deleted {ticker} from holdings.")
    else:
        print(f"{ticker} not found in holdings.")

delete_from_holdings("META")