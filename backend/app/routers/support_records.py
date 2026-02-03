"""支援記録APIルーター"""
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from app.database import get_db
from app.models.support_record import SupportRecord
from app.models.office import Office
from app.models.supporter import Supporter
from app.models.client import Client
from app.schemas.support_record import (
    SupportRecordCreate,
    SupportRecordUpdate,
    SupportRecordResponse,
    SupportRecordListResponse,
)

router = APIRouter()


def calculate_duration_minutes(start_time: time, end_time: time) -> int:
    """開始時刻と終了時刻から支援時間（分）を計算する"""
    start_minutes = start_time.hour * 60 + start_time.minute
    end_minutes = end_time.hour * 60 + end_time.minute
    
    # 日をまたぐ場合（例：23:00 - 01:00）
    if end_minutes < start_minutes:
        end_minutes += 24 * 60
    
    return end_minutes - start_minutes


def record_to_response(record: SupportRecord) -> SupportRecordResponse:
    """SupportRecordモデルをSupportRecordResponseに変換"""
    return SupportRecordResponse(
        id=record.id,
        office_id=record.office_id,
        supporter_id=record.supporter_id,
        client_id=record.client_id,
        support_date=record.support_date,
        start_time=record.start_time,
        end_time=record.end_time,
        start_location=record.start_location,
        end_location=record.end_location,
        destination=record.destination,
        support_content=record.support_content,
        support_duration_minutes=record.support_duration_minutes,
        office_name=record.office.name if record.office else None,
        supporter_name=record.supporter.name if record.supporter else None,
        client_name=record.client.name if record.client else None,
        client_municipality=record.client.municipality if record.client else None,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


@router.get("", response_model=SupportRecordListResponse, summary="支援記録一覧取得")
def get_support_records(
    supporter_id: Optional[int] = Query(None, description="支援者IDでフィルタ"),
    client_id: Optional[int] = Query(None, description="利用者IDでフィルタ"),
    year: Optional[int] = Query(None, description="年でフィルタ"),
    month: Optional[int] = Query(None, ge=1, le=12, description="月でフィルタ"),
    date_from: Optional[date] = Query(None, description="開始日"),
    date_to: Optional[date] = Query(None, description="終了日"),
    skip: int = Query(0, ge=0, description="スキップ件数"),
    limit: int = Query(100, ge=1, le=10000, description="取得件数"),
    db: Session = Depends(get_db)
):
    """支援記録を条件で絞り込んで取得する"""
    query = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    )
    
    if supporter_id:
        query = query.filter(SupportRecord.supporter_id == supporter_id)
    
    if client_id:
        query = query.filter(SupportRecord.client_id == client_id)
    
    if year and month:
        # 年月でフィルタ
        from calendar import monthrange
        start_date = date(year, month, 1)
        _, last_day = monthrange(year, month)
        end_date = date(year, month, last_day)
        query = query.filter(
            SupportRecord.support_date >= start_date,
            SupportRecord.support_date <= end_date
        )
    elif date_from or date_to:
        if date_from:
            query = query.filter(SupportRecord.support_date >= date_from)
        if date_to:
            query = query.filter(SupportRecord.support_date <= date_to)
    
    # 総件数
    total = query.count()
    
    # ソートとページネーション
    records = query.order_by(
        SupportRecord.support_date.desc(),
        SupportRecord.start_time.desc()
    ).offset(skip).limit(limit).all()
    
    return SupportRecordListResponse(
        items=[record_to_response(r) for r in records],
        total=total
    )


@router.get("/{record_id}", response_model=SupportRecordResponse, summary="支援記録詳細取得")
def get_support_record(record_id: int, db: Session = Depends(get_db)):
    """指定IDの支援記録を取得する"""
    record = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    ).filter(SupportRecord.id == record_id).first()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支援記録が見つかりません"
        )
    return record_to_response(record)


@router.post("", response_model=SupportRecordResponse, status_code=status.HTTP_201_CREATED, summary="支援記録登録")
def create_support_record(record_data: SupportRecordCreate, db: Session = Depends(get_db)):
    """新しい支援記録を登録する"""
    # 関連データの存在チェック
    if not db.query(Office).filter(Office.id == record_data.office_id).first():
        raise HTTPException(status_code=400, detail="指定された事業所が存在しません")
    if not db.query(Supporter).filter(Supporter.id == record_data.supporter_id).first():
        raise HTTPException(status_code=400, detail="指定された支援者が存在しません")
    if not db.query(Client).filter(Client.id == record_data.client_id).first():
        raise HTTPException(status_code=400, detail="指定された利用者が存在しません")
    
    # 支援時間を自動計算
    duration_minutes = calculate_duration_minutes(record_data.start_time, record_data.end_time)
    
    record = SupportRecord(
        **record_data.model_dump(),
        support_duration_minutes=duration_minutes
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    
    # リレーションを読み込んで返す
    record = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    ).filter(SupportRecord.id == record.id).first()
    
    return record_to_response(record)


@router.put("/{record_id}", response_model=SupportRecordResponse, summary="支援記録更新")
def update_support_record(record_id: int, record_data: SupportRecordUpdate, db: Session = Depends(get_db)):
    """指定IDの支援記録を更新する"""
    record = db.query(SupportRecord).filter(SupportRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支援記録が見つかりません"
        )
    
    update_data = record_data.model_dump(exclude_unset=True)
    
    # 関連データの存在チェック
    if "office_id" in update_data:
        if not db.query(Office).filter(Office.id == update_data["office_id"]).first():
            raise HTTPException(status_code=400, detail="指定された事業所が存在しません")
    if "supporter_id" in update_data:
        if not db.query(Supporter).filter(Supporter.id == update_data["supporter_id"]).first():
            raise HTTPException(status_code=400, detail="指定された支援者が存在しません")
    if "client_id" in update_data:
        if not db.query(Client).filter(Client.id == update_data["client_id"]).first():
            raise HTTPException(status_code=400, detail="指定された利用者が存在しません")
    
    for key, value in update_data.items():
        setattr(record, key, value)
    
    # 時刻が更新された場合、支援時間を再計算
    if "start_time" in update_data or "end_time" in update_data:
        record.support_duration_minutes = calculate_duration_minutes(
            record.start_time, record.end_time
        )
    
    db.commit()
    db.refresh(record)
    
    # リレーションを読み込んで返す
    record = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    ).filter(SupportRecord.id == record.id).first()
    
    return record_to_response(record)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT, summary="支援記録削除")
def delete_support_record(record_id: int, db: Session = Depends(get_db)):
    """指定IDの支援記録を削除する"""
    record = db.query(SupportRecord).filter(SupportRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支援記録が見つかりません"
        )
    
    db.delete(record)
    db.commit()
