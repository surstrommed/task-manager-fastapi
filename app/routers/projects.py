from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.cache import cache_get, cache_set
from app.middleware.rate_limit import limiter

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("", response_model=ProjectResponse, status_code=201)
@limiter.limit("5/minute")
async def create_project(
    project_in: ProjectCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = Project(**project_in.model_dump(), owner_id=current_user.id)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    # Invalidate cache
    await cache_set(f"projects:user:{current_user.id}", None, expire=1)
    return project

@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=100)
):
    cache_key = f"projects:user:{current_user.id}:s{skip}:l{limit}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    result = await db.execute(
        select(Project).where(Project.owner_id == current_user.id).offset(skip).limit(limit)
    )
    projects = result.scalars().all()
    await cache_set(cache_key, [p for p in projects])
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = await db.get(Project, project_id)
    if not project or project.owner_id != current_user.id:
        raise HTTPException(404, "Project not found")
    return project
