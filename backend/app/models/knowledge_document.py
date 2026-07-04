import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.config import get_settings
from app.db.base import Base
from app.models.enums import DocType
from app.models.mixins import TimestampMixin, UUIDPKMixin

settings = get_settings()


class KnowledgeDocument(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "knowledge_documents"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    seed_key: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)

    doc_type: Mapped[DocType] = mapped_column(Enum(DocType, name="doc_type"))
    title: Mapped[str] = mapped_column(String(500))
    content: Mapped[str] = mapped_column(Text)
    doc_metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    embedding: Mapped[list[float] | None] = mapped_column(
        Vector(settings.openai_embedding_dim), nullable=True
    )
