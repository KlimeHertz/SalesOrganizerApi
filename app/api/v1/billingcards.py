# app/api/v1/billingcards.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select

from ...models import BillingCard, generate_id
from ...schemas import BillingCardCreate, BillingCardRead, BillingCardUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/billingcards", tags=["billingcards"])


@router.get("/", response_model=list[BillingCardRead])
def list_billingcards(
    db: Session = Depends(get_db_session),
    service_line: str | None = Query(default=None),
    region: str | None = Query(default=None),
    period: str | None = Query(default=None),
    billing_profile: str | None = Query(default=None),
):
    """
    List billing cards, optionally filtered by service_line, region and period.
    """
    stmt = select(BillingCard)

    if service_line:
        stmt = stmt.where(BillingCard.service_line == service_line)
    if region:
        stmt = stmt.where(BillingCard.region == region)
    if period:
        stmt = stmt.where(BillingCard.period == period)
    if billing_profile:
        stmt = stmt.where(BillingCard.billing_profile == billing_profile)
        
    return db.exec(stmt).all()


@router.get("/{billingcard_id}", response_model=BillingCardRead)
def get_billingcard(
    billingcard_id: str,
    db: Session = Depends(get_db_session),
):
    obj = db.get(BillingCard, billingcard_id)
    if not obj:
        raise HTTPException(status_code=404, detail="BillingCard not found")
    return obj


@router.post("/", response_model=BillingCardRead, status_code=status.HTTP_201_CREATED)
def create_billingcard(
    payload: BillingCardCreate,
    db: Session = Depends(get_db_session),
):
    new_id = generate_id("BillingCard", db)
    obj = BillingCard(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{billingcard_id}", response_model=BillingCardRead)
def update_billingcard(
    billingcard_id: str,
    payload: BillingCardUpdate,
    db: Session = Depends(get_db_session),
):
    obj = db.get(BillingCard, billingcard_id)
    if not obj:
        raise HTTPException(status_code=404, detail="BillingCard not found")

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(obj, field, value)

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{billingcard_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_billingcard(
    billingcard_id: str,
    db: Session = Depends(get_db_session),
):
    obj = db.get(BillingCard, billingcard_id)
    if not obj:
        raise HTTPException(status_code=404, detail="BillingCard not found")
    db.delete(obj)
    db.commit()
    return None
