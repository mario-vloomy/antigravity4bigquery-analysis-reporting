
from google.cloud import bigquery
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os

def generate_chart():
    client = bigquery.Client()
    
    sql = """
        SELECT
            traffic_source.source,
            traffic_source.medium,
            COUNT(DISTINCT user_pseudo_id) AS sessions,
            COUNT(CASE WHEN event_name = 'purchase' THEN 1 END) AS purchases,
            SAFE_DIVIDE(COUNT(CASE WHEN event_name = 'purchase' THEN 1 END), COUNT(DISTINCT user_pseudo_id)) * 100 AS cvr,
            SUM(CASE WHEN event_name = 'purchase' THEN ecommerce.purchase_revenue END) AS total_revenue
          FROM
            `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
          WHERE
            _TABLE_SUFFIX BETWEEN '20210101' AND '20210131'
          GROUP BY
            1, 2
          ORDER BY
            total_revenue DESC
          LIMIT 10
    """
    
    print("Executing query...")
    df = client.query(sql).to_dataframe()
    
    if df.empty:
        print("No data found.")
        return

    print(f"Data retrieved: {len(df)} rows.")
    
    # Create a derived column for label
    df['source_medium'] = df['source'] + " / " + df['medium']
    
    # Plotting
    plt.figure(figsize=(12, 6))
    sns.set_theme(style="whitegrid")
    
    # Bar plot for Revenue
    sns.barplot(data=df, x='total_revenue', y='source_medium', hue='source_medium', palette='viridis', dodge=False, legend=False)
    
    plt.title("Top 10 Traffic Sources by Revenue (Jan 2021)")
    plt.xlabel("Total Revenue")
    plt.ylabel("Source / Medium")
    plt.tight_layout()
    
    save_path = os.path.abspath("Report/sales_chart.png")
    plt.savefig(save_path)
    print(f"Chart saved to {save_path}")

if __name__ == "__main__":
    generate_chart()
