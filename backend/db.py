import psycopg2

def main():
    try:
        #Connect to db
        conn = psycopg2.connect(
            host="localhost",
            database="reliability_copilot",
            user=""
        )
        cursor = conn.cursor()
        
        create_table_query = """
        CREATE TABLE IF NOT EXISTS traces (
            id SERIAL PRIMARY KEY,
            trace_id VARCHAR(255) NOT NULL,
            version VARCHAR(50) NOT NULL,
            user_prompt TEXT NOT NULL,
            final_response TEXT NOT NULL,
            messages_dump JSONB NOT NULL,
            latency_seconds NUMERIC(6, 3),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        cursor.execute(create_table_query)
        conn.commit()
        
        print("Successfully created 'traces' table in PostgreSQL!")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print("Error initializing database: ", e)

main()