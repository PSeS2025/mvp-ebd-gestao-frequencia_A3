from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator


class VisitanteCreate(BaseModel):
    turma_id: int = Field(..., gt=0)
    nome: str = Field(..., min_length=2, max_length=120)
    data_visita: date = Field(default_factory=date.today)
    observacao_curta: str | None = Field(default=None, max_length=200)

    @field_validator("nome", "observacao_curta", mode="before")
    @classmethod
    def strip_strings(cls, v):
        if isinstance(v, str):
            cleaned = v.strip()
            return cleaned if cleaned else None
        return v


class VisitanteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    turma_id: int
    nome: str
    data_visita: date
    observacao_curta: str | None