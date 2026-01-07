import psycopg2
import sys
import os

# Database Connection String
DB_CONN = "postgresql://neondb_owner:npg_h5Wex3KqAyBj@ep-polished-cloud-adl6qoji-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

def run_sql_file(file_path):
    print(f"Executing {file_path}...")
    try:
        with open(file_path, 'r') as f:
            sql_content = f.read()
            
        with psycopg2.connect(DB_CONN) as conn:
            with conn.cursor() as cur:
                cur.execute(sql_content)
                
                # If it's a SELECT query, try to fetch and print results
                if sql_content.strip().upper().startswith("SELECT") or "SELECT" in sql_content.upper():
                    try:
                        results = cur.fetchall()
                        # Get column names
                        colnames = [desc[0] for desc in cur.description]
                        print(f"{' | '.join(colnames)}")
                        print("-" * 50)
                        for row in results:
                            print(f"{' | '.join(map(str, row))}")
                    except psycopg2.ProgrammingError:
                        # No results to fetch (e.g. INSERT/UPDATE/CREATE)
                        pass
                
            conn.commit()
        print(f"Successfully executed {file_path}")
    except Exception as e:
        print(f"Error executing {file_path}: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_sql.py <sql_file>")
        sys.exit(1)
    
    run_sql_file(sys.argv[1])
