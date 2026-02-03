"""事業所APIルーター"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.office import Office
from app.schemas.office import OfficeCreate, OfficeUpdate, OfficeResponse

router = APIRouter()


@router.get("", response_model=List[OfficeResponse], summary="事業所一覧取得")
def get_offices(db: Session = Depends(get_db)):
    """すべての事業所を取得する"""
    offices = db.query(Office).order_by(Office.name).all()
    return offices


@router.get("/{office_id}", response_model=OfficeResponse, summary="事業所詳細取得")
def get_office(office_id: int, db: Session = Depends(get_db)):
    """指定IDの事業所を取得する"""
    office = db.query(Office).filter(Office.id == office_id).first()
    if not office:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="事業所が見つかりません"
        )
    return office


@router.post("", response_model=OfficeResponse, status_code=status.HTTP_201_CREATED, summary="事業所登録")
def create_office(office_data: OfficeCreate, db: Session = Depends(get_db)):
    """新しい事業所を登録する"""
    # 重複チェック
    existing = db.query(Office).filter(Office.name == office_data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="同名の事業所が既に存在します"
        )
    
    office = Office(**office_data.model_dump())
    db.add(office)
    db.commit()
    db.refresh(office)
    return office


@router.put("/{office_id}", response_model=OfficeResponse, summary="事業所更新")
def update_office(office_id: int, office_data: OfficeUpdate, db: Session = Depends(get_db)):
    """指定IDの事業所を更新する"""
    office = db.query(Office).filter(Office.id == office_id).first()
    if not office:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="事業所が見つかりません"
        )
    
    update_data = office_data.model_dump(exclude_unset=True)
    
    # 名前の重複チェック
    if "name" in update_data:
        existing = db.query(Office).filter(
            Office.name == update_data["name"],
            Office.id != office_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="同名の事業所が既に存在します"
            )
    
    for key, value in update_data.items():
        setattr(office, key, value)
    
    db.commit()
    db.refresh(office)
    return office


@router.delete("/{office_id}", status_code=status.HTTP_204_NO_CONTENT, summary="事業所削除")
def delete_office(office_id: int, db: Session = Depends(get_db)):
    """指定IDの事業所を削除する"""
    office = db.query(Office).filter(Office.id == office_id).first()
    if not office:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="事業所が見つかりません"
        )
    
    db.delete(office)
    db.commit()
