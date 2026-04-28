from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from .core.database import engine, Base, get_db
from .models import User, Problem, AIConfig, Submission, ChallengeRecord
from .core.config import settings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

# # Initialize sample data
# from .crud.database import create_initial_data
# db = next(get_db())
# create_initial_data(db)
# db.close()

app = FastAPI(title="编程练习系统 API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy import routers to reduce memory footprint at startup
def include_routers():
    from .api import auth, problems, ai_configs, submissions, challenges
    app.include_router(auth.router)
    app.include_router(problems.router)
    app.include_router(ai_configs.router)
    app.include_router(submissions.router)
    app.include_router(challenges.router)

include_routers()

@app.get("/")
def read_root():
    return {"message": "编程练习系统 API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
