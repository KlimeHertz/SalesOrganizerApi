from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from ...models import Opportunity, generate_id
from ...schemas import (
    OpportunityCreate,
    OpportunityUpdate,
    OpportunityRead,
    OpportunityReadWithRelations,
)
from ..deps import get_db_session

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


@router.get("/", response_model=list[OpportunityReadWithRelations])
def list_opportunities(
    db: Session = Depends(get_db_session),
    accountid: str | None = Query(default=None),
    serviceline_id: str | None = Query(default=None),
):
    stmt = (
        select(Opportunity)
        .options(
            selectinload(Opportunity.attachments),
            selectinload(Opportunity.account),
            selectinload(Opportunity.serviceline),
        )
    )
    if accountid:
        stmt = stmt.where(Opportunity.accountid == accountid)
    if serviceline_id:
        stmt = stmt.where(Opportunity.serviceline_id == serviceline_id)
    return db.exec(stmt).all()


@router.get("/{opp_id}", response_model=OpportunityReadWithRelations)
def get_opportunity(opp_id: str, db: Session = Depends(get_db_session)):
    stmt = (
        select(Opportunity)
        .where(Opportunity.id == opp_id)
        .options(
            selectinload(Opportunity.attachments),
            selectinload(Opportunity.account),
            selectinload(Opportunity.serviceline),
        )
    )
    opp = db.exec(stmt).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opp


@router.post("/", response_model=OpportunityRead, status_code=status.HTTP_201_CREATED)
def create_opportunity(
    payload: OpportunityCreate,
    db: Session = Depends(get_db_session),
):
    new_id = generate_id("Opportunity", db)
    obj = Opportunity(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{opp_id}", response_model=OpportunityRead)
def update_opportunity(
    opp_id: str,
    payload: OpportunityUpdate,
    db: Session = Depends(get_db_session),
):
    opp = db.get(Opportunity, opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(opp, field, value)

    db.add(opp)
    db.commit()
    db.refresh(opp)
    return opp


@router.delete("/{opp_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_opportunity(opp_id: str, db: Session = Depends(get_db_session)):
    opp = db.get(Opportunity, opp_id)
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    db.delete(opp)
    db.commit()
    return None
