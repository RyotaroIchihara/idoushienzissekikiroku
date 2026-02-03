"""Pydanticスキーマ"""
from app.schemas.office import OfficeCreate, OfficeUpdate, OfficeResponse
from app.schemas.supporter import SupporterCreate, SupporterUpdate, SupporterResponse
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse
from app.schemas.support_record import (
    SupportRecordCreate,
    SupportRecordUpdate,
    SupportRecordResponse,
    SupportRecordListResponse,
)

__all__ = [
    "OfficeCreate", "OfficeUpdate", "OfficeResponse",
    "SupporterCreate", "SupporterUpdate", "SupporterResponse",
    "ClientCreate", "ClientUpdate", "ClientResponse",
    "SupportRecordCreate", "SupportRecordUpdate", "SupportRecordResponse", "SupportRecordListResponse",
]
