from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AlertaEvasao, Frequencia, Membro, Turma, Visitante
from ..schemas import (
    AlertaResponse,
    AlertaUpdate,
    ChamadaLoteCreate,
    ChamadaLoteResponse,
    FrequenciaResponse,
    MembroCreate,
    MembroResponse,
    TurmaCreate,
    TurmaResponse,
    VisitanteCreate,
    VisitanteResponse,
)

router = APIRouter(prefix="/api/v1", tags=["EBD"])


def _calcular_faltas_consecutivas(db: Session, membro_id: int) -> int:
    historico = (
        db.query(Frequencia)
        .filter(Frequencia.membro_id == membro_id)
        .order_by(Frequencia.data_aula.desc(), Frequencia.id.desc())
        .all()
    )
    faltas = 0
    for item in historico:
        if not item.presente:
            faltas += 1
        else:
            break
    return faltas


def _sincronizar_alerta_evasao(db: Session, membro: Membro) -> int | None:
    faltas_seq = _calcular_faltas_consecutivas(db, membro.id)
    if faltas_seq < 3:
        return None

    alerta = (
        db.query(AlertaEvasao)
        .filter(
            AlertaEvasao.membro_id == membro.id,
            AlertaEvasao.status.in_(["aberto", "em_acompanhamento"]),
        )
        .order_by(AlertaEvasao.id.desc())
        .first()
    )

    if alerta:
        alerta.faltas_consecutivas = faltas_seq
        alerta.status = "aberto"
        alerta.atualizado_em = datetime.now(timezone.utc)
        return alerta.id

    novo_alerta = AlertaEvasao(
        membro_id=membro.id,
        turma_id=membro.turma_id,
        faltas_consecutivas=faltas_seq,
        status="aberto",
    )
    db.add(novo_alerta)
    db.flush()
    return novo_alerta.id


# --- Turmas ---
@router.post("/turmas", response_model=TurmaResponse, status_code=status.HTTP_201_CREATED)
def criar_turma(payload: TurmaCreate, db: Session = Depends(get_db)):
    existente = db.query(Turma).filter(Turma.nome == payload.nome).first()
    if existente:
        raise HTTPException(status_code=409, detail="Já existe uma turma com esse nome.")
    turma = Turma(**payload.model_dump())
    db.add(turma)
    db.commit()
    db.refresh(turma)
    return turma


@router.get("/turmas", response_model=list[TurmaResponse])
def listar_turmas(apenas_ativas: bool = Query(default=False), db: Session = Depends(get_db)):
    query = db.query(Turma)
    if apenas_ativas:
        query = query.filter(Turma.ativa.is_(True))
    return query.order_by(Turma.id.asc()).all()


# --- Membros ---
@router.post("/membros", response_model=MembroResponse, status_code=status.HTTP_201_CREATED)
def criar_membro(payload: MembroCreate, db: Session = Depends(get_db)):
    turma = db.query(Turma).filter(Turma.id == payload.turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    membro = Membro(**payload.model_dump())
    db.add(membro)
    db.commit()
    db.refresh(membro)
    return membro


@router.get("/turmas/{turma_id}/membros", response_model=list[MembroResponse])
def listar_membros_turma(turma_id: int, apenas_ativos: bool = Query(default=True), db: Session = Depends(get_db)):
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    query = db.query(Membro).filter(Membro.turma_id == turma_id)
    if apenas_ativos:
        query = query.filter(Membro.ativo.is_(True))
    return query.order_by(Membro.nome.asc()).all()


# --- Visitantes ---
@router.post("/visitantes", response_model=VisitanteResponse, status_code=status.HTTP_201_CREATED)
def registrar_visitante(payload: VisitanteCreate, db: Session = Depends(get_db)):
    turma = db.query(Turma).filter(Turma.id == payload.turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    visitante = Visitante(**payload.model_dump())
    db.add(visitante)
    db.commit()
    db.refresh(visitante)
    return visitante


@router.get("/visitantes", response_model=list[VisitanteResponse])
def listar_visitantes(turma_id: int | None = Query(default=None), db: Session = Depends(get_db)):
    query = db.query(Visitante)
    if turma_id is not None:
        query = query.filter(Visitante.turma_id == turma_id)
    return query.order_by(Visitante.data_visita.desc(), Visitante.id.desc()).all()


# --- Frequência em Lote ---
@router.post("/frequencias/lote", response_model=ChamadaLoteResponse, status_code=status.HTTP_201_CREATED)
def registrar_chamada_lote(payload: ChamadaLoteCreate, db: Session = Depends(get_db)):
    turma = db.query(Turma).filter(Turma.id == payload.turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")

    membros_turma = {
        m.id: m
        for m in db.query(Membro).filter(Membro.turma_id == payload.turma_id).all()
    }

    alertas_ids: list[int] = []
    processados = 0

    for item in payload.registros:
        membro = membros_turma.get(item.membro_id)
        if not membro:
            raise HTTPException(
                status_code=400,
                detail=f"Membro {item.membro_id} não pertence à turma {payload.turma_id}.",
            )

        registro = (
            db.query(Frequencia)
            .filter(
                Frequencia.membro_id == item.membro_id,
                Frequencia.data_aula == payload.data_aula,
            )
            .first()
        )
        if registro:
            registro.presente = item.presente
            registro.turma_id = payload.turma_id
        else:
            registro = Frequencia(
                turma_id=payload.turma_id,
                membro_id=item.membro_id,
                data_aula=payload.data_aula,
                presente=item.presente,
            )
            db.add(registro)

        db.flush()
        processados += 1

        if not item.presente:
            alerta_id = _sincronizar_alerta_evasao(db, membro)
            if alerta_id is not None and alerta_id not in alertas_ids:
                alertas_ids.append(alerta_id)

    db.commit()
    return ChamadaLoteResponse(
        turma_id=payload.turma_id,
        data_aula=payload.data_aula,
        processados=processados,
        alertas_abertos_ou_atualizados=alertas_ids,
    )


@router.get("/frequencias", response_model=list[FrequenciaResponse])
def listar_frequencias(
    turma_id: int | None = Query(default=None),
    membro_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Frequencia)
    if turma_id is not None:
        query = query.filter(Frequencia.turma_id == turma_id)
    if membro_id is not None:
        query = query.filter(Frequencia.membro_id == membro_id)
    return query.order_by(Frequencia.data_aula.desc(), Frequencia.id.desc()).all()


# --- Alertas de Evasão ---
@router.get("/alertas", response_model=list[AlertaResponse])
def listar_alertas(
    status_filtro: str | None = Query(default=None, alias="status"),
    turma_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(AlertaEvasao)
    if status_filtro:
        query = query.filter(AlertaEvasao.status == status_filtro)
    if turma_id is not None:
        query = query.filter(AlertaEvasao.turma_id == turma_id)
    return query.order_by(AlertaEvasao.atualizado_em.desc(), AlertaEvasao.id.desc()).all()


@router.patch("/alertas/{alerta_id}", response_model=AlertaResponse)
def atualizar_alerta(alerta_id: int, payload: AlertaUpdate, db: Session = Depends(get_db)):
    alerta = db.query(AlertaEvasao).filter(AlertaEvasao.id == alerta_id).first()
    if not alerta:
        raise HTTPException(status_code=404, detail="Alerta não encontrado.")

    alerta.status = payload.status
    if payload.observacao_pastoral is not None:
        alerta.observacao_pastoral = payload.observacao_pastoral
    alerta.atualizado_em = datetime.now(timezone.utc)

    db.commit()
    db.refresh(alerta)
    return alerta