from enum import Enum

class Permission(str, Enum):
    USER_READ = "user:read"
    USER_WRITE = "user:write"
    USER_DELETE = "user:delete"
    PROJECT_READ = "project:read"
    PROJECT_WRITE = "project:write"
    PROJECT_DELETE = "project:delete"
    TASK_READ = "task:read"
    TASK_WRITE = "task:write"
    TASK_DELETE = "task:delete"

# Permission mapping
SUPERUSER_PERMISSIONS = {
    Permission.USER_READ, Permission.USER_WRITE, Permission.USER_DELETE,
    Permission.PROJECT_READ, Permission.PROJECT_WRITE, Permission.PROJECT_DELETE,
    Permission.TASK_READ, Permission.TASK_WRITE, Permission.TASK_DELETE,
}

REGULAR_USER_PERMISSIONS = {
    Permission.PROJECT_READ, Permission.PROJECT_WRITE,
    Permission.TASK_READ, Permission.TASK_WRITE,
}

def get_user_permissions(is_superuser: bool) -> set:
    if is_superuser:
        return SUPERUSER_PERMISSIONS
    return REGULAR_USER_PERMISSIONS
