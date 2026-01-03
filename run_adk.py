import os
import aiohttp
from dotenv import load_dotenv

# Monkey-patch aiohttp for google-genai compatibility
if not hasattr(aiohttp, 'ClientConnectorDNSError'):
    aiohttp.ClientConnectorDNSError = aiohttp.ClientConnectorError

# Load environment variables from .env
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Set Vertex AI specific environment variables required by google-genai
os.environ['GOOGLE_GENAI_USE_VERTEXAI'] = '1'
os.environ['GOOGLE_CLOUD_LOCATION'] = 'us-central1'

from google.adk.runners import InMemoryRunner
from dev.adk_agent import create_adk_agent
from google.genai.types import Content, Part

def main():
    print("--- Starting ADK Agent ---")
    
    try:
        agent = create_adk_agent()
        print(f"Agent created successfully: {agent.name}")
        # Gemini object stores model name in 'model' field
        print(f"Model: {agent.model.model}")
        
        # Validate tools
        print(f"Tools Registered: {[t.name for t in agent.tools]}")
        
        # Specific query requested by user
        question_text = "2020-11-01〜2020-11-07の期間におけるデイリーアクティブユーザー数（ユニーク）を教えて"
        print(f"\nQuestion: {question_text}")
        
        # Wrap in Content/Part with explicit role
        new_message = Content(role='user', parts=[Part(text=question_text)])
        print(f"New Message Object: {new_message}")
        
        # Use InMemoryRunner to handle context/session complexity
        runner = InMemoryRunner(agent=agent, app_name="adk_test")
        
        # Create a session first
        session = runner._in_memory_session_service.create_session_sync(
            app_name="adk_test",
            user_id="test_user"
        )
        print(f"Session created: {session.id}")
        
        print("\nAgent Events:")
        # Runner.run returns a standard generator
        for event in runner.run(
            user_id="test_user", 
            session_id=session.id, 
            new_message=new_message
        ):
            print(f"\n--- Event: {event.author} ---")
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(f"Text: {part.text}")
                    if part.function_call:
                        print(f"Function Call: {part.function_call.name}")
                    if part.function_response:
                        print(f"Function Response: {part.function_response.name}")
            else:
                 print(event)
            
    except Exception as e:
        print(f"Error executing agent: {e}")

if __name__ == "__main__":
    main()
