"""Punto de entrada de la API (TU).

Arranque, desde la raiz del proyecto:  uv run uvicorn app.main:app --reload
Documentacion interactiva:            http://localhost:8000/docs
"""
from fastapi import FastAPI, APIRouter, Depends

from app.routers import health, predict
from src.reservas.predict import predecir
from src.reservas.schemas import PrediccionSalida, ReservaEntrada
from src.reservas.model.artefacto import cargar_artefacto, Artefacto
from typing import Annotated
from app.dependencies import ArtefactoDep

app = FastAPI(
    title="API de riesgo de cancelacion",
    description="Predice el riesgo de que se cancele una reserva de hotel (datos sinteticos).",
    version="0.6.0",
)

# 1: registra en `app` los routers de health y predict (investiga
#   app.include_router). Sin esto las rutas existen en su fichero pero la API
#   no las expone: responderian 404.
#   Comprobacion: tests/test_api.py::test_health (junto con el TODO 2)
health_router = APIRouter()
predict_router = APIRouter()

@health_router.get("/health", tags=["health"])
def get_health():
    return {'status': 'ok'}

@predict_router.post("/predict", tags=["prediccion"])
def predict(values: ReservaEntrada, artefacto: ArtefactoDep) -> PrediccionSalida:
    return predecir(values, artefacto)

app.include_router(health_router)
app.include_router(predict_router)