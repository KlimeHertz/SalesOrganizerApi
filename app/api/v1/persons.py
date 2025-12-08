from fastapi import APIRouter, Depends, HTTPException, status,  File, UploadFile, Form, Query, BackgroundTasks
from sqlmodel import Session, select
from ...models import Person, generate_id
from ...schemas import PersonAttachmentResponse, PersonCreate, PersonRead, PersonUpdate,PersonFilter
from ..deps import get_db_session
from ...core.config import settings
from ...core.personBulkLoad import PersonBulkLoad
from pathlib import Path
from uuid import uuid4
from datetime import datetime
from typing import Optional, List

router = APIRouter(prefix="/persons", tags=["persons"])

UPLOAD_DIR = Path(settings.MEDIA_ROOT)

@router.get("/", response_model=list[PersonRead])
def list_persons(db: Session = Depends(get_db_session)):
    return db.exec(select(Person)).all()


@router.get("/{person_id}", response_model=PersonRead)
def get_person(person_id: str, db: Session = Depends(get_db_session)):
    person = db.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person

@router.get("/like/", response_model=List[PersonRead])
def persons_like(
    q: str = Query(..., min_length=1),
    session: Session = Depends(get_db_session),
):
    """
    Search persons by partial match on first_name, last_name, or email.
    """
    statement = select(Person).where(
        (Person.first_name.contains(q)) |
        (Person.last_name.contains(q)) |
        (Person.email.contains(q)) |
        (Person.first_name + " " + Person.last_name).contains(q)
    )
    results = session.exec(statement).all()
    return results

@router.post("/filter", response_model=List[PersonRead])
def filter_persons(
    filter: PersonFilter,
    session: Session = Depends(get_db_session),
):
    """
    Filter persons by optional fields.
    Any parameter that is None is ignored.
    - first_name / last_name / email: partial match (contains)
    - gender / role / country: exact match
    """

    statement = select(Person)

    # Build filters dynamically
    if filter.first_name:
        statement = statement.where(Person.first_name.contains(filter.first_name))
    if filter.last_name:
        statement = statement.where(Person.last_name.contains(filter.last_name))
    if filter.email:
        statement = statement.where(Person.email.contains(filter.email))
    if filter.gender:
        statement = statement.where(Person.gender == filter.gender)
    if filter.role:
        # Only keep this if your Person model has a "role" field
        statement = statement.where(Person.role.contains(filter.role))
    if filter.country:
        # Adjust to your actual field name (country / countryid / country_id ...)
        statement = statement.where(Person.country == filter.country)

    results = session.exec(statement).all()
    return results


@router.post("/", response_model=PersonRead, status_code=status.HTTP_201_CREATED)
def create_person(payload: PersonCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("Person", db)
    obj = Person(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{person_id}", response_model=PersonRead)
def update_person(
    person_id: str,
    payload: PersonUpdate,
    db: Session = Depends(get_db_session),
):
    person = db.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(person, field, value)

    db.add(person)
    db.commit()
    db.refresh(person)
    return person


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: str, db: Session = Depends(get_db_session)):
    person = db.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    db.delete(person)
    db.commit()
    return None

@router.post("/upload", response_model=PersonAttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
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
    pbload = PersonBulkLoad(db)
    background_tasks.add_task(pbload.processFile, destination)

    # Create DB row
    #new_id = generate_id("Attachment", db)

    return PersonAttachmentResponse(filename=original_name, url=file_url)