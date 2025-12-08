from fastapi import APIRouter, Depends, HTTPException, status, Query,  File, UploadFile, Form
from sqlmodel import Session, select

import app
from ...models import Contact, generate_id, Company
from sqlalchemy.orm import selectinload
from ...schemas import CompanyBase, CompanyCreate, CompanyRead, CompanyUpdate, CompanyFilter
from ..deps import get_db_session
from ...core.config import settings
from pathlib import Path
from uuid import uuid4
from datetime import datetime
from typing import List


router = APIRouter(prefix="/companies", tags=["companies"])

@router.get("/", response_model=List[CompanyRead])
def list_companies(session: Session = Depends(get_db_session)):
    stmt = (
        select(Company)
        .options(
            selectinload(Company.contact_rel),
            selectinload(Company.country_rel),
        )
        .order_by(Company.created_at.desc())
    )
    companies = session.exec(stmt).all()
    return companies


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(company_id: str, session: Session = Depends(get_db_session)):
    stmt = (
        select(Company)
        .where(Company.id == company_id)
        .options(
            selectinload(Company.contact_rel),
            selectinload(Company.country_rel),
        )
    )
    company = session.exec(stmt).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.post("/", response_model=CompanyRead)
def create_company(
    payload: CompanyCreate,
    session: Session = Depends(get_db_session),
):
    company = Company.from_orm(payload)

    # Generate ID if you use your helper
    if not company.id:
        company.id = generate_id("Company", session)

    session.add(company)
    session.commit()
    session.refresh(company)
    return company


@router.put("/{company_id}", response_model=CompanyRead)
def update_company(
    company_id: str,
    payload: CompanyUpdate,
    session: Session = Depends(get_db_session),
):
    company = session.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    data = payload.dict(exclude_unset=True)
    # ensure we don't overwrite id with something else
    data.pop("id", None)

    for key, value in data.items():
        setattr(company, key, value)

    company.updated_at = datetime.utcnow()

    session.add(company)
    session.commit()
    session.refresh(company)
    return company


@router.delete("/{company_id}", status_code=204)
def delete_company(company_id: str, session: Session = Depends(get_db_session)):
    company = session.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    session.delete(company)
    session.commit()
    return

@router.post("/filter", response_model=List[CompanyRead])
def filter_companies(
    filters: CompanyFilter,
    session: Session = Depends(get_db_session),
):
    stmt = (
        select(Company)
        .options(
            selectinload(Company.contact_rel),
            selectinload(Company.country_rel),
        )
    )

    if filters.name:
        stmt = stmt.where(Company.name.ilike(f"%{filters.name}%"))
    if filters.ice:
        stmt = stmt.where(Company.ice.ilike(f"%{filters.ice}%"))
    if filters.regcom:
        stmt = stmt.where(Company.regcom.ilike(f"%{filters.regcom}%"))
    if filters.phone:
        stmt = stmt.where(Company.phone.ilike(f"%{filters.phone}%"))
    if filters.email:
        stmt = stmt.where(Company.email.ilike(f"%{filters.email}%"))
    if filters.countryid:
        stmt = stmt.where(Company.countryid == filters.countryid)
    if filters.location:
        stmt = stmt.where(Company.location.ilike(f"%{filters.location}%"))
    if filters.role:
        stmt = stmt.where(Company.role.ilike(f"%{filters.role}%"))
    if filters.contactid:
        stmt = stmt.where(Company.contactid == filters.contactid)

    if filters.created_from:
        stmt = stmt.where(Company.created_at >= filters.created_from)
    if filters.created_to:
        stmt = stmt.where(Company.created_at <= filters.created_to)

    stmt = stmt.order_by(Company.created_at.desc())

    companies = session.exec(stmt).all()
    return companies

@router.get("/like/", response_model=List[CompanyRead])
def like_companies(
    q: str = Query(..., min_length=1, description="Search term for company name or ICE"),
    session: Session = Depends(get_db_session),
):
    """
    Simple LIKE search on company name and ICE.
    Used for typeahead / RelationField.
    """
    stmt = (
        select(Company)
        .where(
            (Company.name.ilike(f"%{q}%")) |
            (Company.ice.ilike(f"%{q}%"))
        )
        .options(
            selectinload(Company.contact_rel),
            selectinload(Company.country_rel),
        )
        .order_by(Company.name.asc())
    )
    companies = session.exec(stmt).all()
    return companies
