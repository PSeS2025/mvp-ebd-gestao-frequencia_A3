from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from ..database import Base


class Membro(Base):
    __tablename__ = "membros"

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False, index=True)
    nome = Column(String(120), nullable=False)
    contato_opcional = Column(String(60), nullable=True)
    ativo = Column(Boolean, default=True, nullable=False)

    turma = relationship("Turma", back_populates="membros")
    frequencias = relationship("Frequencia", back_populates="membro", cascade="all, delete-orphan")
    alertas = relationship("AlertaEvasao", back_populates="membro", cascade="all, delete-orphan")