from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from ...models import Country, generate_id
from ...schemas import CountryCreate, CountryRead, CountryUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/countries", tags=["countries"])


@router.get("/", response_model=list[CountryRead])
def list_countries(
    db: Session = Depends(get_db_session),
    region_id: str | None = Query(default=None),
):
    stmt = select(Country)
    if region_id:
        stmt = stmt.where(Country.region_id == region_id)
    return db.exec(stmt).all()


@router.get("/{country_id}", response_model=CountryRead)
def get_country(country_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Country, country_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Country not found")
    return obj


@router.post("/", response_model=CountryRead, status_code=status.HTTP_201_CREATED)
def create_country(payload: CountryCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("Country", db)
    obj = Country(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{country_id}", response_model=CountryRead)
def update_country(
    country_id: str,
    payload: CountryUpdate,
    db: Session = Depends(get_db_session),
):
    obj = db.get(Country, country_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Country not found")

    data = payload.dict(exclude_unset=True)
    for k, v in data.items():
        setattr(obj, k, v)

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{country_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_country(country_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Country, country_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Country not found")
    db.delete(obj)
    db.commit()
    return None
