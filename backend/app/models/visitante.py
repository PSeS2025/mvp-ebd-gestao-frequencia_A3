from datetime import date
from sqlalchemy import Column, Date, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from ..database import Base


class Visitante(Base):
    __tablename__ = "visitantes"

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False, index=True)
    nome = Column(String(120), nullable=False)
    data_visita = Column(Date, default=date.today, nullable=False)
    observacao_curta = Column(String(200), nullable=True)

    turma = relationship("Turma", back_populates="visitantes")