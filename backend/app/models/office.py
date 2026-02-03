"""事業所モデル"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Office(Base):
    """事業所テーブル"""
    __tablename__ = "offices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, comment="事業所名")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # リレーション
    supporters = relationship("Supporter", back_populates="office")
    support_records = relationship("SupportRecord", back_populates="office")
