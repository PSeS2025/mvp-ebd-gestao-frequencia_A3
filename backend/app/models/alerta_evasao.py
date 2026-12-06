from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from ..database import Base


class AlertaEvasao(Base):
    __tablename__ = "alertas_evasao"

    id = Column(Integer, primary_key=True, index=True)
    membro_id = Column(Integer, ForeignKey("membros.id"), nullable=False, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False, index=True)
    faltas_consecutivas = Column(Integer, default=3, nullable=False)
    status = Column(String(30), default="aberto", nullable=False)  # aberto | em_acompanhamento | resolvido
    observacao_pastoral = Column(Text, nullable=True)
    atualizado_em = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    membro = relationship("Membro", back_populates="alertas")
    turma = relationship("Turma", back_populates="alertas")