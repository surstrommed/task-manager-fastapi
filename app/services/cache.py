import json
from app.core.redis import get_redis

async def cache_get(key: str):
    redis = await get_redis()
    data = await redis.get(key)
    return json.loads(data) if data else None

async def cache_set(key: str, value, expire: int = 300):
    redis = await get_redis()
    
    # Convert SQLAlchemy models to dictionaries
    if value is not None:
        if hasattr(value, '__table__'):
            value = model_to_dict(value)
        elif isinstance(value, list) and value and hasattr(value[0], '__table__'):
            value = [model_to_dict(item) for item in value]
    
    await redis.set(key, json.dumps(value), ex=expire)

def model_to_dict(model):
    """Convert SQLAlchemy model to dictionary."""
    result = {}
    for column in model.__table__.columns:
        result[column.name] = getattr(model, column.name)
    return result
