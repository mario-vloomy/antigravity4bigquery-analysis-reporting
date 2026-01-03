from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.function_tool import FunctionTool
from google.adk.models.google_llm import Gemini
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import os

def generate_chart(data_csv: str, chart_type: str, x_col: str, y_col: str, filename: str, hue_col: str = "", title: str = "") -> str:
    """
    Generates a chart from CSV data and saves it.
    
    Args:
        data_csv: The CSV data string.
        chart_type: 'bar', 'line', or 'scatter'.
        x_col: Column for X-axis.
        y_col: Column for Y-axis.
        filename: Output filename.
        hue_col: Column for grouping/coloring (optional).
        title: Chart title.
    """
    try:
        plt.switch_backend('Agg')
        df = pd.read_csv(io.StringIO(data_csv))
        
        if df.empty:
            return "Error: Data is empty. Cannot generate chart."
            
        # Handle empty hue
        if not hue_col:
            hue_col = None
        
        # Validation
        for col in [x_col, y_col]:
            if col not in df.columns:
                return f"Error: Column '{col}' not found. Available: {df.columns.tolist()}"
        
        if hue_col and hue_col not in df.columns:
            return f"Error: Hue Column '{hue_col}' not found."

        plt.figure(figsize=(10, 6))
        sns.set_theme(style="whitegrid")
        
        # Font setup
        import matplotlib
        if os.path.exists('/System/Library/Fonts/Supplemental/Arial Unicode.ttf'):
            matplotlib.rc('font', family='Arial Unicode MS')
            
        # Plotting
        if chart_type == 'bar':
            sns.barplot(data=df, x=x_col, y=y_col, hue=hue_col, palette="viridis")
        elif chart_type == 'line':
            sns.lineplot(data=df, x=x_col, y=y_col, hue=hue_col, marker="o", palette="viridis")
        elif chart_type == 'scatter':
            sns.scatterplot(data=df, x=x_col, y=y_col, hue=hue_col, palette="viridis")
        else:
            return f"Error: Unsupported chart_type '{chart_type}'"
            
        plt.title(title if title else f"{y_col} vs {x_col}")
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        
        # Rotate x-labels if many categories
        if len(df[x_col].unique()) > 5:
            plt.xticks(rotation=45)
            
        plt.tight_layout()
        
        if not filename.endswith('.png'):
            filename += '.png'
        
        save_path = os.path.abspath(filename)
        plt.savefig(save_path)
        plt.close()
        return save_path
        
    except Exception as e:
        return f"Error creating chart: {e}"

def create_chart_generator_agent(model_name: str = "gemini-2.5-flash") -> LlmAgent:
    instruction = """
    You are a Data Visualization Specialist.
    Your task is to visualize the provided CSV data to best communicate insights.
    
    You have a tool `generate_chart(data_csv, chart_type, x_col, y_col, filename, hue_col=None, title="")`.
    
    1. Analyze the user request and the data structure.
    2. Choose the best `chart_type`:
       - 'bar': Comparing categories.
       - 'line': Trends over time.
       - 'scatter': Correlations.
    3. Use `hue_col` if you need to compare groups (e.g. Top 10 vs Bottom 10).
    4. Call the tool and return the output path.
    """
    
    model = Gemini(model=model_name)
    tools = [FunctionTool(func=generate_chart)]
    
    agent = LlmAgent(
        name="chart_generator",
        model=model,
        tools=tools,
        instruction=instruction
    )
    return agent
