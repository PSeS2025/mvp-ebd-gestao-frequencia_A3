from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship

from ..database import Base


class Turma(Base):
    __tablename__ = "turmas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)
    faixa_etaria = Column(String(60), nullable=True)
    ativa = Column(Boolean, default=True, nullable=False)

    membros = relationship("Membro", back_populates="turma", cascade="all, delete-orphan")
    visitantes = relationship("Visitante", back_populates="turma", cascade="all, delete-orphan")
    frequencias = relationship("Frequencia", back_populates="turma", cascade="all, delete-orphan")
    alertas = relationship("AlertaEvasao", back_populates="turma", cascade="all, delete-orphan")