import uuid
from sqlalchemy import Column, DateTime, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Document(Base):
    __tablename__ = 'documents'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String, nullable=False)
    name = Column(String, nullable=False)
    content = Column(String, nullable=False)
    filename = Column(String, nullable=True)
    file_url = Column(String, nullable=True)
    status = Column(String, nullable=True)
    uploaded_by = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False,default=datetime.now,onupdate=datetime.now)
    updated_at = Column(DateTime,nullable=False,default=datetime.now,onupdate=datetime.now)

    def __repr__(self):
        return f"<Document(id={self.id}, tenant_id={self.tenant_id}, name={self.name})>"
    