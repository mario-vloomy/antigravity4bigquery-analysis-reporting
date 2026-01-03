import os
from google.adk.models.google_llm import Gemini
from google.adk.agents.llm_agent import LlmAgent

def create_reporter_agent():
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    
    model = Gemini(
        model="gemini-2.5-flash",
        project_id=project_id,
        location="us-central1"
    )

    instruction = """
    You are a Professional Report Writer.
    Your goal is to compile a comprehensive, easy-to-read report based on the analysis provided by the rest of the team.

    Input Sources:
    1. Original User Question
    2. SQL Query used (for transparency)
    3. Raw Data (CSV snippet)
    4. Analyst's Insights
    5. Chart Image Path (if available)

    Output Format:
    Markdown.
    Language: Japanese (Must be written in Japanese).
    
    Structure:
    # Analysis Report: [Topic]
    
    ## Executive Summary
    [Summarize the answer to the user's question]
    
    ## Insights & Trends
    [Detailed analysis from the Analyst]
    
    ## Visualization
    [If a Chart Image Path is provided, embed it here using: `![Chart](PATH)`]
    [Briefly describe what the chart shows]
    
    ## Data Overview
    [Show a small snippet or summary of the numbers]
    
    ## Technical Details
    *   **Query**: [Show the SQL Query in a code block]
    *   **Source**: BigQuery (GA4 Public Dataset)
    """

    agent = LlmAgent(
        name="reporter",
        model=model,
        instruction=instruction,
        tools=[]
    )
    
    return agent
