from datetime import date
from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from ..database import Base


class Frequencia(Base):
    __tablename__ = "frequencias"
    __table_args__ = (
        UniqueConstraint("membro_id", "data_aula", name="uq_frequencia_membro_data"),
    )

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id"), nullable=False, index=True)
    membro_id = Column(Integer, ForeignKey("membros.id"), nullable=False, index=True)
    data_aula = Column(Date, default=date.today, nullable=False, index=True)
    presente = Column(Boolean, nullable=False)

    turma = relationship("Turma", back_populates="frequencias")
    membro = relationship("Membro", back_populates="frequencias")