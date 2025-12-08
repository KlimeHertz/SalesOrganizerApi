from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from ...models import ServiceLine, generate_id
from ...schemas import ServiceLineCreate, ServiceLineRead, ServiceLineUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/servicelines", tags=["servicelines"])


@router.get("/", response_model=list[ServiceLineRead])
def list_servicelines(db: Session = Depends(get_db_session)):
    stmt = (
        select(ServiceLine)
        .options(
            selectinload(ServiceLine.person_rel),
        )
    )
    sl = db.exec(stmt).all()
    if not sl:
        raise HTTPException(status_code=404, detail="ServiceLine not found")
    
    return sl


@router.get("/{serviceline_id}", response_model=ServiceLineRead)
def get_serviceline(serviceline_id: str, db: Session = Depends(get_db_session)):
    sl = db.get(ServiceLine, serviceline_id)
    if not sl:
        raise HTTPException(status_code=404, detail="ServiceLine not found")
    return sl


@router.post("/", response_model=ServiceLineCreate, status_code=status.HTTP_201_CREATED)
def create_serviceline(
    payload: ServiceLineCreate,
    db: Session = Depends(get_db_session),
):
    new_id = generate_id("ServiceLine", db)
    obj = ServiceLine(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{serviceline_id}", response_model=ServiceLineRead)
def update_serviceline(
    serviceline_id: str,
    payload: ServiceLineUpdate,
    db: Session = Depends(get_db_session),
):
    sl = db.get(ServiceLine, serviceline_id)
    if not sl:
        raise HTTPException(status_code=404, detail="ServiceLine not found")

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sl, field, value)

    db.add(sl)
    db.commit()
    db.refresh(sl)
    return sl


@router.delete("/{serviceline_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_serviceline(serviceline_id: str, db: Session = Depends(get_db_session)):
    sl = db.get(ServiceLine, serviceline_id)
    if not sl:
        raise HTTPException(status_code=404, detail="ServiceLine not found")
    db.delete(sl)
    db.commit()
    return None

@router.get("/like/", response_model=list[ServiceLineRead])
def servicelines_like_name(
    q: str,
    db: Session = Depends(get_db_session),
):
    """
    Return servicelines whose name LIKE q.
    """
    stmt = select(ServiceLine).where(ServiceLine.name.ilike(f"%{q}%"))
    servicelines = db.exec(stmt).all()

    if not servicelines:
        return []

    return servicelines