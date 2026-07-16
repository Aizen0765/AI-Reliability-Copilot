from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import psycopg2
from psycopg2.extras import Json
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#dbconnection
def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="reliability_copilot",
        user="" 
    )


class TraceCreateSchema(BaseModel):
    trace_id: str
    version: str
    user_prompt: str
    final_response: str
    messages_dump: List[Dict[str, Any]]
    latency_seconds: float

#member1 ingestion endpoint
@app.post("/api/traces")
async def save_trace(trace: TraceCreateSchema):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = """
        INSERT INTO traces (trace_id, version, user_prompt, final_response, messages_dump, latency_seconds)
        VALUES (%s, %s, %s, %s, %s, %s);
        """
        
        cursor.execute(query, (
            trace.trace_id,
            trace.version,
            trace.user_prompt,
            trace.final_response,
            Json(trace.messages_dump), 
            trace.latency_seconds
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("Successfully logged trace for version: ", trace.version)
        return {"status": "success", "message": "Trace logged to PostgreSQL"}
        
    except Exception as e:
        print("Database insertion failed: ", e)
        raise HTTPException(status_code=500, detail="Database insertion failed")

def main():
    print("Starting FastAPI Backend Server...")
    uvicorn.run(app, host="127.0.0.1", port=8000) #Runs server on port 8000

main()