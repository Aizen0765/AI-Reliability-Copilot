import psycopg2

def main():
    try:
        # Connect to db
        conn = psycopg2.connect(
            host="localhost",
            database="reliability_copilot",
            user=""  # Add your username here if needed
        )
        cursor = conn.cursor()

        create_table_query = """
        CREATE TABLE IF NOT EXISTS traces (
            id SERIAL PRIMARY KEY,
            run_id VARCHAR(255) NOT NULL UNIQUE,
            agent_version VARCHAR(50) NOT NULL,
            steps JSONB NOT NULL,
            task_completed BOOLEAN DEFAULT TRUE,
            total_latency NUMERIC(6, 3),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        cursor.execute(create_table_query)
        conn.commit()
        
        print("Successfully created 'traces' table in PostgreSQL")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print("Error initializing database: ", e)

if __name__ == "__main__":
    main()