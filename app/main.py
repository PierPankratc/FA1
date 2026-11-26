from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Advertisement
from .schemas import AdvertisementCreate, AdvertisementOut, AdvertisementUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Advertisement Service")


@app.post(
    "/advertisement",
    response_model=AdvertisementOut,
    status_code=status.HTTP_201_CREATED,
)
def create_advertisement(
    payload: AdvertisementCreate,
    db: Session = Depends(get_db),
):
    ad = Advertisement(**payload.model_dump())
    db.add(ad)
    db.commit()
    db.refresh(ad)
    return ad


@app.get("/advertisement", response_model=list[AdvertisementOut])
def search_advertisements(
    title: Optional[str] = Query(None),
    description: Optional[str] = Query(None),
    price: Optional[float] = Query(None),
    author: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Advertisement)

    if title:
        query = query.filter(Advertisement.title.ilike(f"%{title}%"))
    if description:
        query = query.filter(Advertisement.description.ilike(f"%{description}%"))
    if price is not None:
        query = query.filter(Advertisement.price == price)
    if author:
        query = query.filter(Advertisement.author.ilike(f"%{author}%"))

    return query.order_by(Advertisement.created_at.desc()).all()


@app.get("/advertisement/{advertisement_id}", response_model=AdvertisementOut)
def get_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if ad is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return ad


@app.patch("/advertisement/{advertisement_id}", response_model=AdvertisementOut)
def update_advertisement(
    advertisement_id: int,
    payload: AdvertisementUpdate,
    db: Session = Depends(get_db),
):
    ad = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if ad is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ad, field, value)

    db.commit()
    db.refresh(ad)
    return ad


@app.delete(
    "/advertisement/{advertisement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_advertisement(advertisement_id: int, db: Session = Depends(get_db)):
    ad = db.query(Advertisement).filter(Advertisement.id == advertisement_id).first()
    if ad is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")

    db.delete(ad)
    db.commit()
    return None