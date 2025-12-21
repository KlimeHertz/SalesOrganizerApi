from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from ...models import Account, generate_id, ServiceLine
from sqlalchemy.orm import selectinload
from ...schemas import AccountCreate, AccountRead, AccountUpdate, AccountFilter, AccountFromCompanyConversion
from ..deps import get_db_session

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("/", response_model=list[AccountRead])
def list_accounts(
    db: Session = Depends(get_db_session),
    q: str | None = Query(default=None, description="Search by name"),
):
    stmt = select(Account).options(
        selectinload(Account.company_rel),
        selectinload(Account.contact_rel),
        selectinload(Account.servicelines_rel),
    )
    
    if q:
        stmt = stmt.where(Account.name.contains(q))
    return db.exec(stmt).all()


@router.get("/{account_id}", response_model=AccountRead)
def get_account(account_id: str, db: Session = Depends(get_db_session)):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.post("/", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(payload: AccountCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("Account", db)
    obj = Account(id=new_id, **payload.dict())
    for sl in payload.servicelines:
        stmt_sl = select(ServiceLine).where(ServiceLine.id == sl)
        serviceLine = db.exec(stmt_sl).first()
        if serviceLine:
            obj.servicelines_rel.append(serviceLine)
        
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{account_id}", response_model=AccountRead)
def update_account(
    account_id: str,
    payload: AccountUpdate,
    db: Session = Depends(get_db_session),
):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    account.servicelines_rel.clear()
    
    for sl in payload.servicelines:
        stmt_sl = select(ServiceLine).where(ServiceLine.id == sl)
        serviceLine = db.exec(stmt_sl).first()
        if serviceLine and serviceLine not in account.servicelines_rel:
            account.servicelines_rel.append(serviceLine)

    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(account, field):
            setattr(account, field, value)

    db.add(account)
    db.commit()
    db.refresh(account)
    return account

@router.post("/from-company", response_model=AccountFromCompanyConversion, status_code=status.HTTP_201_CREATED)
def create_account_from_company(
    payload: AccountCreate,
    db: Session = Depends(get_db_session),
):
    # Check if an account already exists for the given company
    stmt = select(Account).where(Account.companyid == payload.companyid)
    existing_account = db.exec(stmt).first()
    if existing_account:
        return AccountFromCompanyConversion(is_existing_account=True)

    # Create new account
    new_id = generate_id("Account", db)
    obj = Account(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return AccountFromCompanyConversion(is_existing_account=False)

@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: str, db: Session = Depends(get_db_session)):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    db.delete(account)
    db.commit()
    return None

@router.get("/like/", response_model=list[AccountRead])
def accounts_like_name(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db_session),
):
    stmt = select(Account).where(Account.name.ilike(f"%{q}%"))
    accounts = db.exec(stmt).all()

    if not accounts:
        return []

    return accounts

@router.post("/filter", response_model=list[AccountRead])
def filter_accounts(
    filter: AccountFilter,
    db: Session = Depends(get_db_session),
):
    stmt = select(Account)
    if filter.name:
        stmt = stmt.where(Account.name.contains(filter.name))
    if filter.industry:
        stmt = stmt.where(Account.industry == filter.industry)
    if filter.companyid:
        stmt = stmt.where(Account.companyid == filter.companyid)
    if filter.tags:
        stmt = stmt.where(Account.tags.contains(filter.tags))
    if filter.contactid:
        stmt = stmt.where(Account.contactid == filter.contactid)
    if filter.created_from:
        stmt = stmt.where(Account.created_at >= filter.created_from)
    if filter.created_to:
        stmt = stmt.where(Account.created_at <= filter.created_to)
    
    return db.exec(stmt).all()