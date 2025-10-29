import csv
import os

def save_prices(product_name, results):
    """Save price data to CSV for tracking trends."""
    os.makedirs("data", exist_ok=True)
    file_path = "data/prices.csv"
    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for item in results:
            writer.writerow([
                item["Product"],
                item["Price"],
                item["Timestamp"],
                product_name
            ])

def analyze_prices(results):
    """Return a short summary (min, max, avg price)."""
    prices = []
    for item in results:
        price_str = item["Price"].replace("₹", "").replace(",", "").strip()
        try:
            prices.append(float(price_str))
        except:
            continue

    if not prices:
        return "No valid prices found."

    return f"""
    Found {len(prices)} products.
    💰 Lowest Price: ₹{min(prices):,.2f}
    💸 Highest Price: ₹{max(prices):,.2f}
    📊 Average Price: ₹{sum(prices)/len(prices):,.2f}
    """
