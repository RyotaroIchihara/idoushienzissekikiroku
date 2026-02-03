"""支援者モデル"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Supporter(Base):
    """支援者テーブル"""
    __tablename__ = "supporters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, comment="支援者氏名")
    office_id = Column(Integer, ForeignKey("offices.id"), nullable=False, comment="所属事業所ID")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # リレーション
    office = relationship("Office", back_populates="supporters")
    support_records = relationship("SupportRecord", back_populates="supporter")
