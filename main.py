
from fastapi import FastAPI

app = FastAPI(
    title="AGENTRA",
    description="Reliable Multi-Agent AI Coordination System",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "project": "AGENTRA",
        "message": "Multi-Agent AI Coordination System is running!",
        "status": "active"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
