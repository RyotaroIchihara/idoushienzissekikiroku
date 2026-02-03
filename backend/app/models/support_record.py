"""支援記録モデル"""
from sqlalchemy import Column, Integer, String, Date, Time, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class SupportRecord(Base):
    """支援記録テーブル"""
    __tablename__ = "support_records"

    id = Column(Integer, primary_key=True, index=True)
    office_id = Column(Integer, ForeignKey("offices.id"), nullable=False, comment="事業所ID")
    supporter_id = Column(Integer, ForeignKey("supporters.id"), nullable=False, comment="支援者ID")
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False, comment="利用者ID")
    support_date = Column(Date, nullable=False, index=True, comment="支援日")
    start_time = Column(Time, nullable=False, comment="支援開始時刻")
    end_time = Column(Time, nullable=False, comment="支援終了時刻")
    start_location = Column(String(100), nullable=False, comment="支援開始場所")
    end_location = Column(String(100), nullable=False, comment="支援終了場所")
    destination = Column(String(100), nullable=False, comment="行き先")
    support_content = Column(Text, nullable=True, comment="支援内容")
    support_duration_minutes = Column(Integer, nullable=False, comment="支援時間（分）")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # リレーション
    office = relationship("Office", back_populates="support_records")
    supporter = relationship("Supporter", back_populates="support_records")
    client = relationship("Client", back_populates="support_records")
