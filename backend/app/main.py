from fastapi import FastAPI

from . import models  # noqa: F401
from .database import Base, engine
from .routes import ebd_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="MVP EBD — Gestão de Frequência")
app.include_router(ebd_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}