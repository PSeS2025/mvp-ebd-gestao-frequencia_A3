from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

StatusAlerta = Literal["aberto", "em_acompanhamento", "resolvido"]


class AlertaUpdate(BaseModel):
    status: StatusAlerta
    observacao_pastoral: str | None = Field(default=None, max_length=1000)

    @field_validator("observacao_pastoral", mode="before")
    @classmethod
    def strip_obs(cls, v):
        if isinstance(v, str):
            cleaned = v.strip()
            return cleaned if cleaned else None
        return v


class AlertaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    membro_id: int
    turma_id: int
    faltas_consecutivas: int
    status: str
    observacao_pastoral: str | None
    atualizado_em: datetime