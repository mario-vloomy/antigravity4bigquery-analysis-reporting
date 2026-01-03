import os
# Correct ADK imports based on package inspection
from google.adk.models.google_llm import Gemini
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.function_tool import FunctionTool

from dev.bq_client import get_bq_client
from google.cloud import bigquery
import pandas as pd

# Helper function to be wrapped as a tool
def execute_bigquery_sql(query: str) -> str:
    """
    Executes a BigQuery SQL query and returns the results as CSV.
    
    Args:
        query: The SQL query to execute.
    
    Returns:
        A CSV string representation of the query result.
    """
    # Initialize client (uses our reusable client logic with SA/ADC)
    client = get_bq_client()
    
    print(f"Executing SQL: {query}")
    try:
        # Clean up potential markdown formatting
        cleaned_query = query.replace("```sql", "").replace("```", "").strip()
        
        query_job = client.query(cleaned_query)
        df = query_job.to_dataframe()
        return df.to_csv(index=False)
    except Exception as e:
        return f"Error executing query: {e}"

# Define the Agent Factory
def create_adk_agent():
    # Helper to get schema context
    dataset_id = "bigquery-public-data.ga4_obfuscated_sample_ecommerce"
    schema_context = f"""
    Table: `{dataset_id}.events_*` (sharded by date)
    Key Columns: event_date, event_name, user_pseudo_id, items (STRUCT), device (STRUCT), geo (STRUCT).
    Common Events: session_start, view_item, purchase.
    """

    # Initialize the model (wrapping Vertex AI / Gemini)
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    # 'model' arg is correct for Gemini Pydantic model
    model = Gemini(
        model="gemini-2.5-flash",
        project_id=project_id,
        location="us-central1"
    )

    # Initialize tools
    # Wrapping the function as a Tool
    bq_tool = FunctionTool(func=execute_bigquery_sql)

    # Create the Agent
    # LlmAgent usually takes 'model' and 'tools'
    agent = LlmAgent(
        name="bq_analyst",
        model=model,
        tools=[bq_tool],
        instruction=f"""
        You are an expert Data Analyst Agent using BigQuery.
        You have access to a tool 'execute_bigquery_sql' to run SQL queries.
        
        Dataset Context:
        {schema_context}
        
        When asked a question:
        1. IMMEDIATELY formulate a correct BigQuery Standard SQL query.
        2. Call the 'execute_bigquery_sql' tool.
        3. Analyze the returned CSV data.
        4. Answer the user's question based on the data.
        
        DO NOT GREET. Start working on the query immediately.
        """
    )
    
    return agent
