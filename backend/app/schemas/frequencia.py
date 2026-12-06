from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class PresencaItem(BaseModel):
    membro_id: int = Field(..., gt=0)
    presente: bool


class ChamadaLoteCreate(BaseModel):
    turma_id: int = Field(..., gt=0)
    data_aula: date = Field(default_factory=date.today)
    registros: list[PresencaItem] = Field(..., min_length=1)


class FrequenciaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    turma_id: int
    membro_id: int
    data_aula: date
    presente: bool


class ChamadaLoteResponse(BaseModel):
    turma_id: int
    data_aula: date
    processados: int
    alertas_abertos_ou_atualizados: list[int]