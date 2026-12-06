from pydantic import BaseModel, ConfigDict, Field, field_validator


class MembroCreate(BaseModel):
    turma_id: int = Field(..., gt=0)
    nome: str = Field(..., min_length=2, max_length=120)
    contato_opcional: str | None = Field(default=None, max_length=60)
    ativo: bool = True

    @field_validator("nome", "contato_opcional", mode="before")
    @classmethod
    def strip_strings(cls, v):
        if isinstance(v, str):
            cleaned = v.strip()
            return cleaned if cleaned else None
        return v


class MembroResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    turma_id: int
    nome: str
    contato_opcional: str | None
    ativo: bool