from dev.bq_client import get_bq_client

def check_bigquery_connection():
    print("Initializing BigQuery Client...")
    try:
        # Use our reusable client which handles env vars and ADC
        client = get_bq_client()
        
        print(f"Connected to project: {client.project}")
        print("Running a test query...")
        
        # Test query on a public dataset
        query = """
            SELECT name 
            FROM `bigquery-public-data.usa_names.usa_1910_2013` 
            LIMIT 5
        """
        
        query_job = client.query(query)
        
        print("Query results:")
        for row in query_job:
            print(f"- {row.name}")
            
        print("\nSUCCESS: Access to BigQuery is verified!")
        
    except Exception as e:
        print("\nERROR: Could not connect to BigQuery.")
        print(f"Details: {e}")
        print("\nTroubleshooting Tips:")
        print("1. Ensure you have run: gcloud auth application-default login")
        print("2. Or set GOOGLE_APPLICATION_CREDENTIALS to your key file path.")

if __name__ == "__main__":
    check_bigquery_connection()
