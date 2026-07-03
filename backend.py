import random
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Initial mock database of investments that can now be modified dynamically
PORTFOLIO = {
    "AAPL": {"shares": 10, "avg_price": 150.0},
    "GOOGL": {"shares": 5, "avg_price": 2500.0},
    "MSFT": {"shares": 8, "avg_price": 300.0},
    "TSLA": {"shares": 12, "avg_price": 700.0}
}


# Data validation model for adding/updating stocks
class StockItem(BaseModel):
    ticker: str
    shares: float
    avg_price: float


def get_live_market_price(ticker: str) -> float:
    """Simulates fetching a live stock price with slight market fluctuations."""
    base_prices = {"AAPL": 175.0, "GOOGL": 2600.0, "MSFT": 420.0, "TSLA": 180.0}
    base = base_prices.get(ticker.upper(), 100.0)
    return round(base * random.uniform(0.95, 1.05), 2)


@app.get("/portfolio")
def get_portfolio_dashboard():
    dashboard_data = []
    total_invested = 0.0
    total_current_value = 0.0

    for ticker, info in PORTFOLIO.items():
        live_price = get_live_market_price(ticker)
        invested = info["shares"] * info["avg_price"]
        current_value = info["shares"] * live_price
        profit_loss = current_value - invested
        pl_percentage = (profit_loss / invested) * 100 if invested > 0 else 0

        total_invested += invested
        total_current_value += current_value

        dashboard_data.append({
            "Ticker": ticker.upper(),
            "Shares": info["shares"],
            "Avg Purchase Price": info["avg_price"],
            "Live Price": live_price,
            "Total Invested": round(invested, 2),
            "Current Value": round(current_value, 2),
            "Profit / Loss": round(profit_loss, 2),
            "P&L %": round(pl_percentage, 2)
        })

    total_pl = total_current_value - total_invested
    total_pl_pct = (total_pl / total_invested) * 100 if total_invested > 0 else 0

    return {
        "summary": {
            "total_invested": round(total_invested, 2),
            "total_value": round(total_current_value, 2),
            "total_profit_loss": round(total_pl, 2),
            "total_p_l_pct": round(total_pl_pct, 2)
        },
        "holdings": dashboard_data
    }


@app.post("/portfolio/add")
def add_or_update_stock(stock: StockItem):
    ticker = stock.ticker.upper()
    if stock.shares <= 0 or stock.avg_price <= 0:
        raise HTTPException(status_code=400, detail="Shares and Price must be greater than zero.")

    # Save/Update into our local system memory state
    PORTFOLIO[ticker] = {"shares": stock.shares, "avg_price": stock.avg_price}
    return {"message": f"Successfully updated position for {ticker}"}


@app.delete("/portfolio/delete/{ticker}")
def delete_stock(ticker: str):
    ticker_upper = ticker.upper()
    if ticker_upper in PORTFOLIO:
        del PORTFOLIO[ticker_upper]
        return {"message": f"Successfully removed {ticker_upper} from portfolio."}
    raise HTTPException(status_code=404, detail="Stock ticker asset not found.")