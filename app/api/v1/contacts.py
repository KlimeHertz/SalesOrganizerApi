from fastapi import APIRouter, Depends, HTTPException, status, Query,  File, UploadFile, Form
from sqlmodel import Session, select
from ...models import Contact, generate_id, Person
from sqlalchemy.orm import selectinload
from ...schemas import ContactCreate, ContactRead, ContactUpdate, ContactAttachmentResponse, ContactFilter, ConctctFromPersonConversion
from ..deps import get_db_session
from ...core.config import settings
from pathlib import Path
from uuid import uuid4
from datetime import datetime

router = APIRouter(prefix="/contacts", tags=["contacts"])

UPLOAD_DIR = Path(settings.MEDIA_ROOT)


@router.get("/", response_model=list[ContactRead])
def list_contacts(
    db: Session = Depends(get_db_session)
):
    stmt = (
        select(Contact)
        .options(
            selectinload(Contact.person_rel),
        )
    )
    cct = db.exec(stmt).all()
    if not cct:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    return cct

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

@router.post("/from-person", response_model=ConctctFromPersonConversion, status_code=status.HTTP_201_CREATED)
def create_contact_from_person(
    payload: ContactCreate,
    db: Session = Depends(get_db_session),
):
    # Check if a contact already exists for the given person
    stmt = select(Contact).where(Contact.person == payload.person)
    existing_contact = db.exec(stmt).first()
    if existing_contact:
        return ConctctFromPersonConversion(is_existing_contact=True)

    # Create new contact
    new_id = generate_id("Contact", db)
    obj = Contact(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return ConctctFromPersonConversion(is_existing_contact=False)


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

@router.post("/filter", response_model=list[ContactRead])
def getFilteredContacts(
    filters: ContactFilter,
    db: Session = Depends(get_db_session)
):
    stmt = select(Contact)

    if filters.person:
        stmt = stmt.where(Contact.person == filters.person)
    if filters.status:
        stmt = stmt.where(Contact.status == filters.status)
    if filters.responded:
        stmt = stmt.where(Contact.responded == filters.responded)
    if filters.response_types:
        stmt = stmt.where(Contact.response_type.overlap(filters.response_types))
    if filters.score_from:
        stmt = stmt.where(Contact.score >= filters.score_from)
    if filters.score_to:
        stmt = stmt.where(Contact.score <= filters.score_to)
    if filters.tags:
        stmt = stmt.where(Contact.tags.overlap(filters.tags))

    contacts = db.exec(stmt).all()
    if not contacts:
        return []

    return contacts

@router.get("/like/", response_model=list[ContactRead])  
def contacts_like_person(
    q: str = Query(..., min_length=1),
    session: Session = Depends(get_db_session),
):
    """
    Return contacts whose related Person has first_name or last_name LIKE q.
    """
    stmt = (
        select(Contact)
        .join(Person, Person.id == Contact.person)
        .where(
            Person.first_name.ilike(f"%{q}%") |
            Person.last_name.ilike(f"%{q}%") |
            (Person.first_name + " " + Person.last_name).ilike(f"%{q}%")
        )
    )

    contacts = session.exec(stmt).all()

    if not contacts:
        return []

    return contacts

@router.post("/upload", response_model=ContactAttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    file: UploadFile = File(...),
    opportunityid: str = Form(...),
    db: Session = Depends(get_db_session),
):
    """
    Upload a file and create an Attachment record.

    Request: multipart/form-data with:
      - file: the uploaded file
      - opportunityid: the associated opportunity ID
    """

    # Ensure upload dir exists (safety)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    # Build unique filename on disk
    original_name = file.filename or "unnamed"
    ext = Path(original_name).suffix
    unique_name = f"{uuid4().hex}{ext}"
    destination = UPLOAD_DIR / unique_name

    # Save file to disk
    content = await file.read()
    with destination.open("wb") as f:
        f.write(content)

    # Build URL (served by /media mount)
    file_url = f"{settings.MEDIA_URL}/{unique_name}"
    uploaded_at = datetime.utcnow().isoformat()

    # Create DB row
    new_id = generate_id("Attachment", db)

    return ContactAttachmentResponse(filename=original_name, url=file_url)