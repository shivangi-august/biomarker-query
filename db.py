import os
import clickhouse_connect
from clickhouse_connect.driver.exceptions import Error
from dotenv import load_dotenv
import sys

def connect_and_execute_clickhouse(query, params=None):
    client = None
    try:
        # Get database credentials from environment variables
        db_host = os.getenv('CLICKHOUSE_HOST')
        db_port = os.getenv('CLICKHOUSE_PORT')
        db_user = os.getenv('CLICKHOUSE_USER')
        db_password = os.getenv('CLICKHOUSE_PASSWORD')
        db_name = os.getenv('CLICKHOUSE_DB')

        # Connect to the ClickHouse database
        client = clickhouse_connect.get_client(
            host=db_host,
            user=db_user,
            password=db_password,
            secure=True,
            # multiquery=True  # Enable multi-query execution
        )

        # Execute the query
        result = client.query(query, params)

        return result.result_rows  # Access the rows from the query result

    except Error as e:
        print(f"Error connecting to the ClickHouse database: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if client:
            client.close()

    return None


sys.path.append(os.path.abspath(os.path.join(os.getcwd(), '..')))


load_dotenv()

# Get ClickHouse credentials from environment variables
host = os.getenv('CLICKHOUSE_HOST')
password = os.getenv('CLICKHOUSE_PASSWORD')
port = os.getenv('CLICKHOUSE_PORT')  # Default ClickHouse port is 9000
user = os.getenv('CLICKHOUSE_USER')
database = os.getenv('CLICKHOUSE_DB')

test_query = "SHOW TABLES;"
result = connect_and_execute_clickhouse(test_query)
if result:
    print("Table names in the ClickHouse database:")
    for row in result:
        print(row[0])  # Assuming each row is a tuple and the table name is the first element
else:
    print("No tables found in the ClickHouse database.")