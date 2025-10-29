import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
import os
from scraper import scrape_flipkart_prices
from analyzer import save_prices, analyze_prices
from langchain_groq import ChatGroq

# ===============================
# Load API key from .env file
# ===============================
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

# ===============================
# Initialize the Groq LLM
# ===============================
llm = ChatGroq(
    api_key=groq_api_key,
    temperature=0.3,
    model="llama3-8b-8192"  # or "mixtral-8x7b"
)

# ===============================
# Streamlit UI
# ===============================
st.set_page_config(page_title="AI Price Monitor", layout="wide")
st.title("🛒 E-commerce Price Monitoring & Recommendation Agent")

product_name = st.text_input("Enter a product name to monitor:")

if st.button("Fetch Prices"):
    with st.spinner("🔍 Scraping data from Flipkart..."):
        results = scrape_flipkart_prices(product_name)
    
    if results:
        st.success("✅ Prices fetched successfully!")
        st.write(pd.DataFrame(results))

        # ===============================
        # Save data locally
        # ===============================
        save_prices(product_name, results)

        # ===============================
        # Analyze prices (lowest, average, etc.)
        # ===============================
        analysis = analyze_prices(results)
        st.info(analysis)

        # ===============================
        # AI-generated recommendation
        # ===============================
        with st.spinner("🤖 Generating AI recommendation..."):
            prompt = f"""
            Based on this price analysis:
            {analysis}

            Give a short and clear recommendation:
            - Should the user BUY now, WAIT for a price drop, or WATCH for deals?
            - Add 1–2 lines of reasoning only.
            """
            response = llm.invoke(prompt)
            recommendation = response.content if hasattr(response, "content") else str(response)

        st.subheader("💡 AI Recommendation:")
        st.write(recommendation)

        # ===============================
        # Show price trends
        # ===============================
        if os.path.exists("data/prices.csv"):
            df = pd.read_csv(
                "data/prices.csv",
                names=["Product", "Price", "Timestamp", "Product_Searched"]
            )

            # Clean up price format (remove ₹ and commas)
            df["Price"] = df["Price"].apply(
                lambda x: float(str(x).replace("₹", "").replace(",", "").strip())
                if "₹" in str(x) else None
            )
            df = df.dropna(subset=["Price"])

            # Plot only the searched product’s data
            product_df = df[df["Product_Searched"].str.lower() == product_name.lower()]
            if not product_df.empty:
                chart = px.line(
                    product_df,
                    x="Timestamp",
                    y="Price",
                    title=f"📈 Price Trend Over Time - {product_name}",
                    markers=True
                )
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.warning("No price history available yet for this product.")
    else:
        st.error("❌ Could not fetch any prices. Try another product.")
