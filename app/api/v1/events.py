from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select, delete
from ...models import Event, generate_id
from ...schemas import EventCreate, EventRead, EventUpdate, EventFilter,EventBulkDeleteRequest
from ..deps import get_db_session

router = APIRouter(prefix="/events", tags=["events"])
import logging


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
    try:        
        new_id = generate_id("Event", db)
        obj = Event(id=new_id, **payload.dict())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj
    except Exception as e:
        logging.error("Error creating event: %s", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")


@router.put("/{event_id}", response_model=EventRead)
def update_event(
    event_id: str,
    payload: EventUpdate,
    db: Session = Depends(get_db_session),
):
    logging.info("Updating event with payload: %s", payload)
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


"""@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Event, event_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Event not found")
    db.delete(obj)
    db.commit()
    return None"""

@router.delete("/bulk", status_code=status.HTTP_204_NO_CONTENT)
def bulk_delete_events(
    payload: EventBulkDeleteRequest,
    db: Session = Depends(get_db_session),
):
    if not payload.ids:
        return None

    stmt = delete(Event).where(Event.id.in_(payload.ids))
    result = db.exec(stmt)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="No events found for given ids")

    return None

@router.post("/filter", response_model=list[EventRead])
def filter_events(
    filters: EventFilter,
    db: Session = Depends(get_db_session),
):
    stmt = select(Event)

    # account
    if filters.account:
        stmt = stmt.where(Event.account == filters.account)

    # service line
    if filters.service_line:
        stmt = stmt.where(Event.service_line == filters.service_line)

    # opportunity
    if filters.opportunity:
        stmt = stmt.where(Event.opportunity == filters.opportunity)

    # type
    if filters.type:
        stmt = stmt.where(Event.type == filters.type)

    # severity
    if filters.severity:
        stmt = stmt.where(Event.severity == filters.severity)

    # status
    if filters.status:
        stmt = stmt.where(Event.status == filters.status)

    # created_from / created_to (range on created_at)
    if filters.created_from:
        stmt = stmt.where(Event.created_at >= filters.created_from)
    if filters.created_to:
        stmt = stmt.where(Event.created_at <= filters.created_to)

    results = db.exec(stmt).all()
    return results