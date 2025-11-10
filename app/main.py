from fastapi import FastAPI
from app.routers import users, auth, projects, tasks

app = FastAPI(title="Task Manager API")

# include routers
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)

@app.get("/")
async def root():
    return {"message": "Task Manager API is running!"}
