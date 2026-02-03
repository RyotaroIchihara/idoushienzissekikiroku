"""支援記録スキーマ"""
from datetime import date, time, datetime
from typing import Optional
from pydantic import BaseModel, Field


class SupportRecordBase(BaseModel):
    """支援記録ベーススキーマ"""
    office_id: int = Field(..., description="事業所ID")
    supporter_id: int = Field(..., description="支援者ID")
    client_id: int = Field(..., description="利用者ID")
    support_date: date = Field(..., description="支援日")
    start_time: time = Field(..., description="支援開始時刻")
    end_time: time = Field(..., description="支援終了時刻")
    start_location: str = Field(..., min_length=1, max_length=100, description="支援開始場所")
    end_location: str = Field(..., min_length=1, max_length=100, description="支援終了場所")
    destination: str = Field(..., min_length=1, max_length=100, description="行き先")
    support_content: Optional[str] = Field(None, description="支援内容")


class SupportRecordCreate(SupportRecordBase):
    """支援記録作成スキーマ"""
    pass


class SupportRecordUpdate(BaseModel):
    """支援記録更新スキーマ"""
    office_id: Optional[int] = Field(None, description="事業所ID")
    supporter_id: Optional[int] = Field(None, description="支援者ID")
    client_id: Optional[int] = Field(None, description="利用者ID")
    support_date: Optional[date] = Field(None, description="支援日")
    start_time: Optional[time] = Field(None, description="支援開始時刻")
    end_time: Optional[time] = Field(None, description="支援終了時刻")
    start_location: Optional[str] = Field(None, min_length=1, max_length=100, description="支援開始場所")
    end_location: Optional[str] = Field(None, min_length=1, max_length=100, description="支援終了場所")
    destination: Optional[str] = Field(None, min_length=1, max_length=100, description="行き先")
    support_content: Optional[str] = Field(None, description="支援内容")


class SupportRecordResponse(SupportRecordBase):
    """支援記録レスポンススキーマ"""
    id: int = Field(..., description="支援記録ID")
    support_duration_minutes: int = Field(..., description="支援時間（分）")
    office_name: Optional[str] = Field(None, description="事業所名")
    supporter_name: Optional[str] = Field(None, description="支援者氏名")
    client_name: Optional[str] = Field(None, description="利用者氏名")
    client_municipality: Optional[str] = Field(None, description="利用者居住市区町村")
    created_at: datetime = Field(..., description="作成日時")
    updated_at: datetime = Field(..., description="更新日時")

    model_config = {"from_attributes": True}


class SupportRecordListResponse(BaseModel):
    """支援記録一覧レスポンススキーマ"""
    items: list[SupportRecordResponse] = Field(..., description="支援記録リスト")
    total: int = Field(..., description="総件数")
