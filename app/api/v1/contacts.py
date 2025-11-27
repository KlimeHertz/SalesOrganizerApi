from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from ...models import Contact, generate_id
from ...schemas import ContactCreate, ContactRead, ContactUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.get("/", response_model=list[ContactRead])
def list_contacts(
    db: Session = Depends(get_db_session),
    person: str | None = Query(default=None),
    status: str | None = Query(default=None),
):
    stmt = select(Contact)
    if person:
        stmt = stmt.where(Contact.person == person)
    if status:
        stmt = stmt.where(Contact.status == status)
    return db.exec(stmt).all()


@router.get("/{contact_id}", response_model=ContactRead)
def get_contact(contact_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Contact, contact_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    return obj


@router.post("/", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
def create_contact(payload: ContactCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("Contact", db)
    obj = Contact(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{contact_id}", response_model=ContactRead)
def update_contact(
    contact_id: str,
    payload: ContactUpdate,
    db: Session = Depends(get_db_session),
):
    obj = db.get(Contact, contact_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")

    data = payload.dict(exclude_unset=True)
    for k, v in data.items():
        setattr(obj, k, v)

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Contact, contact_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    db.delete(obj)
    db.commit()
    return None
