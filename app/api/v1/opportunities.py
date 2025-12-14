from warnings import filters
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from ...models import Opportunity, generate_id, ServiceLineOpportunityLink, Attachment, ServiceLine, Staffing, AttachementOpportunityLink, StaffingOpportunityLink
from ...schemas import (
    OpportunityCreate,
    OpportunityUpdate,
    OpportunityRead,
    OpportunityReadWithRelations,
    OpportunityReadLike,
    OpportunityFilter,
    OpportunityBulkDeleteRequest
)
from datetime import datetime
from ..deps import get_db_session

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


@router.get("/", response_model=list[OpportunityReadWithRelations])
def list_opportunities(
    db: Session = Depends(get_db_session),
):
    stmt = (
        select(Opportunity)
        .options(
            selectinload(Opportunity.attachments_rel),
            selectinload(Opportunity.account_rel),
            selectinload(Opportunity.serviceline_rel),
        )
    )
    return db.exec(stmt).all()


@router.get("/{opp_id}", response_model=OpportunityReadWithRelations)
def get_opportunity(opp_id: str, db: Session = Depends(get_db_session)):
    stmt = (
        select(Opportunity)
        .where(Opportunity.id == opp_id)
        .options(
            selectinload(Opportunity.attachments_rel),
            selectinload(Opportunity.account_rel),
            selectinload(Opportunity.serviceline_rel),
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

    # 1) Extract IDs from payload
    serviceline_rel = payload.serviceline_rel or []
    attachments_rel = payload.attachments_rel or []

    # 2) Map camelCase → snake_case and drop fields not in the model
    base_data = payload.dict(
        exclude={
            "serviceline_rel",
            "attachments_rel",
            "created_at",
            "updated_at",
        }
    )

    obj = Opportunity(id=new_id, **base_data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    
    for sl in serviceline_rel:
        stmt_sl = select(ServiceLine).where(ServiceLine.id == sl)
        serviceLine = db.exec(stmt_sl).first()
        if serviceLine:
            obj.serviceline_rel.append(serviceLine)

    
    for att in attachments_rel:
        stmt_att = select(Attachment).where(Attachment.id == att)
        attachment = db.exec(stmt_att).first()
        if attachment:
            obj.attachments_rel.append(attachment)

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


@router.delete("/bulk-delete", status_code=status.HTTP_204_NO_CONTENT)
def delete_opportunity(payload: OpportunityBulkDeleteRequest, db: Session = Depends(get_db_session)):
    for opp_id in payload.ids:
        opp = db.get(Opportunity, opp_id)
        #get the relationships and clear them
        serviceline_rel = select(ServiceLineOpportunityLink).where(ServiceLineOpportunityLink.opportunity_id == opp_id)
        attachment_rel = select(AttachementOpportunityLink).where(AttachementOpportunityLink.opportunity_id == opp_id)
        staffing_rel = select(StaffingOpportunityLink).where(StaffingOpportunityLink.opportunity_id == opp_id)
        
        for sllink in db.exec(serviceline_rel).all():
            db.delete(sllink)
        
        for attlink in db.exec(attachment_rel).all():
            db.delete(attlink)
        
        for stafflink in db.exec(staffing_rel).all():
            db.delete(stafflink)
        
        if not opp:
            raise HTTPException(status_code=404, detail="Opportunity not found")
        db.delete(opp)
        db.commit()
    return None

@router.get("/like", response_model=list[OpportunityReadWithRelations])
def opportunity_like(
    name: str = Query(..., min_length=1),
    db: Session = Depends(get_db_session),
):
    stmt = (
        select(Opportunity.id, Opportunity.name)
        .options(
            selectinload(Opportunity.attachments_rel),
            selectinload(Opportunity.account_rel),
            selectinload(Opportunity.serviceline_rel),
        )
        .where(Opportunity.name.ilike(f"%{name}%"))
    )
    opps = db.exec(stmt).all()
    if not opps:
        raise HTTPException(status_code=404, detail="No matching Opportunities found")
    return opps


@router.post("/filter", response_model=list[OpportunityReadWithRelations])
def filter_opportunities(
    filters: OpportunityFilter,
    db: Session = Depends(get_db_session),
):
    if filters.serviceline_id is None:
        stmt = (
            select(Opportunity)
            .options(
                selectinload(Opportunity.account_rel),
                selectinload(Opportunity.serviceline_rel),
                selectinload(Opportunity.attachments_rel),
            )
            )
    else:
        stmt = (
            select(Opportunity)
            .join(
                ServiceLineOpportunityLink,
                ServiceLineOpportunityLink.opportunity_id == Opportunity.id,
            )
            .join(ServiceLine, ServiceLine.id == ServiceLineOpportunityLink.serviceline_id)
            .where(ServiceLine.id == filters.serviceline_id)  
            .options(
                selectinload(Opportunity.account_rel),
                selectinload(Opportunity.serviceline_rel),
                selectinload(Opportunity.attachments_rel),
            )
            .distinct()
        )
    # source
    if filters.source:
        stmt = stmt.where(Opportunity.source == filters.source)

    # accountid
    if filters.account_id:
        stmt = stmt.where(Opportunity.accountid == filters.account_id)

    # ownerid
    if filters.ownerId:
        stmt = stmt.where(Opportunity.ownerid == filters.ownerId)

    # created_from
    if filters.created_from:
        stmt = stmt.where(Opportunity.created_at >= filters.created_from)

    # created_to
    if filters.created_to:
        stmt = stmt.where(Opportunity.created_at <= filters.created_to)    

    opps = db.exec(stmt).all()
    return opps