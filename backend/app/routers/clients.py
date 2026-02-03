"""利用者APIルーター"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse

router = APIRouter()


@router.get("", response_model=List[ClientResponse], summary="利用者一覧取得")
def get_clients(db: Session = Depends(get_db)):
    """すべての利用者を取得する"""
    clients = db.query(Client).order_by(Client.name).all()
    return clients


@router.get("/{client_id}", response_model=ClientResponse, summary="利用者詳細取得")
def get_client(client_id: int, db: Session = Depends(get_db)):
    """指定IDの利用者を取得する"""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="利用者が見つかりません"
        )
    return client


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED, summary="利用者登録")
def create_client(client_data: ClientCreate, db: Session = Depends(get_db)):
    """新しい利用者を登録する"""
    client = Client(**client_data.model_dump())
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


@router.put("/{client_id}", response_model=ClientResponse, summary="利用者更新")
def update_client(client_id: int, client_data: ClientUpdate, db: Session = Depends(get_db)):
    """指定IDの利用者を更新する"""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="利用者が見つかりません"
        )
    
    update_data = client_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(client, key, value)
    
    db.commit()
    db.refresh(client)
    return client


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT, summary="利用者削除")
def delete_client(client_id: int, db: Session = Depends(get_db)):
    """指定IDの利用者を削除する"""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="利用者が見つかりません"
        )
    
    db.delete(client)
    db.commit()
