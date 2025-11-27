from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from ...models import Attachment, generate_id
from ...schemas import AttachmentCreate, AttachmentRead, AttachmentUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/attachments", tags=["attachments"])


@router.get("/", response_model=list[AttachmentRead])
def list_attachments(
    db: Session = Depends(get_db_session),
    opportunityid: str | None = Query(default=None),
):
    stmt = select(Attachment)
    if opportunityid:
        stmt = stmt.where(Attachment.opportunityid == opportunityid)
    return db.exec(stmt).all()


@router.get("/{attachment_id}", response_model=AttachmentRead)
def get_attachment(attachment_id: str, db: Session = Depends(get_db_session)):
    att = db.get(Attachment, attachment_id)
    if not att:
        raise HTTPException(status_code=404, detail="Attachment not found")
    return att


@router.post("/", response_model=AttachmentRead, status_code=status.HTTP_201_CREATED)
def create_attachment(
    payload: AttachmentCreate,
    db: Session = Depends(get_db_session),
):
    new_id = generate_id("Attachment", db)
    obj = Attachment(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{attachment_id}", response_model=AttachmentRead)
def update_attachment(
    attachment_id: str,
    payload: AttachmentUpdate,
    db: Session = Depends(get_db_session),
):
    att = db.get(Attachment, attachment_id)
    if not att:
        raise HTTPException(status_code=404, detail="Attachment not found")

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(att, field, value)

    db.add(att)
    db.commit()
    db.refresh(att)
    return att


@router.delete("/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attachment(attachment_id: str, db: Session = Depends(get_db_session)):
    att = db.get(Attachment, attachment_id)
    if not att:
        raise HTTPException(status_code=404, detail="Attachment not found")
    db.delete(att)
    db.commit()
    return None
