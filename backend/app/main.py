from app.api.routes.scenes import router as scenes_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.api.routes.questions import router as questions_router
from app.core.database import engine
from app.api.routes.evaluations import router as evaluations_router


# Create FastAPI application
app = FastAPI(
    title="VisionBench AI API",
    description="Synthetic visual benchmark platform for warehouse scenes",
    version="1.0.0"
)
app.include_router(scenes_router)
app.include_router(questions_router)
app.include_router(evaluations_router)

# Allow our Next.js frontend to access the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home endpoint
@app.get("/")
def root():
    return {
        "message": "Welcome to VisionBench AI API",
        "status": "running"
    }


# Health-check endpoint
@app.get("/api/v1/health")
def health_check():

    try:
        # Check database connectivity
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "application": "VisionBench AI",
            "database": "connected"
        }

    except Exception as error:

        return {
            "status": "unhealthy",
            "application": "VisionBench AI",
            "database": "disconnected",
            "error": str(error)
        }
