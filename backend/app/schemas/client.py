"""利用者スキーマ"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ClientBase(BaseModel):
    """利用者ベーススキーマ"""
    name: str = Field(..., min_length=1, max_length=50, description="利用者氏名")
    municipality: str = Field(..., min_length=1, max_length=50, description="居住市区町村名")


class ClientCreate(ClientBase):
    """利用者作成スキーマ"""
    pass


class ClientUpdate(BaseModel):
    """利用者更新スキーマ"""
    name: Optional[str] = Field(None, min_length=1, max_length=50, description="利用者氏名")
    municipality: Optional[str] = Field(None, min_length=1, max_length=50, description="居住市区町村名")


class ClientResponse(ClientBase):
    """利用者レスポンススキーマ"""
    id: int = Field(..., description="利用者ID")
    created_at: datetime = Field(..., description="作成日時")
    updated_at: datetime = Field(..., description="更新日時")

    model_config = {"from_attributes": True}
