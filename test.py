from scraper import scrape_flipkart_prices

data = scrape_flipkart_prices("iPhone 15 Pro")
for item in data:
    print(item)
print("File executed successfully")