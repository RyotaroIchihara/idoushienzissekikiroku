"""レポートAPIルーター"""
from datetime import date
from calendar import monthrange
from urllib.parse import quote
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from typing import Optional, List
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.support_record import SupportRecord
from app.models.supporter import Supporter
from app.services.excel_export import ExcelExportService

router = APIRouter()


class MonthlyReportItem(BaseModel):
    """月次報告書の項目"""
    id: int
    office_name: str
    supporter_name: str
    client_name: str
    client_municipality: str
    support_date: date
    start_time: str
    end_time: str
    destination: str
    support_duration_minutes: int
    support_duration_formatted: str


class MonthlyReportResponse(BaseModel):
    """月次報告書レスポンス"""
    year: int
    month: int
    supporter_id: Optional[int] = None
    supporter_name: Optional[str] = None
    items: List[MonthlyReportItem]
    total_records: int
    total_duration_minutes: int
    total_duration_formatted: str


def format_duration(minutes: int) -> str:
    """分を時間単位（小数）にフォーマット"""
    hours = minutes / 60
    # 小数点以下2桁まで、不要な0は削除
    formatted = f"{hours:.2f}".rstrip('0').rstrip('.')
    return formatted


@router.get("/monthly", response_model=MonthlyReportResponse, summary="月次報告書データ取得")
def get_monthly_report(
    year: int = Query(..., ge=2000, le=2100, description="年"),
    month: int = Query(..., ge=1, le=12, description="月"),
    supporter_id: Optional[int] = Query(None, description="支援者ID"),
    db: Session = Depends(get_db)
):
    """指定年月の月次報告書データを取得する"""
    # 日付範囲を計算
    start_date = date(year, month, 1)
    _, last_day = monthrange(year, month)
    end_date = date(year, month, last_day)

    # クエリを構築
    query = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    ).filter(
        SupportRecord.support_date >= start_date,
        SupportRecord.support_date <= end_date
    )

    if supporter_id:
        query = query.filter(SupportRecord.supporter_id == supporter_id)

    records = query.order_by(SupportRecord.support_date, SupportRecord.start_time).all()

    # 支援者名を取得
    supporter_name = None
    if supporter_id:
        supporter = db.query(Supporter).filter(Supporter.id == supporter_id).first()
        if supporter:
            supporter_name = supporter.name

    # レスポンスを構築
    items = []
    total_minutes = 0

    for record in records:
        items.append(MonthlyReportItem(
            id=record.id,
            office_name=record.office.name if record.office else "",
            supporter_name=record.supporter.name if record.supporter else "",
            client_name=record.client.name if record.client else "",
            client_municipality=record.client.municipality if record.client else "",
            support_date=record.support_date,
            start_time=record.start_time.strftime("%H:%M"),
            end_time=record.end_time.strftime("%H:%M"),
            destination=record.destination,
            support_duration_minutes=record.support_duration_minutes,
            support_duration_formatted=format_duration(record.support_duration_minutes),
        ))
        total_minutes += record.support_duration_minutes

    return MonthlyReportResponse(
        year=year,
        month=month,
        supporter_id=supporter_id,
        supporter_name=supporter_name,
        items=items,
        total_records=len(records),
        total_duration_minutes=total_minutes,
        total_duration_formatted=format_duration(total_minutes),
    )


@router.get("/monthly/export", summary="月次報告書Excelダウンロード")
def export_monthly_report(
    year: int = Query(..., ge=2000, le=2100, description="年"),
    month: int = Query(..., ge=1, le=12, description="月"),
    supporter_id: Optional[int] = Query(None, description="支援者ID"),
    db: Session = Depends(get_db)
):
    """月次報告書をExcelファイルとしてダウンロードする"""
    # 日付範囲を計算
    start_date = date(year, month, 1)
    _, last_day = monthrange(year, month)
    end_date = date(year, month, last_day)

    # クエリを構築
    query = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    ).filter(
        SupportRecord.support_date >= start_date,
        SupportRecord.support_date <= end_date
    )

    supporter_name = None
    if supporter_id:
        query = query.filter(SupportRecord.supporter_id == supporter_id)
        supporter = db.query(Supporter).filter(Supporter.id == supporter_id).first()
        if supporter:
            supporter_name = supporter.name

    records = query.order_by(SupportRecord.support_date, SupportRecord.start_time).all()

    # Excelファイルを生成
    excel_file = ExcelExportService.create_monthly_report(
        records=records,
        year=year,
        month=month,
        supporter_name=supporter_name
    )

    # ファイル名を生成（URLエンコード）
    filename = f"monthly_report_{year}{month:02d}"
    if supporter_name:
        filename += f"_{supporter_name}"
    filename += ".xlsx"
    encoded_filename = quote(filename)

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}
    )


@router.get("/record/{record_id}/export", summary="サービス実施記録表Excelダウンロード")
def export_service_record(record_id: int, db: Session = Depends(get_db)):
    """サービス実施記録表をExcelファイルとしてダウンロードする"""
    record = db.query(SupportRecord).options(
        joinedload(SupportRecord.office),
        joinedload(SupportRecord.supporter),
        joinedload(SupportRecord.client),
    ).filter(SupportRecord.id == record_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="支援記録が見つかりません")

    # Excelファイルを生成
    excel_file = ExcelExportService.create_service_record(record)

    # ファイル名を生成（{支援日}{利用者氏名}.xlsx形式、URLエンコード）
    date_str = record.support_date.strftime("%Y%m%d")
    client_name = record.client.name if record.client else ""
    filename = f"{date_str}{client_name}.xlsx"
    encoded_filename = quote(filename)

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}
    )
