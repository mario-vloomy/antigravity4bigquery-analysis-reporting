from dev.ga4_agent import GA4AnalysisAgent

def main():
    print("--- Starting GA4 Analysis ---")
    
    # Initialize Agent
    agent = GA4AnalysisAgent()
    
    print("\n1. Fetching Top 5 Selling Products...")
    try:
        top_products = agent.get_top_selling_products(limit=5)
        print(top_products)
    except Exception as e:
        print(f"Error fetching top products: {e}")

    print("\n2. Fetching Daily Active Users (Jan 1-7, 2021)...")
    try:
        dau = agent.get_daily_active_users(start_date='20210101', end_date='20210107')
        print(dau)
    except Exception as e:
        print(f"Error fetching DAU: {e}")

    print("\n3. Asking a Question (NL-to-SQL)...")
    question = "What are the top 3 countries by user count?"
    try:
        df = agent.ask(question)
        print(df)
    except Exception as e:
        print(f"Error asking question: {e}")
        
    print("\n--- Analysis Complete ---")

if __name__ == "__main__":
    main()
