from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


def criar_client_teste():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_tres_faltas_consecutivas_gera_e_atualiza_alerta():
    client = criar_client_teste()

    res_turma = client.post(
        "/api/v1/turmas",
        json={"nome": "Discipulado", "faixa_etaria": "Adultos", "ativa": True},
    )
    assert res_turma.status_code == 201
    turma_id = res_turma.json()["id"]

    res_membro = client.post(
        "/api/v1/membros",
        json={"turma_id": turma_id, "nome": "Ana Paula", "ativo": True},
    )
    assert res_membro.status_code == 201
    membro_id = res_membro.json()["id"]

    base_data = date(2026, 11, 1)
    for i in range(3):
        resp = client.post(
            "/api/v1/frequencias/lote",
            json={
                "turma_id": turma_id,
                "data_aula": str(base_data + timedelta(days=7 * i)),
                "registros": [{"membro_id": membro_id, "presente": False}],
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        if i < 2:
            assert data["alertas_abertos_ou_atualizados"] == []
        else:
            assert len(data["alertas_abertos_ou_atualizados"]) == 1

    alertas = client.get("/api/v1/alertas", params={"status": "aberto"}).json()
    assert len(alertas) == 1
    alerta_id = alertas[0]["id"]
    assert alertas[0]["faltas_consecutivas"] == 3
    assert alertas[0]["membro_id"] == membro_id

    patch = client.patch(
        f"/api/v1/alertas/{alerta_id}",
        json={
            "status": "resolvido",
            "observacao_pastoral": "Retornou ao culto e foi acolhido.",
        },
    )
    assert patch.status_code == 200
    assert patch.json()["status"] == "resolvido"


def test_registro_visitante_e_presenca_nao_dispara_alerta():
    client = criar_client_teste()

    turma_id = client.post(
        "/api/v1/turmas",
        json={"nome": "Casais", "faixa_etaria": "Adultos", "ativa": True},
    ).json()["id"]

    membro_id = client.post(
        "/api/v1/membros",
        json={"turma_id": turma_id, "nome": "Carlos Silva", "ativo": True},
    ).json()["id"]

    res_vis = client.post(
        "/api/v1/visitantes",
        json={
            "turma_id": turma_id,
            "nome": "Mariana Costa",
            "data_visita": "2026-12-06",
            "observacao_curta": "Primeira visita",
        },
    )
    assert res_vis.status_code == 201

    resp = client.post(
        "/api/v1/frequencias/lote",
        json={
            "turma_id": turma_id,
            "data_aula": "2026-12-06",
            "registros": [{"membro_id": membro_id, "presente": True}],
        },
    )
    assert resp.status_code == 201
    assert resp.json()["alertas_abertos_ou_atualizados"] == []