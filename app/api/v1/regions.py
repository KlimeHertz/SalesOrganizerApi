from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ...models import Region, generate_id
from ...schemas import RegionCreate, RegionRead, RegionUpdate
from ..deps import get_db_session

router = APIRouter(prefix="/regions", tags=["regions"])


@router.get("/", response_model=list[RegionRead])
def list_regions(db: Session = Depends(get_db_session)):
    return db.exec(select(Region)).all()


@router.get("/{region_id}", response_model=RegionRead)
def get_region(region_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Region, region_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Region not found")
    return obj


@router.post("/", response_model=RegionRead, status_code=status.HTTP_201_CREATED)
def create_region(payload: RegionCreate, db: Session = Depends(get_db_session)):
    new_id = generate_id("Region", db)
    obj = Region(id=new_id, **payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/{region_id}", response_model=RegionRead)
def update_region(
    region_id: str,
    payload: RegionUpdate,
    db: Session = Depends(get_db_session),
):
    obj = db.get(Region, region_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Region not found")

    data = payload.dict(exclude_unset=True)
    for k, v in data.items():
        setattr(obj, k, v)

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{region_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_region(region_id: str, db: Session = Depends(get_db_session)):
    obj = db.get(Region, region_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Region not found")
    db.delete(obj)
    db.commit()
    return None
