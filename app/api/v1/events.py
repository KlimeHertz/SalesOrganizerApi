from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from ...models import Event, generate_id
from ...schemas import EventCreate, EventRead, EventUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/events", tags=["events"])


@router.get("/", response_model=list[EventRead])
def list_events(
    db: Session = Depends(get_db_session),
    account: str | None = Query(default=None),
    service_line: str | None = Query(default=None),
    opportunity: str | None = Query(default=None),
    type: str | None = Query(default=None),
    status: str | None = Query(default=None),
):
    stmt = select(Event)
    if account:
        stmt = stmt.where(Event.account == account)
    if service_line:
        stmt = stmt.where(Event.service_line == service_line)
    if opportunity:
        stmt = stmt.where(Event.opportunity == opportunity)
    if type:
        stmt = stmt.where(Event.type == type)
    if status:
        stmt = stmt.where(Event.status == status)
    return db.exec(stmt).all()


@router.get("/{event_id}", response_model=EventRead)
def get_event(event_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Event, event_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Event not found")
    return obj


@router.post("/", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def create_event(payload: EventCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("Event", db)
    obj = Event(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{event_id}", response_model=EventRead)
def update_event(
    event_id: str,
    payload: EventUpdate,
    db: Session = Depends(get_db_session),
):
    obj = db.get(Event, event_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Event not found")

    data = payload.dict(exclude_unset=True)
    for k, v in data.items():
        setattr(obj, k, v)

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Event, event_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Event not found")
    db.delete(obj)
    db.commit()
    return None
