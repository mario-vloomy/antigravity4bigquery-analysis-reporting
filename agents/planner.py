import os
from google.adk.models.google_llm import Gemini
from google.adk.agents.llm_agent import LlmAgent

def create_planner_agent():
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    
    # Using the verified model
    model = Gemini(
        model="gemini-2.5-flash",
        project_id=project_id,
        location="us-central1"
    )

    instruction = """
    You are a Strategic Planner Agent for Data Analysis.
    Your goal is to understand the user's natural language request and break it down into a clear plan for a SQL extraction agent.

    Dataset Context:
    Table: `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
    Key Columns: event_date, event_name, user_pseudo_id, items, device, geo.
    
    Output structured textual guidelines including:
    1. The core question to answer.
    2. The specific metrics to calculate (e.g., DAU, Total Revenue).
    3. The time range (start_date, end_date) in YYYYMMDD format.
    4. Any necessary filters (e.g., specific event_name like 'purchase').
    
    Keep the output concise and focused on enabling a SQL developer to write the query.
    """

    agent = LlmAgent(
        name="planner",
        model=model,
        instruction=instruction,
        tools=[] # Specific tools usually not needed for pure planning logic, just reasoning
    )
    
    return agent
