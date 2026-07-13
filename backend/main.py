from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow the frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "Backend is running!"}

@app.get("/api/reports")
def get_mock_report():
    return {
        "version_a_success_rate": 0.95,
        "version_b_success_rate": 0.82,
        "recommendation": "Do Not Deploy - Regression Detected"
    }