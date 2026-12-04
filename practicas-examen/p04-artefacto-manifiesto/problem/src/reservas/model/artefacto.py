"""Artefacto del modelo: una carpeta con model.joblib + manifest.json (TU).

El manifiesto describe el modelo (version, variables, metricas, version de
sklearn) para poder comprobar, ANTES de predecir, que el artefacto corresponde
con el codigo que lo va a usar.

    models/cancelacion/
      model.joblib
      manifest.json
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Annotated

import joblib
import sklearn
import json
from pydantic import BaseModel, Field

from reservas.config import RUTA_ARTEFACTO, VERSION_MODELO
from reservas.data.features import VARIABLES

NOMBRE_MODELO = "model.joblib"
NOMBRE_MANIFIESTO = "manifest.json"


class ArtefactoIncompatible(ValueError):
    """El artefacto existe pero no corresponde con el codigo actual (HECHO)."""


class Manifiesto(BaseModel):
    """Contenido de manifest.json."""

    # 1: los 5 campos del manifiesto (ver tabla del enunciado) con su tipo:
    #   version_modelo, fecha_entrenamiento (datetime), variables (lista de str),
    #   metricas (diccionario de str a float) y version_sklearn.
    #   Pydantic convertira la fecha ISO del JSON en datetime al leerlo.
    #   Comprobacion: tests/test_artefacto.py::test_manifiesto_*
    version_modelo: str = Field(min_length=1)
    fecha_entrenamiento: datetime = Field()
    variables: list[Annotated[str, Field(min_length=1)]]
    metricas: dict[str, float] = Field()
    version_sklearn: str = Field(min_length=1)


@dataclass(frozen=True)
class Artefacto:
    """Modelo cargado junto con su manifiesto (HECHO)."""

    modelo: Any
    manifiesto: Manifiesto


def guardar_artefacto(
    modelo, metricas: dict, carpeta: Path = RUTA_ARTEFACTO, version: str = VERSION_MODELO
) -> Path:
    """Guarda model.joblib y manifest.json en `carpeta` y devuelve la carpeta."""
    # 2: crea la carpeta (con sus padres), guarda el modelo con joblib y
    #   escribe el manifiesto. La fecha es datetime.now(timezone.utc), las
    #   variables son VARIABLES y la version de sklearn es sklearn.__version__.
    #   Construye un Manifiesto y escribelo con model_dump_json(indent=2):
    #   asi el fichero siempre cumple el contrato.
    #   Comprobacion: tests/test_artefacto.py::test_guardar_* y test_contenido_del_manifiesto
    carpeta.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, carpeta / NOMBRE_MODELO)
    manifest = Manifiesto(
        version_modelo=version,
        fecha_entrenamiento=datetime.now(timezone.utc),
        variables=VARIABLES,
        metricas=metricas,
        version_sklearn=sklearn.__version__
    )
    manifest_json = manifest.model_dump_json(indent=2)
    try:
        with open(carpeta / NOMBRE_MANIFIESTO, "w") as file:
            file.write(manifest_json)
    except Exception as e:
        raise e
    return carpeta


def leer_manifiesto(carpeta: Path = RUTA_ARTEFACTO) -> Manifiesto:
    """Lee y valida manifest.json."""
    # 3: si el fichero no existe, FileNotFoundError con un mensaje que diga
    #   como generarlo ("uv run entrenar"). Si existe, validalo con
    #   Manifiesto.model_validate_json (un manifiesto incompleto debe fallar
    #   con ValidationError, no mas tarde con un KeyError).
    #   Comprobacion: tests/test_artefacto.py::test_leer_manifiesto_*

    path = carpeta / NOMBRE_MANIFIESTO
    if not path.exists():
        raise FileNotFoundError(f"El manifiesto no existe, para generarlo usa: 'uv run entrenar'")

    try:
        with open(carpeta / NOMBRE_MANIFIESTO, 'r') as file:
            manifest_dict = json.load(file)
            manifest = Manifiesto.model_validate(manifest_dict)
            return manifest
    except Exception as e:
        raise e


def cargar_artefacto(carpeta: Path = RUTA_ARTEFACTO) -> Artefacto:
    """Lee el manifiesto, comprueba que es compatible y carga el modelo."""
    # TODO 4: en este orden:
    #   1) lee el manifiesto;
    #   2) si sus variables no son exactamente VARIABLES (mismo orden), lanza
    #      ArtefactoIncompatible explicando la diferencia;
    #   3) si falta model.joblib, FileNotFoundError ("uv run entrenar");
    #   4) devuelve Artefacto(modelo=..., manifiesto=...).
    #   Comprobacion: tests/test_artefacto.py::test_ida_y_vuelta_* y test_cargar_*
    manifest: Manifiesto = leer_manifiesto(carpeta)
    if manifest.variables != VARIABLES:
        raise ArtefactoIncompatible(f"Las variables recibidas ({manifest.variables}) son diferentes de las esperadas: ({VARIABLES})")

    model_path = carpeta / NOMBRE_MODELO
    if not model_path.exists():
        raise FileNotFoundError(f"El modelo no existe, para generarlo usa: 'uv run entrenar'")

    model = joblib.load(model_path)
    return Artefacto(modelo=model, manifiesto=manifest)

if __name__ == "__main__":
    carpeta = Path(__file__).parent / "hola"
    modelo = None
    metricas = {"f2": 5.2}
    carpeta.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, NOMBRE_MODELO)
    manifest = Manifiesto(
        version_modelo=VERSION_MODELO,
        fecha_entrenamiento=datetime.now(timezone.utc),
        variables=VARIABLES,
        metricas=metricas,
        version_sklearn=VERSION_MODELO
    )
    manifest_json = manifest.model_dump_json(indent=2)
    try:
        with open(carpeta / NOMBRE_MANIFIESTO, "w") as file:
            file.write(manifest_json)
    except Exception as e:
        raise e