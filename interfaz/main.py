"""Interfaz web inclusiva Kerna para el Asistente de Inventario de Almacenes de Barrio."""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000").rstrip("/")
INDEX_HTML = Path(__file__).parent / "index.html"

app = FastAPI(title="Kerna - Interfaz Inclusiva de Inventario", version="0.2.0")


def _llamar_api(ruta: str, metodo: str = "GET", cuerpo: dict | None = None):
    data = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    peticion = urllib.request.Request(
        f"{API_URL}{ruta}",
        data=data,
        headers=headers,
        method=metodo,
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as respuesta:
            return JSONResponse(
                json.loads(respuesta.read().decode("utf-8")),
                status_code=respuesta.status,
            )
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read().decode("utf-8")), status_code=e.code)
    except OSError:
        return JSONResponse(
            {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."},
            status_code=502,
        )


@app.get("/", response_class=HTMLResponse)
def inicio():
    return INDEX_HTML.read_text(encoding="utf-8")


@app.get("/salud")
def salud():
    return {"estado": "ok", "servicio": "interfaz-inventario", "api": API_URL}


@app.post("/api/consultar")
async def api_consultar(request: Request):
    cuerpo = await request.json()
    return _llamar_api("/consultas", metodo="POST", cuerpo=cuerpo)


@app.post("/api/entrada")
async def api_entrada(request: Request):
    cuerpo = await request.json()
    return _llamar_api("/inventario/entrada", metodo="POST", cuerpo=cuerpo)


@app.post("/api/confirmar")
async def api_confirmar(request: Request):
    cuerpo = await request.json()
    return _llamar_api("/inventario/confirmar", metodo="POST", cuerpo=cuerpo)


@app.get("/api/alertas")
def api_alertas():
    return _llamar_api("/inventario/alertas", metodo="GET")


@app.post("/api/orden")
async def api_orden(request: Request):
    cuerpo = await request.json()
    return _llamar_api("/ordenes/generar", metodo="POST", cuerpo=cuerpo)


# Rutas de compatibilidad directa por GET
@app.get("/preguntar")
def preguntar(texto: str):
    return _llamar_api("/consultas", metodo="POST", cuerpo={"pregunta": texto})


@app.get("/alertas")
def alertas():
    return _llamar_api("/inventario/alertas", metodo="GET")


@app.get("/orden")
def orden():
    return _llamar_api(
        "/ordenes/generar",
        metodo="POST",
        cuerpo={
            "almacen": "Almacén La Esquina",
            "proveedor": "Distribuidora Central",
        },
    )
