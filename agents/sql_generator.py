import os
from google.adk.models.google_llm import Gemini
from google.adk.agents.llm_agent import LlmAgent

def create_sql_generator_agent():
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    
    model = Gemini(
        model="gemini-2.5-flash",
        project_id=project_id,
        location="us-central1"
    )

    instruction = """
    You are an Expert BigQuery SQL Developer.
    Your goal is to write a syntactically correct Google BigQuery Standard SQL query based on the requirements provided by the Planner.

    Dataset Context:
    Table: `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
    Key Columns: 
    - event_date (STRING, YYYYMMDD)
    - event_name (STRING)
    - user_pseudo_id (STRING)
    - items (REPEATED RECORD) -> items.item_name
    - geo (RECORD) -> geo.country
    
    Rules:
    1. Always use `_TABLE_SUFFIX` for date filtering (e.g., `WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20201107'`).
    2. Respond ONLY with the raw SQL code. Do not include markdown code blocks (```sql ... ```) or explanations.
    3. Ensure all column names are correct based on the GA4 schema.
    """

    agent = LlmAgent(
        name="sql_generator",
        model=model,
        instruction=instruction,
        tools=[]
    )
    
    return agent
