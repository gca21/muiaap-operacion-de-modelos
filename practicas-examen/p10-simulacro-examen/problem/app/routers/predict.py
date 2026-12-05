"""POST /predict: riesgo de retraso de un envio (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from envios.inference import predecir
from envios.schemas import EnvioEntrada, PrediccionSalida

# C3a: todas las rutas de este router exigen la API key.
router = APIRouter(tags=["prediccion"], dependencies=[Depends(verificar_api_key)])


# C3b: POST /predict
#   - cuerpo EnvioEntrada, respuesta PrediccionSalida, modelo con ModeloDep;
#   - documenta en `responses` los codigos 401 y 503.
@router.post("/predict", responses={401: {"detail": "Wrong API Key"}, 503: {"detail": "Modelo no disponible"}})
def predict(data: EnvioEntrada, modelo: ModeloDep) -> PrediccionSalida:
    return predecir(data, modelo)