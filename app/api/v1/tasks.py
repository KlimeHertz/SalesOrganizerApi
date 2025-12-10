from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import SQLModel, select, Session, delete
from ...models import Task, generate_id
from ...schemas import TaskCreate, TaskRead, TaskUpdate, TaskFilter, TaskBulkDeleteRequest
from ..deps import get_db_session

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("/", response_model=List[TaskRead])
def list_tasks(session: Session = Depends(get_db_session)):
    stmt = (
        select(Task)
        .options(
            selectinload(Task.previoustask_rel),
            selectinload(Task.assigned_to_rel),
            selectinload(Task.account_rel),
            selectinload(Task.opportunity_rel),
        )
    )
    tasks = session.exec(stmt).all()
    return tasks

@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: str, session: Session = Depends(get_db_session)):
    stmt = (
        select(Task)
        .where(Task.id == task_id)
        .options(
            selectinload(Task.previous_task_rel),
            selectinload(Task.assigned_to_rel),
            selectinload(Task.account_rel),
            selectinload(Task.opportunity_rel),
        )
    )
    task = session.exec(stmt).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.post("/", response_model=TaskCreate, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, session: Session = Depends(get_db_session)):
    # Generate ID like TSK-0001
    new_id = generate_id("Task", session)
    task = Task(
        id=new_id,
        **payload.dict(),
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.put("/{task_id}", response_model=TaskUpdate)
def update_task(
    task_id: str,
    payload: TaskUpdate,
    session: Session = Depends(get_db_session),
):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    data = payload.dict(exclude_unset=True)
    data.pop("id", None)  # don't overwrite PK

    for key, value in data.items():
        setattr(task, key, value)

    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, session: Session = Depends(get_db_session)):
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    session.delete(task)
    session.commit()
    return

@router.delete("/bulk-delete", status_code=status.HTTP_204_NO_CONTENT)
def delete_all_tasks(payload : TaskBulkDeleteRequest, session: Session = Depends(get_db_session)):
    stmt = delete(Task).where(Task.id.in_(payload.ids))
    result = session.exec(stmt)
    session.commit()
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="No tasks found for given ids")
    return

@router.post("/tasks/filter", response_model=List[TaskRead])
def filter_tasks(
    payload: TaskFilter,
    session: Session = Depends(get_db_session),
):
    stmt = select(Task)

    if payload.account:
        stmt = stmt.where(Task.account == payload.account)

    if payload.serviceline:
        stmt = stmt.where(Task.serviceline == payload.serviceline)

    if payload.opportunity:
        stmt = stmt.where(Task.opportunity == payload.opportunity)

    if payload.assigned_to:
        stmt = stmt.where(Task.assigned_to == payload.assigned_to)

    if payload.status:
        stmt = stmt.where(Task.status == payload.status)

    if payload.lowerDate:
        stmt = stmt.where(Task.due_date >= payload.lowerDate)

    if payload.upperDate:
        stmt = stmt.where(Task.due_date <= payload.upperDate)

    if payload.title_contains:
        stmt = stmt.where(Task.title.contains(payload.title_contains))

    stmt = stmt.options(
        selectinload(Task.previoustask_rel),
        selectinload(Task.assigned_to_rel),
        selectinload(Task.account_rel),
        selectinload(Task.opportunity_rel),
    )

    tasks = session.exec(stmt).all()
    return tasks


