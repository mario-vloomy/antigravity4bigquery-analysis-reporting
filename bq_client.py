from google.cloud import bigquery
from google.oauth2 import service_account
from typing import Optional
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

def get_bq_client(project_id: Optional[str] = None) -> bigquery.Client:
    """
    Returns a BigQuery client authenticated via Service Account or ADC.
    
    Args:
        project_id: Optional. The Google Cloud Project ID. 
                   If None, it tries to get it from GOOGLE_CLOUD_PROJECT env var.
    
    Returns:
        bigquery.Client: Authenticated BigQuery client.
    """
    if project_id is None:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")

    credentials = None
    sa_key_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if sa_key_path:
        # Check if path is relative and resolve it relative to CWD or script?
        # Standard practice: Relative to CWD if running script, but let's be robust.
        if not os.path.isabs(sa_key_path):
             # Assuming the env var is relative to the project root where we run scripts
             pass 
        
        try:
            print(f"Loading credentials from: {sa_key_path}")
            credentials = service_account.Credentials.from_service_account_file(sa_key_path)
        except Exception as e:
            print(f"Warning: Failed to load service account key: {e}")
            print("Falling back to ADC...")

    # If credentials is None, Client falls back to ADC logic or explicit project auth
    if credentials:
        return bigquery.Client(project=project_id, credentials=credentials)
    else:
        return bigquery.Client(project=project_id)

if __name__ == "__main__":
    # Test the client
    try:
        client = get_bq_client()
        print(f"Successfully created client for project: {client.project}")
    except Exception as e:
        print(f"Failed to create client: {e}")
