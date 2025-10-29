import requests
from bs4 import BeautifulSoup
from datetime import datetime
import random

def scrape_flipkart_prices(query):
    """
    Scrape product prices from Flipkart search results.
    Returns a list of dicts with Product, Price, Timestamp, and Searched term.
    """

    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    ]

    headers = {
        "User-Agent": random.choice(user_agents),
        "Accept-Language": "en-US,en;q=0.9",
    }

    url = f"https://www.flipkart.com/search?q={query.replace(' ', '+')}"
    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code != 200:
        print("Failed to fetch page:", response.status_code)
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    results = []

    # Flipkart uses multiple layout patterns
    for product in soup.select("div._1AtVbE"):
        name_tag = (
            product.select_one("div._4rR01T") or
            product.select_one("a.IRpwTa") or
            product.select_one("a.s1Q9rs")
        )
        price_tag = product.select_one("div._30jeq3")

        if name_tag and price_tag:
            name = name_tag.get_text(strip=True)
            price = price_tag.get_text(strip=True)
            results.append({
                "Product": name,
                "Price": price,
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Product_Searched": query
            })

    return results[:10]
