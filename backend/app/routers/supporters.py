"""支援者APIルーター"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from app.database import get_db
from app.models.supporter import Supporter
from app.models.office import Office
from app.schemas.supporter import SupporterCreate, SupporterUpdate, SupporterResponse

router = APIRouter()


def supporter_to_response(supporter: Supporter) -> SupporterResponse:
    """SupporterモデルをSupporterResponseに変換"""
    return SupporterResponse(
        id=supporter.id,
        name=supporter.name,
        office_id=supporter.office_id,
        office_name=supporter.office.name if supporter.office else None,
        created_at=supporter.created_at,
        updated_at=supporter.updated_at,
    )


@router.get("", response_model=List[SupporterResponse], summary="支援者一覧取得")
def get_supporters(
    office_id: Optional[int] = Query(None, description="事業所IDでフィルタ"),
    db: Session = Depends(get_db)
):
    """すべての支援者を取得する"""
    query = db.query(Supporter).options(joinedload(Supporter.office))
    
    if office_id:
        query = query.filter(Supporter.office_id == office_id)
    
    supporters = query.order_by(Supporter.name).all()
    return [supporter_to_response(s) for s in supporters]


@router.get("/{supporter_id}", response_model=SupporterResponse, summary="支援者詳細取得")
def get_supporter(supporter_id: int, db: Session = Depends(get_db)):
    """指定IDの支援者を取得する"""
    supporter = db.query(Supporter).options(
        joinedload(Supporter.office)
    ).filter(Supporter.id == supporter_id).first()
    
    if not supporter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支援者が見つかりません"
        )
    return supporter_to_response(supporter)


@router.post("", response_model=SupporterResponse, status_code=status.HTTP_201_CREATED, summary="支援者登録")
def create_supporter(supporter_data: SupporterCreate, db: Session = Depends(get_db)):
    """新しい支援者を登録する"""
    # 事業所の存在チェック
    office = db.query(Office).filter(Office.id == supporter_data.office_id).first()
    if not office:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="指定された事業所が存在しません"
        )
    
    supporter = Supporter(**supporter_data.model_dump())
    db.add(supporter)
    db.commit()
    db.refresh(supporter)
    
    # リレーションを読み込んで返す
    supporter = db.query(Supporter).options(
        joinedload(Supporter.office)
    ).filter(Supporter.id == supporter.id).first()
    
    return supporter_to_response(supporter)


@router.put("/{supporter_id}", response_model=SupporterResponse, summary="支援者更新")
def update_supporter(supporter_id: int, supporter_data: SupporterUpdate, db: Session = Depends(get_db)):
    """指定IDの支援者を更新する"""
    supporter = db.query(Supporter).filter(Supporter.id == supporter_id).first()
    if not supporter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支援者が見つかりません"
        )
    
    update_data = supporter_data.model_dump(exclude_unset=True)
    
    # 事業所の存在チェック
    if "office_id" in update_data:
        office = db.query(Office).filter(Office.id == update_data["office_id"]).first()
        if not office:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="指定された事業所が存在しません"
            )
    
    for key, value in update_data.items():
        setattr(supporter, key, value)
    
    db.commit()
    db.refresh(supporter)
    
    # リレーションを読み込んで返す
    supporter = db.query(Supporter).options(
        joinedload(Supporter.office)
    ).filter(Supporter.id == supporter.id).first()
    
    return supporter_to_response(supporter)


@router.delete("/{supporter_id}", status_code=status.HTTP_204_NO_CONTENT, summary="支援者削除")
def delete_supporter(supporter_id: int, db: Session = Depends(get_db)):
    """指定IDの支援者を削除する"""
    supporter = db.query(Supporter).filter(Supporter.id == supporter_id).first()
    if not supporter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支援者が見つかりません"
        )
    
    db.delete(supporter)
    db.commit()
