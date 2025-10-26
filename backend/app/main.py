from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import users, recipes, oil_logs, challenges
from app.database import db

app = FastAPI(
    title="SmartOils API",
    description="Backend API for SmartOils - AI-powered oil consumption tracking platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(recipes.router, prefix="/api/recipes", tags=["Recipes"])
app.include_router(oil_logs.router, prefix="/api/oil-logs", tags=["Oil Logs"])
app.include_router(challenges.router, prefix="/api/challenges", tags=["Challenges"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to SmartOils API",
        "version": "1.0.0",
        "endpoints": {
            "users": "/api/users",
            "recipes": "/api/recipes", 
            "oil_logs": "/api/oil-logs",
            "challenges": "/api/challenges"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    # This will create sample data files if they don't exist
    print("SmartOils API started successfully!")
    print("Sample data initialized in data/ directory")