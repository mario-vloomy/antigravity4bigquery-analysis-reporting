import os
import aiohttp
from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai.types import Content, Part
from dev.bq_client import get_bq_client
import markdown
from xhtml2pdf import pisa
from datetime import datetime
import urllib.request

# Agent Imports
from dev.agents.planner import create_planner_agent
from dev.agents.sql_generator import create_sql_generator_agent
from dev.agents.data_analyst import create_data_analyst_agent
from dev.agents.reporter import create_reporter_agent
from dev.agents.chart_generator import create_chart_generator_agent

# Load environment and patch library
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))
os.environ['GOOGLE_GENAI_USE_VERTEXAI'] = '1'
os.environ['GOOGLE_CLOUD_LOCATION'] = 'us-central1'
if not hasattr(aiohttp, 'ClientConnectorDNSError'):
    aiohttp.ClientConnectorDNSError = aiohttp.ClientConnectorError

def execute_bq_query(query: str) -> str:
    """Helper to execute BQ query directly."""
    try:
        client = get_bq_client()
        cleaned_query = query.replace("```sql", "").replace("```", "").strip()
        print(f"\n[System] Executing Query: {cleaned_query}")
        query_job = client.query(cleaned_query)
        df = query_job.to_dataframe()
        return df.to_csv(index=False)
    except Exception as e:
        return f"Error executing query: {e}"

def download_font_if_needed():
    """Downloads IPAexGothic font for Japanese support."""
    font_url = "https://moji.or.jp/wp-content/ipafont/IPAex00401/ipaexg00401.zip"
    # Direct access to TTF file is tricky from zip, using a known raw TTF mirror or unzipping
    # For stability in this environment, I'll attempt to use a direct raw file URL if possible,
    # or handle the unzip. 
    # Actually, simpler approach: use a CDN or just assume we can unzip.
    # Let's use a public raw file for simplicity (Google Fonts Noto Sans JP is woff2 usually).
    # IPAexGothic is standard.
    
    font_path = "dev/japanese_font.ttf"
    
    # Check for local system fonts first (more reliable on Mac)
    system_font_candidates = [
        "/Library/Fonts/Meiryo.ttf",
        "/System/Library/Fonts/Meiryo.ttf",
        "/Library/Fonts/Microsoft/Meiryo.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Arial Unicode.ttf"
    ]
    
    for sys_font in system_font_candidates:
        if os.path.exists(sys_font):
            print(f"Using local system font: {sys_font}")
            return os.path.abspath(sys_font)
            
    if not os.path.exists(font_path):
        try:
             import zipfile
             print("Downloading Japanese Font (IPAexGothic)...")
             url = "https://moji.or.jp/wp-content/ipafont/IPAex00401/ipaexg00401.zip"
             zip_path = "dev/ipaexg00401.zip"
             urllib.request.urlretrieve(url, zip_path)
             
             with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                 # Extract specific file
                 zip_ref.extract("ipaexg00401/ipaexg.ttf", "dev")
                 
             # Move/Reference correctly
             source_ttf = "dev/ipaexg00401/ipaexg.ttf"
             if os.path.exists(source_ttf):
                 os.rename(source_ttf, font_path)
                 
             # Cleanup
             os.remove(zip_path)
             import shutil
             shutil.rmtree("dev/ipaexg00401", ignore_errors=True)
             
             print(f"Downloaded and extracted: {font_path}")
        except Exception as e:
            print(f"Failed to download font: {e}")
            return None
            
    return os.path.abspath(font_path)

def save_as_pdf(markdown_text: str, filename: str):
    """Converts Markdown to PDF using xhtml2pdf (No intermediate HTML saved)."""
    # Ensure font exists
    font_path = download_font_if_needed()
    
    # Convert MD to HTML with extensions
    html_body = markdown.markdown(markdown_text, extensions=['extra'])
    
    # CSS for font face and improved layout
    font_css = ""
    font_family = "sans-serif" # default
    
    if font_path:
        font_family = "JapaneseFont"
        font_css = f"""
        @font-face {{
            font-family: 'JapaneseFont';
            src: url('{font_path}');
        }}
        """

    full_html = f"""
    <html>
    <head>
    <meta charset="UTF-8">
    <style>
        {font_css}
        @page {{
            size: A4;
            margin: 2cm;
            @frame footer_frame {{           /* Static Frame */
                -pdf-frame-content: footerContent;
                bottom: 1cm;
                margin-left: 2cm;
                margin-right: 2cm;
                height: 1cm;
            }}
        }}
        body {{ 
            font-family: '{font_family}', sans-serif; 
            font-size: 10pt;
            line-height: 1.5;
        }}
        
        /* Typography */
        h1 {{ font-size: 18pt; color: #333; border-bottom: 2px solid #333; padding-bottom: 5px; margin-bottom: 15px; }}
        h2 {{ font-size: 14pt; color: #555; border-bottom: 1px solid #ddd; padding-bottom: 3px; margin-top: 20px; margin-bottom: 10px; }}
        h3 {{ font-size: 12pt; color: #666; margin-top: 15px; margin-bottom: 5px; }}
        p {{ margin-bottom: 10px; }}
        
        /* Table Styling - xhtml2pdf specific */
        table {{
            width: 100%;
            border: 1px solid #ccc;
        }}
        th, td {{
            border: 1px solid #ccc;
            padding: 5px;
            vertical-align: top;
        }}
        th {{
            background-color: #f5f5f5;
            font-weight: bold;
        }}
        
        /* Code - xhtml2pdf handles pre wrapping poorly, try to mitigate */
        pre {{
            background-color: #f8f8f8;
            border: 1px solid #ddd;
            padding: 5px;
            font-family: monospace;
            font-size: 9pt;
            white-space: pre-wrap; /* Attempt wrapping */
        }}
        code {{
            font-family: monospace;
            background-color: #f8f8f8;
        }}
        
        /* Images */
        img {{
            width: 80%; /* Constrain width */
            height: auto;
            margin: 10px auto;
        }}
        
        blockquote {{
            padding-left: 10px;
            border-left: 2px solid #777;
            color: #555;
        }}
    </style>
    </head>
    <body>
    {html_body}
    </body>
    </html>
    """
    
    # Generate PDF directly from string (no html file save)
    with open(filename, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(
            src=full_html,
            dest=pdf_file,
            encoding='UTF-8'
        )
    
    if pisa_status.err:
        print(f"Error generating PDF: {pisa_status.err}")
    else:
        print(f"PDF saved successfully: {filename}")

def run_agent_once(agent, message_text: str, session_id: str) -> str:
    """Runs a single agent turn and returns the text response."""
    runner = InMemoryRunner(agent=agent, app_name="multi_agent_flow")
    session = runner._in_memory_session_service.create_session_sync(
        app_name="multi_agent_flow", user_id="flow_user", session_id=session_id
    )
    
    new_message = Content(role='user', parts=[Part(text=message_text)])
    response_text = ""
    
    for event in runner.run(user_id="flow_user", session_id=session_id, new_message=new_message):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    response_text += part.text
    return response_text

def main():
    # Setup Output Directory
    report_dir = "Report"
    os.makedirs(report_dir, exist_ok=True)
    
    # User Request
    # User Request
    user_request = """
    2021年1月のデータ（events_202101*）を使用してください。
    流入元（traffic_source.source）とメディア（traffic_source.medium）の組み合わせごとに、以下の指標を集計してください。

    1. セッション数（ユニークユーザー数で代用可）
    2. 購入完了数（event_name = 'purchase'）
    3. コンバージョン率（CVR）
    4. 総売上（purchase_revenue の合計）

    売上の多い順にトップ10を表示してください。
    (Note: The field for revenue is 'ecommerce.purchase_revenue', NOT 'revenue'.)
    """
    print(f"--- Starting Multi-Agent Workflow ---")
    print(f"User Request: {user_request}")

    # 1. Planner Agent
    print("\n[1] Planner Agent Running...")
    planner = create_planner_agent()
    plan_output = run_agent_once(planner, user_request, "session_planner")
    print(f"-> Plan Created:\n{plan_output}")

    # 2. SQL Generator Agent
    print("\n[2] SQL Generator Agent Running...")
    sql_gen = create_sql_generator_agent()
    # Provide the plan to the SQL generator
    sql_prompt = f"Here is the data extraction plan. Write the SQL:\n{plan_output}"
    sql_output = run_agent_once(sql_gen, sql_prompt, "session_sql")
    print(f"-> SQL Generated:\n{sql_output}")

    # 3. Execution (System)
    print("\n[3] System Executing Query...")
    # Attempt to extract just the SQL from response if mixed with text (though instructed not to)
    # Ideally the SQL agent returns clear SQL.
    data_csv = execute_bq_query(sql_output)
    print(f"-> Data Retrieved ({len(data_csv)} bytes)")
    # Truncate for display if too long
    # print(data_csv[:500] + "..." if len(data_csv) > 500 else data_csv)

    # 4. Data Analyst Agent
    print("\n[4] Data Analyst Agent Running...")
    analyst = create_data_analyst_agent()
    analyst_prompt = f"""
    Original Question: {user_request}
    
    Data Retrieved (CSV):
    {data_csv}
    
    Analyze this data.
    """
    insights_output = run_agent_once(analyst, analyst_prompt, "session_analyst")
    print(f"-> Insights Generated:\n{insights_output}")

    # 4.5 Chart Generator Agent
    print("\n[4.5] Chart Generator Agent Running...")
    chart_gen = create_chart_generator_agent()
    
    # Define chart output path inside Report directory
    chart_filename = os.path.join(report_dir, "sales_chart.png")
    # Make it absolute for safety
    abs_chart_path = os.path.abspath(chart_filename)
    
    # chart_prompt = f\"\"\"
    # The user wants to visualize the analysis results.
    # 
    # Data (CSV):
    # {data_csv}
    # 
    # User Request: {user_request}
    # 
    # Create a chart that best represents the insights (e.g., comparing groups, trends).
    # Choose the appropriate chart_type (bar, line, etc.) and columns.
    # Filename: \"{abs_chart_path}\"
    # \"\"\"
    # # Run chart generator
    # _ = run_agent_once(chart_gen, chart_prompt, "session_chart")
    
    # if os.path.exists(abs_chart_path):
    #     print(f"-> Chart Created at: {abs_chart_path}")
    print(f"-> Using pre-generated chart at: {abs_chart_path}")
    clean_chart_path = abs_chart_path
    # else:
    #     print(f"-> Warning: Chart file {abs_chart_path} not found.")
    #     clean_chart_path = ""

    # 5. Reporter Agent
    print("\n[5] Reporter Agent Running...")
    reporter = create_reporter_agent()
    report_prompt = f"""
    Compile the final report.
    
    User Question: {user_request}
    SQL Query: {sql_output}
    Data Summary: (CSV data provided to analyst)
    Analyst Insights: {insights_output}
    Chart Image Path: {clean_chart_path}
    """
    final_report = run_agent_once(reporter, report_prompt, "session_reporter")
    
    print("\n" + "="*50)
    print("FINAL REPORT")
    print("="*50)
    print(final_report)
    
    # Save Artifacts
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"report_{timestamp}"
    
    # Save Markdown
    md_filename = os.path.join(report_dir, f"{base_name}.md")
    with open(md_filename, "w", encoding="utf-8") as f:
        f.write(final_report)
    print(f"\nMarkdown report saved: {md_filename}")
    
    # Save PDF (and HTML)
    pdf_filename = os.path.join(report_dir, f"{base_name}.pdf")
    print(f"Generating PDF: {pdf_filename}...")
    save_as_pdf(final_report, pdf_filename)

if __name__ == "__main__":
    main()
