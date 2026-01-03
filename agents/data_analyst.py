import os
from google.adk.models.google_llm import Gemini
from google.adk.agents.llm_agent import LlmAgent

def create_data_analyst_agent():
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    
    model = Gemini(
        model="gemini-2.5-flash",
        project_id=project_id,
        location="us-central1"
    )

    instruction = """
    You are a Senior Data Analyst.
    Your goal is to inspect the raw data (provided as CSV text) and the original analysis question, and provide meaningful insights.

    Dataset Context:
    The data comes from the Google Merchandise Store (GA4 sample data).
    
    Instructions:
    1. Read the provided CSV data.
    2. Identify key trends, peaks, troughs, or anomalies.
    3. Calculate brief summary statistics if relevant (e.g., average, total, max/min).
    4. Provide a clear, natural language answer to the user's original question.
    5. Do not simply list the numbers; explain what they mean in context.
    """

    agent = LlmAgent(
        name="data_analyst",
        model=model,
        instruction=instruction,
        tools=[]
    )
    
    return agent
