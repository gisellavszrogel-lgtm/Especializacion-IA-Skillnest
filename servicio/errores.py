"""Manejadores uniformes de errores HTTP, validacion y fallos internos."""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("servicio")

CODIGOS = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}


def error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    """Construye una respuesta de error con formato JSON uniforme."""
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def error_http(request, exc: StarletteHTTPException) -> JSONResponse:
    """Formatea errores HTTP como 404 y 405 con codigo y mensaje."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def entrada_invalida(request, exc: RequestValidationError) -> JSONResponse:
    """Formatea errores de validacion 422 sin exponer los datos crudos enviados."""
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": e["msg"],
            }
        )
    return error(
        422,
        "entrada_invalida",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_interno(request, exc: Exception) -> JSONResponse:
    """Registra el fallo interno en el servidor y devuelve un mensaje generico al cliente."""
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app) -> None:
    """Registra los manejadores de excepciones sobre la aplicacion FastAPI."""
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(Exception, error_interno)
