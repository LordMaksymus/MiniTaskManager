from app.repositories.task_repository import(TaskNoteRepository)

from app.schemes.task_scheme import (TaskCreate, TaskUpdate)

class TaskNotFoundError(Exception):
    pass

class TaskValidationError(Exception):
    pass

class TaskService:
    def __init__(self, repository: TaskNoteRepository):
        self.repository = repository
        
    async def get_all(self):
        return await self.repository.get_all()

    async def get_by_id(self, task_id:int):
        task = await self.repository.get_by_id(task_id)
        
        if task is None:
            raise TaskNotFoundError(f"Task with ID {task_id} was not found")
        
        return task
    
    async def add_task(self, data: TaskCreate):
        word_count = len(data.title.split())
        if word_count > 100:
            raise TaskValidationError(
                "Title can contain maximum 100 words"
            )
        if not data.title.strip():
            raise TaskValidationError(
            "Title cannot be empty"
            )   
        try:
            new_task = await self.repository.add_task(data.model_dump())
            
            await self.repository.db.commit()
            await self.repository.db.refresh(new_task)
            
            return new_task
        except Exception:
            await self.repository.db.rollback()
            raise
        
    async def update_task(self, task_id:int, data: TaskUpdate):
        try:
            updated_task = await self.repository.update_task(task_id, data.model_dump())
            if updated_task is None:
                raise TaskNotFoundError(f"Task with ID {task_id} was not found")
            if data.title is not None:
                word_count = len(data.title.split())
                if word_count > 100:
                    raise TaskValidationError(
                        "Title can contain maximum 100 words"
                    )
                if not data.title.strip():
                    raise TaskValidationError(
                        "Title cannot be empty"
                    ) 
                
            await self.repository.db.commit()
            await self.repository.db.refresh(updated_task)
            
            return updated_task
        except Exception:
            await self.repository.db.rollback()
            raise

    async def toggle_task_status(self, task_id:int):
        try:
            updated_task = await self.repository.toggle_task_status(task_id)
            if updated_task is None:
                 raise TaskNotFoundError(f"Task with ID {task_id} was not found")
                
            await self.repository.db.commit()
            await self.repository.db.refresh(updated_task)
                
            return updated_task
        except Exception:
            await self.repository.db.rollback()
            raise
            
    async def delete_task(self, task_id:int):
        try:
            is_task_deleted = await self.repository.delete_task(task_id)
            
            if(not is_task_deleted):
                raise TaskNotFoundError(f"Task with ID {task_id} was not found")

            await self.repository.db.commit()
        except Exception:
            await self.repository.db.rollback()
            raise
            
    