from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from ...models import FlashCard, generate_id
from ...schemas import FlashCardBase, FlashCardCreate, FlashCardRead, FlashCardUpdate, FlashCardFilter, FlashCardBulkDelete, FlashCardAllSubjects
from ..deps import get_db_session


router = APIRouter(prefix="/flashcards", tags=["flashcards"])

@router.get("/", response_model=list[FlashCardRead])
def list_flashcards(
    db: Session = Depends(get_db_session)
):
    stmt = select(FlashCard)
    return db.exec(stmt).all()

@router.post("/", response_model=FlashCardRead, status_code=status.HTTP_201_CREATED)
def create_flashcard(payload: FlashCardCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("FlashCard", db)
    obj = FlashCard(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

@router.put("/{flashcard_id}", response_model=FlashCardRead)
def update_flashcard(
    flashcard_id: str,
    payload: FlashCardUpdate,
    db: Session = Depends(get_db_session),
):
    flashcard = db.get(FlashCard, flashcard_id)
    if not flashcard:
        raise HTTPException(status_code=404, detail="FlashCard not found")
    
    for key, value in payload.dict(exclude_unset=True).items():
        setattr(flashcard, key, value)
    
    db.add(flashcard)
    db.commit()
    db.refresh(flashcard)
    return flashcard

@router.delete("/bulk-delete", status_code=status.HTTP_204_NO_CONTENT)
def bulk_delete_flashcards(
    payload: FlashCardBulkDelete,
    db: Session = Depends(get_db_session),
):
    stmt = select(FlashCard).where(FlashCard.id.in_(payload.ids))
    flashcards = db.exec(stmt).all()
    
    if not flashcards:
        raise HTTPException(status_code=404, detail="No FlashCards found to delete")
    
    for flashcard in flashcards:
        db.delete(flashcard)
    
    db.commit()
    return

@router.post("/search", response_model=list[FlashCardRead])
def search_flashcards(
    q: str = Query(None, description="Search query for title or subject"),
    db: Session = Depends(get_db_session),
):
    stmt = select(FlashCard)
    
    if q:
        stmt = stmt.where(
            (FlashCard.title.ilike(f"%{q}%")) | (FlashCard.content.ilike(f"%{q}%"))
        )
    
    return db.exec(stmt).all()

@router.post("/filter", response_model=list[FlashCardRead])
def filter_flashcards(
    filter: FlashCardFilter,
    db: Session = Depends(get_db_session),
):
    stmt = select(FlashCard)
    
    if filter.subject:
        stmt = stmt.where(FlashCard.subject.contains(filter.subject))
    
    return db.exec(stmt).all()

@router.get("/all-subjects", response_model=FlashCardAllSubjects)
def get_all_flashcard_subjects(
    db: Session = Depends(get_db_session),
):
    stmt = select(FlashCard.subject).distinct()
    subjects = db.exec(stmt).all()
    return FlashCardAllSubjects(subjects=[subject for subject in subjects])