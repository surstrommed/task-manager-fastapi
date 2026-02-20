from pydantic import BaseModel, ConfigDict
from app.models.task import TaskStatus

class TaskBase(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.TODO
    project_id: int
    assignee_id: int | None = None

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
