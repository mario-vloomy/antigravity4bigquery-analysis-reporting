from dev.bq_client import get_bq_client
from google.cloud import bigquery
import pandas as pd
import vertexai
from vertexai.generative_models import GenerativeModel
import os

class GA4AnalysisAgent:
    def __init__(self, dataset_id: str = "bigquery-public-data.ga4_obfuscated_sample_ecommerce"):
        """
        Initializes the GA4 Analysis Agent.
        
        Args:
            dataset_id: The BigQuery dataset ID to analyze. 
                       Defaults to the public GA4 sample dataset.
        """
        self.client = get_bq_client()
        self.dataset_id = dataset_id
        
        # Initialize Vertex AI
        project_id = self.client.project
        vertexai.init(project=project_id, location="us-central1")
        self.model = GenerativeModel("gemini-1.5-flash")
        
    def run_query(self, query: str) -> pd.DataFrame:
        """Executes a SQL query and returns the result as a Pandas DataFrame."""
        print(f"Running query...")
        # Clean up code block markers if present
        cleaned_query = query.replace("```sql", "").replace("```", "").strip()
        query_job = self.client.query(cleaned_query)
        return query_job.to_dataframe()

    def generate_sql(self, question: str) -> str:
        """Generates a BigQuery SQL query from a natural language question using Gemini."""
        
        schema_context = f"""
        You are an expert BigQuery SQL generator.
        Table: `{self.dataset_id}.events_*` (sharded by date)
        
        Key Columns:
        - event_date (STRING, YYYYMMDD)
        - event_timestamp (INTEGER)
        - event_name (STRING)
        - event_params (RECORD, REPEATED) -> key, value
        - user_pseudo_id (STRING)
        - items (RECORD, REPEATED) -> item_id, item_name
        - geo (RECORD) -> country, city
        - device (RECORD) -> category, mobile_brand_name
        
        Common Event Names:
        - session_start, view_item, add_to_cart, begin_checkout, purchase
        
        Instructions:
        1. Generate valid BigQuery Standard SQL.
        2. Use `_TABLE_SUFFIX` to filter dates if implicit (e.g. use '20210101' as default start if not specified).
        3. Unnest `event_params` or `items` as needed.
        4. Return ONLY the SQL query, no markdown, no explanation.
        """
        
        prompt = f"""
        {schema_context}
        
        Question: {question}
        SQL:
        """
        
        response = self.model.generate_content(prompt)
        return response.text.strip()

    def ask(self, question: str) -> pd.DataFrame:
        """
        Answers a natural language question by generating and executing SQL.
        """
        print(f"Analyzing question: '{question}'")
        try:
            sql = self.generate_sql(question)
            print(f"Generated SQL:\n{sql}\n")
            return self.run_query(sql)
        except Exception as e:
            print(f"Error during analysis: {e}")
            return pd.DataFrame()

    def get_daily_active_users(self, start_date: str = '20210101', end_date: str = '20210131') -> pd.DataFrame:
        """
        Calculates Daily Active Users (DAU) for a given date range.
        Using table suffix for date partitioning (common in GA4 exports).
        """
        query = f"""
            SELECT
                event_date,
                COUNT(DISTINCT user_pseudo_id) AS active_users
            FROM
                `{self.dataset_id}.events_*`
            WHERE
                _TABLE_SUFFIX BETWEEN '{start_date}' AND '{end_date}'
            GROUP BY
                event_date
            ORDER BY
                event_date
        """
        return self.run_query(query)

    def get_top_selling_products(self, limit: int = 10) -> pd.DataFrame:
        """
        Finds the top selling products based on 'purchase' events.
        """
        query = f"""
            SELECT
                items.item_name,
                COUNT(*) as purchase_count
            FROM
                `{self.dataset_id}.events_*`,
                UNNEST(items) as items
            WHERE
                event_name = 'purchase'
            GROUP BY
                items.item_name
            ORDER BY
                purchase_count DESC
            LIMIT {limit}
        """
        return self.run_query(query)

    def get_event_counts(self, start_date: str = '20210101', end_date: str = '20210107') -> pd.DataFrame:
        """
        Counts occurrences of each event name.
        """
        query = f"""
            SELECT
                event_name,
                COUNT(*) as event_count
            FROM
                `{self.dataset_id}.events_*`
             WHERE
                _TABLE_SUFFIX BETWEEN '{start_date}' AND '{end_date}'
            GROUP BY
                event_name
            ORDER BY
                event_count DESC
        """
        return self.run_query(query)
