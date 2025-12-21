from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from ...models import Staffing, generate_id
from ...schemas import (
    StaffingCreate,
    StaffingUpdate,
    StaffingRead,
    StaffingReadWithRelations,
    StaffingFilter,
    StaffingBulkDeleteRequest
)
from ..deps import get_db_session

router = APIRouter(prefix="/staffings", tags=["staffings"])


@router.get("/", response_model=list[StaffingReadWithRelations])
def list_staffings(
    db: Session = Depends(get_db_session),
    accountid: str | None = Query(default=None),
    opportunityid: str | None = Query(default=None),
):
    stmt = (
        select(Staffing)
        .options(
            selectinload(Staffing.opportunity_rel),
            selectinload(Staffing.account_rel),
            selectinload(Staffing.serviceline_rel),
        )
    )
    if accountid:
        stmt = stmt.where(Staffing.accountid == accountid)
    if opportunityid:
        stmt = stmt.where(Staffing.opportunityid == opportunityid)

    return db.exec(stmt).all()


@router.get("/{staffing_id}", response_model=StaffingReadWithRelations)
def get_staffing(staffing_id: str, db: Session = Depends(get_db_session)):
    stmt = (
        select(Staffing)
        .where(Staffing.id == staffing_id)
        .options(
            selectinload(Staffing.opportunity_rel),
            selectinload(Staffing.account_rel),
            selectinload(Staffing.serviceline_rel),
        )
    )
    stf = db.exec(stmt).first()
    if not stf:
        raise HTTPException(status_code=404, detail="Staffing not found")
    return stf


@router.post("/", response_model=StaffingRead, status_code=status.HTTP_201_CREATED)
def create_staffing(
    payload: StaffingCreate,
    db: Session = Depends(get_db_session),
):
    new_id = generate_id("Staffing", db)
    obj = Staffing(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{staffing_id}", response_model=StaffingRead)
def update_staffing(
    staffing_id: str,
    payload: StaffingUpdate,
    db: Session = Depends(get_db_session),
):
    stf = db.get(Staffing, staffing_id)
    if not stf:
        raise HTTPException(status_code=404, detail="Staffing not found")

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(stf, field, value)

    db.add(stf)
    db.commit()
    db.refresh(stf)
    return stf


@router.delete("/bulk-delete", status_code=status.HTTP_204_NO_CONTENT)
def bulk_delete_staffings(
    staffing_ids: StaffingBulkDeleteRequest,
    db: Session = Depends(get_db_session),
):
    stmt = select(Staffing).where(Staffing.id.in_(staffing_ids.ids))
    staffings = db.exec(stmt).all()
    for stf in staffings:
        db.delete(stf)
    db.commit()
    return None

@router.post("/filter", response_model=list[StaffingReadWithRelations])
def filter_staffings(
    payload: StaffingFilter,
    db: Session = Depends(get_db_session),
):
    stmt = (
        select(Staffing)
        .options(
            selectinload(Staffing.opportunity_rel),
            selectinload(Staffing.account_rel),
            selectinload(Staffing.serviceline_rel),
        )
    )

    if (payload.account_id):
        stmt = stmt.where(Staffing.accountid == payload.account_id)
    if (payload.opportunity_id):
        stmt = stmt.where(Staffing.opportunityid == payload.opportunity_id)
    if (payload.serviceline_id):
        stmt = stmt.where(Staffing.servicelineid == payload.serviceline_id)
    if (payload.profile):
        stmt = stmt.where(Staffing.profile == payload.profile)
    if (payload.status):
        stmt = stmt.where(Staffing.status == payload.status)
    if (payload.tcv_min):
        stmt = stmt.where(Staffing.tcv >= payload.tcv_min)
    if (payload.tcv_max):
        stmt = stmt.where(Staffing.tcv <= payload.tcv_max)
    if (payload.fy_min):
        stmt = stmt.where(Staffing.fy >= payload.fy_min)
    if (payload.fy_max):
        stmt = stmt.where(Staffing.fy <= payload.fy_max)
    
    obj = db.exec(stmt).all()
    return obj