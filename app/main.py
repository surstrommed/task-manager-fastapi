import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, users, projects, tasks
from app.middleware.logging import LoggingMiddleware

environment = os.getenv("ENVIRONMENT", "development")
is_production = environment == "production"

app = FastAPI(
    title="Task Manager API",
    description="Full-featured task & project management with JWT auth",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    redirect_slashes=False
)

app.add_middleware(LoggingMiddleware)

# CORS configuration
if is_production:
    origins = [
        "http://localhost:8080",
        "http://127.0.0.1:8080"
    ]
else:
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)

@app.get("/")
async def root():
    return {
        "message": "Task Manager API is running!",
        "environment": environment,
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "environment": environment,
        "version": "1.0.0"
    }

@app.get("/api/status")
async def api_status():
    return {
        "api": "running",
        "version": "1.0.0",
        "environment": environment
    }
