"""Inferencia: de un EnvioEntrada validado a un PrediccionSalida validado (B4)."""
from envios.data.features import preparar_fila
from envios.model.cargador import ModeloCargado, cargar_modelo
from envios.schemas import EnvioEntrada, PrediccionSalida

UMBRAL_RIESGO = 0.35
UMBRAL_RETRASO = 0.65


def clasificar_nivel(probabilidad: float) -> str:
    """Devuelve "a_tiempo" si p < 0.35, "riesgo" si p < 0.65 y "retraso_probable" en el resto."""
    # B4a
    if probabilidad < UMBRAL_RIESGO:
        return "a_tiempo"
    if probabilidad < UMBRAL_RETRASO:
        return "riesgo"
    return "retraso_probable"


def predecir(entrada: EnvioEntrada, modelo: ModeloCargado | None = None) -> PrediccionSalida:
    """Probabilidad de retraso y nivel. Si no se pasa `modelo`, se carga el de disco."""
    # B4b: usa preparar_fila(...) con los datos de la entrada y la
    #   probabilidad de la clase 1 (retraso). Redondea a 4 decimales.
    if not modelo:
        modelo = cargar_modelo()

    estimator = modelo.modelo
    row = preparar_fila(entrada.model_dump())
    proba = round(estimator.predict_proba(row)[0][1], 4)
    return PrediccionSalida(
        probabilidad_retraso=proba,
        nivel=clasificar_nivel(proba),
        version_modelo=modelo.version
    )
