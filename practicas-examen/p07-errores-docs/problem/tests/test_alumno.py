"""Tests escritos por ti (TODO 4). Este es el unico fichero de tests que debes editar.

Tienes ejemplos de todo lo que necesitas en tests/test_errores.py y
tests/test_api.py.
"""
from fastapi.testclient import TestClient

import app.dependencies as dependencias
from app.main import app
from conftest import ModeloFalso
from reservas.model.artefacto import Artefacto, Manifiesto
from reservas.schemas import EJEMPLO_RESERVA

cliente = TestClient(app)

def lanza_error():
    raise FileNotFoundError

def test_alumno_503_si_falta_el_modelo(monkeypatch):
    # 4a: con monkeypatch.setattr, sustituye dependencias.cargar_modelo
    #   por una funcion que lance FileNotFoundError. Despues haz POST /predict
    #   con EJEMPLO_RESERVA y comprueba el codigo 503 y el detail.
    monkeypatch.setattr(dependencias, "cargar_modelo", lanza_error)
    response = cliente.post("/predict", data=EJEMPLO_RESERVA)
    assert response.status_code == 503


def test_alumno_el_ejemplo_de_docs_funciona():
    # 4b: comprueba que el ejemplo que ve el usuario en /docs es valido.
    #   Sustituye la dependencia obtener_artefacto con app.dependency_overrides
    #   por un Artefacto con ModeloFalso(0.1) y un Manifiesto cualquiera, haz
    #   POST /predict con EJEMPLO_RESERVA y comprueba 200 y riesgo "bajo".
    #   Limpia los overrides al terminar (try/finally), aunque el test falle.
    artefacto = Artefacto(
        modelo=ModeloFalso(0.1),
        manifiesto=Manifiesto(
            version_modelo="test",
            fecha_entrenamiento="2026-01-01T00:00:00Z",
            variables=[],
            metricas={},
            version_sklearn="-",
        ),
    )
    app.dependency_overrides[dependencias.obtener_artefacto] = lambda: artefacto
    try:
        response = cliente.post("/predict", json=EJEMPLO_RESERVA)
        assert response.status_code == 200
        assert response.json()["riesgo"] == "bajo"
    finally:
        app.dependency_overrides.clear()
