from pydantic import BaseModel, ConfigDict, Field, field_validator


class TurmaCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    faixa_etaria: str | None = Field(default=None, max_length=60)
    ativa: bool = True

    @field_validator("nome", "faixa_etaria", mode="before")
    @classmethod
    def strip_strings(cls, v):
        if isinstance(v, str):
            cleaned = v.strip()
            return cleaned if cleaned else None
        return v


class TurmaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    faixa_etaria: str | None
    ativa: bool