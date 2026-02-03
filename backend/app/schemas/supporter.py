"""支援者スキーマ"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class SupporterBase(BaseModel):
    """支援者ベーススキーマ"""
    name: str = Field(..., min_length=1, max_length=50, description="支援者氏名")
    office_id: int = Field(..., description="所属事業所ID")


class SupporterCreate(SupporterBase):
    """支援者作成スキーマ"""
    pass


class SupporterUpdate(BaseModel):
    """支援者更新スキーマ"""
    name: Optional[str] = Field(None, min_length=1, max_length=50, description="支援者氏名")
    office_id: Optional[int] = Field(None, description="所属事業所ID")


class SupporterResponse(SupporterBase):
    """支援者レスポンススキーマ"""
    id: int = Field(..., description="支援者ID")
    office_name: Optional[str] = Field(None, description="事業所名")
    created_at: datetime = Field(..., description="作成日時")
    updated_at: datetime = Field(..., description="更新日時")

    model_config = {"from_attributes": True}
