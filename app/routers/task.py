from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.task_repository import TaskNoteRepository
from app.services.task_service import (
    TaskNotFoundError, 
    TaskValidationError, 
    TaskService
)
from app.schemes.task_scheme import (
    TaskCreate, 
    TaskResponse, 
    TaskUpdate
)


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)

def get_task_service(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TaskService:
    repository = TaskNoteRepository(db)
    return TaskService(repository, request.app.state.task_cache)

Service = Annotated[TaskService, Depends(get_task_service)]

@router.get("",response_model=list[TaskResponse])
async def get_tasks(sercice:Service):
    return await sercice.get_all()

@router.get("/{task_id}",response_model=TaskResponse)
async def get_task(task_id:int, sercice:Service):
    try:
        return await sercice.get_by_id(task_id)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
       
        
@router.post(
    "",
    response_model=TaskResponse,
    status_code=201
)
async def create_task(data: TaskCreate, service: Service):
    try:
        return await service.add_task(data)
    except TaskValidationError as error:
            raise HTTPException(
                status_code=422,
                detail=str(error)
            )

@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=200
)
async def update_task(task_id:int, data: TaskUpdate, service: Service):
    try:
        return await service.update_task(task_id, data)
    except TaskNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    except TaskValidationError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )
        
@router.patch(
    "/{task_id}/toggle",
        response_model=TaskResponse,
        status_code=200
)
async def toggle_task_status(task_id:int, service: Service):
    try:
        return await service.toggle_task_status(task_id)
    except TaskNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
        
@router.delete(
    "/{task_id}",
    status_code=204
)
async def delete_task(task_id:int, service: Service):
    try:
        return await service.delete_task(task_id)
    except TaskNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )