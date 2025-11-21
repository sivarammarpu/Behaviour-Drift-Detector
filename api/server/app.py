from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api.server.routes import ingest, drift, consent

app = FastAPI(
    title="Behaviour Drift Detector API",
    description="API for detecting personality drifts in consenting users.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount demo data directory
app.mount("/demo", StaticFiles(directory="demo"), name="demo")

app.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
app.include_router(drift.router, prefix="/drift", tags=["drift"])
app.include_router(consent.router, prefix="/consent", tags=["consent"])

@app.get("/")
async def root():
    return {"message": "Behaviour Drift Detector API is running"}
