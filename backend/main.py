import os
import sys
import json
import psycopg2
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# 1. SETUP PATHS CORRECTLY
backend_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(backend_dir) 
eval_engine_dir = os.path.join(project_root, "evaluation-engine")

src_dir = os.path.join(project_root, "src")
rag_dir = os.path.join(src_dir, "rag")

# Append all the required directories to sys.path
sys.path.append(backend_dir)
sys.path.append(project_root) 
sys.path.append(eval_engine_dir)
sys.path.append(os.path.join(eval_engine_dir, "patterns"))
sys.path.append(os.path.join(eval_engine_dir, "parser"))
sys.path.append(os.path.join(eval_engine_dir, "classifier"))

sys.path.append(src_dir)
sys.path.append(rag_dir)

from pattern_matcher import match_patterns
from classifier import classify            
from report_builder import build_report      

from explanation_retriever import ExplanationRetriever
from explanation_generator import Generator as RAGGenerator

dotenv_path = os.path.join(project_root, 'agent', '.env')
load_dotenv(dotenv_path=dotenv_path)

app = FastAPI(title="AI Reliability Copilot - Backend Server")


#DATABASE CONNECTION
def get_db_connection():
    try:
        # Step A: Attempt to connect using native sockets with your Mac system user profile
        return psycopg2.connect(
            host="localhost",
            database="reliability_copilot",
            user="enterusername" 
        )
    except Exception:
        try:
            return psycopg2.connect(
                host="localhost",
                database="reliability_copilot",
                user="postgres",
                password=""
            )
        except Exception as e:
            print("Database Connection Error:", e)
            raise HTTPException(
                status_code=500, 
                detail=f"Failed to connect to the PostgreSQL trace database: {str(e)}"
            )

# --- PYDANTIC SCHEMAS ---
class ToolStepSchema(BaseModel):
    tool: str
    args: Dict[str, Any]
    output: str
    status: str
    timestamp_start: float
    timestamp_end: float

class TraceLogSchema(BaseModel):
    run_id: str
    agent_version: str
    steps: List[ToolStepSchema]
    task_completed: bool
    total_latency: float

class EvaluationRequest(BaseModel):
    trace_id_a: str
    trace_id_b: str


# --- ENDPOINTS ---

@app.post("/api/traces")
async def log_agent_trace(trace: TraceLogSchema):
    """
    Endpoint called by Member 1's agent loop to store execution steps in PostgreSQL.
    """
    import json
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Convert Pydantic steps list into a JSON string for the JSONB database column
        steps_json = json.dumps([step.dict() for step in trace.steps])
        
        cursor.execute(
            """
            INSERT INTO traces (run_id, agent_version, steps, task_completed, total_latency)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (run_id) DO UPDATE 
            SET agent_version = EXCLUDED.agent_version, 
                steps = EXCLUDED.steps, 
                task_completed = EXCLUDED.task_completed, 
                total_latency = EXCLUDED.total_latency;
            """,
            (trace.run_id, trace.agent_version, steps_json, trace.task_completed, trace.total_latency)
        )
        conn.commit()
        return {"status": "success", "message": f"Trace {trace.run_id} logged successfully."}
    except Exception as e:
        conn.rollback()
        print("Error logging trace:", e)
        raise HTTPException(status_code=500, detail=f"Database write failure: {str(e)}")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/traces")
async def get_all_traces():
    """
    Utility endpoint to view saved database runs and gather test IDs easily.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT run_id, agent_version, task_completed, total_latency FROM traces ORDER BY id DESC LIMIT 50;")
        rows = cursor.fetchall()
        
        traces = []
        for r in rows:
            traces.append({
                "run_id": r[0],
                "agent_version": r[1],
                "task_completed": r[2],
                "total_latency": float(r[3]) if r[3] else 0.0
            })
        return {"traces": traces}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.post("/api/evals/compare")
async def evaluate_stored_traces(req: EvaluationRequest):
    """
    Fetches historical execution runs, translates schema structures dynamically,
    runs evaluation engine pattern checks, and triggers Member 3's RAG system.
    """
    import json
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 1. Fetch Trace A from DB
        cursor.execute("SELECT run_id, agent_version, steps, task_completed, total_latency FROM traces WHERE run_id = %s;", (req.trace_id_a,))
        row_a = cursor.fetchone()
        
        # 2. Fetch Trace B from DB
        cursor.execute("SELECT run_id, agent_version, steps, task_completed, total_latency FROM traces WHERE run_id = %s;", (req.trace_id_b,))
        row_b = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not row_a or not row_b:
            raise HTTPException(status_code=404, detail="One or both of the requested trace IDs could not be found in the database.")
        
        def format_for_eval(row):
            raw_steps = row[2]
            if isinstance(raw_steps, str):
                raw_steps = json.loads(raw_steps)
            elif not raw_steps:
                raw_steps = []
                
            formatted_steps = []
            for step in raw_steps:
                ts_start = step.get("timestamp_start", 0) or 0
                ts_end = step.get("timestamp_end", 0) or 0
                calculated_tool_latency = int((ts_end - ts_start) * 1000)

                formatted_steps.append({
                    "type": "tool_call",                  
                    "tool": step.get("tool"),
                    "arguments": step.get("args", {}),     
                    "output": step.get("output"),
                    "status": step.get("status"),
                    "timestamp_start": ts_start,
                    "timestamp_end": ts_end,
                    "latency_ms": calculated_tool_latency if calculated_tool_latency > 0 else 10 # Default fallbacks
                })
                
            latency_sec = float(row[4]) if row[4] else 0.1
            latency_ms = int(latency_sec * 1000) if latency_sec > 0 else 100
            
            return {
                "run_id": row[0],
                "agent_version": row[1] if row[1] else "v1.0",
                "steps": formatted_steps,
                "task_completed": bool(row[3]),
                "total_latency": latency_sec,
                "latency_ms": latency_ms,                 
                "final_agent_response": "Simulation run processed successfully."
            }
        
        trace_a_dict = format_for_eval(row_a)
        trace_b_dict = format_for_eval(row_b)
        
        result = match_patterns(trace_a_dict, trace_b_dict)
        
        classification = classify(result["findings"])
        evaluation_report_dict = build_report(trace_a_dict, trace_b_dict, result["findings"], classification)
        
        evaluation_report_dict["task_id"] = "customer_support_verification"
                
        if "metrics" in evaluation_report_dict:
            evaluation_report_dict["metrics"]["latency_delta_pct"] = evaluation_report_dict["metrics"].get("latency_change_pct", 0.0)
            
            evaluation_report_dict["metrics"]["latency_ms_a"] = trace_a_dict["latency_ms"]
            evaluation_report_dict["metrics"]["latency_ms_b"] = trace_b_dict["latency_ms"]
            

            cost_a = sum(float(step.get("arguments", {}).get("cost", 0.0) or step.get("cost", 0.0) or 0.0) for step in trace_a_dict.get("steps", []))
            cost_b = sum(float(step.get("arguments", {}).get("cost", 0.0) or step.get("cost", 0.0) or 0.0) for step in trace_b_dict.get("steps", []))
            
            if cost_a == 0.0: cost_a = float(trace_a_dict.get("cost", 0.0) or 0.0)
            if cost_b == 0.0: cost_b = float(trace_b_dict.get("cost", 0.0) or 0.0)

            if cost_a > 0:
                cost_delta_pct = round(((cost_b - cost_a) / cost_a) * 100, 4)
            else:
                cost_delta_pct = 0.0 if cost_b == 0 else 100.0
                
            evaluation_report_dict["metrics"]["cost"] = cost_b
            evaluation_report_dict["metrics"]["cost_delta_pct"] = cost_delta_pct
            
            evaluation_report_dict["metrics"]["task_completion_delta_pct"] = 0.0
            evaluation_report_dict["metrics"]["task_completion_delta_pct"] = 0.0
            
        pattern_to_query = evaluation_report_dict.get("matched_pattern")
        
        # Default text format fallback if no regression pattern was caught
        if not pattern_to_query:
            human_report_narrative = f"""
AI Reliability Grounded Explanation
----------------------------------
Comparison ID     : {evaluation_report_dict.get('comparison_id')}
Regression Status : NOT DETECTED
Risk Level        : {evaluation_report_dict.get('risk_level', 'low').upper()}
Confidence Score  : {int(evaluation_report_dict.get('confidence_score', 1.0) * 100)}%

Summary:
No regression pattern was detected. The newer AI agent behaves consistently with the previous version.
Deployment Recommendation: ✅ SAFE TO DEPLOY
"""
        else:
            try:
                import chromadb
                from embeddings import EmbeddingModel  
                
                #Get the absolute path to the project root folder where the database was initialized
                absolute_db_path = os.path.abspath(os.path.join(project_root, "chroma_db"))
                
                chroma_client = chromadb.PersistentClient(path=absolute_db_path)
                embedding_engine = EmbeddingModel()
                
                active_collection = chroma_client.get_collection(name="customer_support")
                
                # Generate embedding vectors and query Chroma
                query_embedding = embedding_engine.embed_query(pattern_to_query)
                search_results = active_collection.query(
                    query_embeddings=[query_embedding.tolist()],
                    n_results=1
                )
                retrieved_pattern_str = search_results["documents"][0][0]
                
                # Step B: Pass context data array into Groq pipeline
                ai_writer = RAGGenerator()
                llm_explanation = ai_writer.generate(evaluation_report_dict, retrieved_pattern_str)
                
                # Step C: Construct natural narrative presentation string
                metrics = evaluation_report_dict["metrics"]
                human_report_narrative = f"""
AI Reliability Grounded Explanation
----------------------------------
Comparison ID     : {evaluation_report_dict.get('comparison_id')}
Regression Status : DETECTED
Risk Level        : {evaluation_report_dict.get('risk_level', 'high').upper()}
Confidence Score  : {int(evaluation_report_dict.get('confidence_score', 0.0) * 100)}%

Performance Summary:
Latency Change : {metrics.get('latency_delta_pct', 0.0)}%
Cost Change    : {metrics.get('cost_delta_pct', 0.0)}%

Matched Pattern:
{pattern_to_query}

LLM Generated Explanation:
{llm_explanation}

Deployment Recommendation:
{"🚫 BLOCK DEPLOYMENT - Hard gate triggered." if evaluation_report_dict.get("hard_gate_triggered") else "⚠️ REVIEW BEFORE DEPLOYMENT"}
"""
            except Exception as e:
                print("RAG Pipeline processing failure:", e)
                human_report_narrative = f"Template View (LLM/Chroma Offline):\n{json.dumps(evaluation_report_dict, indent=2)}"

        # 8. COMPILING UNIFIED PAYLOAD DATA
        final_report = {
            "evaluation_summary": result,
            "structured_metrics": evaluation_report_dict,
            "human_readable_report": human_report_narrative.strip(),
            "meta": {
                "version_a": trace_a_dict["agent_version"],
                "version_b": trace_b_dict["agent_version"],
                "latency_a_ms": evaluation_report_dict.get("metrics", {}).get("latency_ms_a", 0),  
                "latency_b_ms": evaluation_report_dict.get("metrics", {}).get("latency_ms_b", 0)   
            },
            "status": "Report successfully generated using direct file orchestration."
        }
        
        return final_report

    except HTTPException:
        raise
    except Exception as e:
        print("Evaluation processing failure: ", e)
        raise HTTPException(status_code=500, detail=f"Evaluation failed internally: '{str(e)}'")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)