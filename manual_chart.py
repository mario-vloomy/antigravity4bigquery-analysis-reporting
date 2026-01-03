
from google.cloud import bigquery
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os

def generate_chart():
    client = bigquery.Client()
    
    sql = """
WITH
  raw_item_sales AS (
    SELECT
      item.item_id,
      item.item_name,
      item.quantity,
      TIMESTAMP_MICROS(event_timestamp) AS event_timestamp
    FROM
      `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`,
      UNNEST(items) AS item
    WHERE
      item.quantity > 0
      AND item.item_id IS NOT NULL
      AND (
        (_TABLE_SUFFIX BETWEEN '20201101' AND '20210131')
      )
      AND event_name = 'purchase'
  ),
  item_total_sales AS (
    SELECT
      item_id,
      item_name,
      SUM(quantity) AS total_quantity_sold
    FROM
      raw_item_sales
    GROUP BY
      item_id,
      item_name
  ),
  top_and_bottom_item_details AS (
    (
      SELECT
        item_id,
        item_name,
        total_quantity_sold,
        'Top 10' AS rank_group
      FROM
        item_total_sales
      ORDER BY
        total_quantity_sold DESC
      LIMIT 10
    )
    UNION ALL
    (
      SELECT
        item_id,
        item_name,
        total_quantity_sold,
        'Bottom 10' AS rank_group
      FROM
        item_total_sales
      ORDER BY
        total_quantity_sold ASC
      LIMIT 10
    )
  )
SELECT
  tbi.item_id,
  tbi.item_name,
  tbi.rank_group,
  FORMAT_TIMESTAMP('%A', ris.event_timestamp) AS sale_day_of_week,
  EXTRACT(HOUR FROM ris.event_timestamp) AS sale_hour_of_day,
  SUM(ris.quantity) AS quantity_sold_by_timing
FROM
  raw_item_sales AS ris
JOIN
  top_and_bottom_item_details AS tbi
ON
  ris.item_id = tbi.item_id
GROUP BY
  tbi.item_id,
  tbi.item_name,
  tbi.rank_group,
  sale_day_of_week,
  sale_hour_of_day
ORDER BY
  tbi.rank_group DESC,
  sale_day_of_week,
  sale_hour_of_day
    """
    
    print("Executing query...")
    df = client.query(sql).to_dataframe()
    
    if df.empty:
        print("No data found.")
        return

    print(f"Data retrieved: {len(df)} rows.")
    
    # Plotting
    plt.figure(figsize=(14, 8))
    sns.set_theme(style="whitegrid")
    
    # Use heatmaps/line plots for timing? 
    # Or just a faceted plot.
    # Group by rank_group and Hour
    
    # Aggregate for clearer viz: distinct Top 10 vs Bottom 10 behavior by Hour
    df_agg = df.groupby(['rank_group', 'sale_hour_of_day'])['quantity_sold_by_timing'].sum().reset_index()
    
    sns.lineplot(data=df_agg, x='sale_hour_of_day', y='quantity_sold_by_timing', hue='rank_group', marker='o')
    
    plt.title("Sales Timing by Hour (Top 10 vs Bottom 10 Items)")
    plt.xlabel("Hour of Day")
    plt.ylabel("Total Quantity Sold")
    plt.xticks(range(0, 24))
    plt.grid(True)
    
    save_path = os.path.abspath("Report/sales_chart.png")
    plt.savefig(save_path)
    print(f"Chart saved to {save_path}")

if __name__ == "__main__":
    generate_chart()
