
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from agents.incident_workflow import run_incident_workflow
from agents.incident_memory import load_incidents_from_memory

# Create FastAPI application
app = FastAPI(
    title="AI Production Incident Commander",
    description="Multi-Agent AI Incident Investigation System",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://ai-production-incident-commander-1.onrender.com"
    
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home API
@app.get("/")
def home():
    return {
        "message": "AI Production Incident Commander API is running!",
        "status": "success"
    }


# Health Check API
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Incident Commander Backend"
    }


# Run Complete Incident Investigation
@app.post("/investigate")
def run_investigation():

    try:
        report = run_incident_workflow()

        if report is None:
            raise HTTPException(
                status_code=400,
                detail="No application logs available for investigation."
            )

        return report

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Investigation failed: {str(error)}"
        )

# Get Historical Incident Memory
@app.get("/incidents/memory")
def get_incident_memory():

    try:
        incidents = load_incidents_from_memory()

        return {
            "status": "success",
            "total": len(incidents),
            "incidents": incidents
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load incident memory: {str(error)}"
        )
