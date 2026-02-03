"""事業所スキーマ"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class OfficeBase(BaseModel):
    """事業所ベーススキーマ"""
    name: str = Field(..., min_length=1, max_length=100, description="事業所名")


class OfficeCreate(OfficeBase):
    """事業所作成スキーマ"""
    pass


class OfficeUpdate(BaseModel):
    """事業所更新スキーマ"""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="事業所名")


class OfficeResponse(OfficeBase):
    """事業所レスポンススキーマ"""
    id: int = Field(..., description="事業所ID")
    created_at: datetime = Field(..., description="作成日時")
    updated_at: datetime = Field(..., description="更新日時")

    model_config = {"from_attributes": True}
