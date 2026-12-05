"""Autenticacion con la cabecera X-API-Key (C2)."""
import secrets
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Header, HTTPException

from app.config import obtener_api_key

MENSAJE_NO_AUTORIZADO = "API key incorrecta o ausente"

load_dotenv()

def verificar_api_key(x_api_key: Annotated[str | None, Header()] = None) -> None:
    """401 si no hay clave configurada, si falta la cabecera o si no coincide."""
    # C2: 401 con detail=MENSAJE_NO_AUTORIZADO en los tres casos.
    #   Compara de forma segura.
    if x_api_key is None:
        raise HTTPException(status_code=401, detail=MENSAJE_NO_AUTORIZADO)
    expected = obtener_api_key()
    if expected is None:
        raise HTTPException(status_code=401, detail=MENSAJE_NO_AUTORIZADO)
    if not secrets.compare_digest(x_api_key.encode("utf8"), expected.encode("utf8")):
        raise HTTPException(status_code=401, detail=MENSAJE_NO_AUTORIZADO)