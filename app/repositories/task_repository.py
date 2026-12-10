from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import TaskNote

class TaskNoteRepository:
    
    def __init__(self, db: AsyncSession):
        self.db = db
        
        
    async def get_all(self) -> list[TaskNote]:
        result = await self.db.execute(
            select(TaskNote).order_by(TaskNote.id)
        )
        return list(result.scalars().all())
        
        
    async def get_by_id(self, task_id:int) -> TaskNote | None:
            return await self.db.get(
                TaskNote,
                task_id
            )
        
            
    async def add_task(self, data: dict) -> TaskNote:
        task = TaskNote(**data)

        self.db.add(task)

        await self.db.flush()

        return task
        
        
    async def update_task(self, task_id: int, data: dict) -> TaskNote | None:
        task = await self.get_by_id(task_id)

        if task is None:
            return None
        
        allowed_fields = {"title", "text", "is_done"}

        if not data.keys() <= allowed_fields:
            raise ValueError("Invalid task fields")

        for key, value in data.items():
            setattr(task, key, value)

        await self.db.flush()

        return task
    
    async def toggle_task_status(self, task_id: int) -> TaskNote | None:
        task = await self.get_by_id(task_id)
        
        if task is None:
            return None
        
        task.is_done = not task.is_done
        
        await self.db.flush()
        
        return task
    
    
    async def delete_task(self, task_id) -> bool:
        task = await self.get_by_id(task_id)
        
        if task is None:
            return False
        
        await self.db.delete(task)
        await self.db.flush()
        
        return True
    
    