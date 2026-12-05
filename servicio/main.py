"""Aplicacion FastAPI del Asistente de Inventario Inteligente e Inclusivo."""

from typing import Annotated
from fastapi import FastAPI, HTTPException, Path
from servicio import errores, esquemas, logica

app = FastAPI(
    title="Asistente de Inventario Inteligente e Inclusivo",
    description=(
        "API de gestion de inventario para almacenes de barrio con mensajes claros "
        "y confirmacion asistida pensada para personas mayores."
    ),
    version="1.0.0",
)

errores.registrar(app)

RESPUESTAS_BASE = {
    500: {"model": esquemas.ErrorRespuesta, "description": "Error interno del servidor"},
}

RESPUESTAS_VALIDACION = {
    422: {"model": esquemas.ErrorValidacion, "description": "Datos de entrada invalidos"},
    500: {"model": esquemas.ErrorRespuesta, "description": "Error interno del servidor"},
}

RESPUESTAS_RECURSO = {
    404: {"model": esquemas.ErrorRespuesta, "description": "Recurso no encontrado"},
    422: {"model": esquemas.ErrorValidacion, "description": "Datos de entrada invalidos"},
    500: {"model": esquemas.ErrorRespuesta, "description": "Error interno del servidor"},
}


@app.get(
    "/salud",
    response_model=esquemas.SaludRespuesta,
    responses=RESPUESTAS_BASE,
    summary="Comprobacion de salud del servicio",
    tags=["sistema"],
)
def salud():
    """Verifica que el servicio de inventario esta activo."""
    return esquemas.SaludRespuesta(estado="ok", servicio="inventario-inclusivo-barrio")


@app.post(
    "/consultas",
    response_model=esquemas.ConsultaRespuesta,
    responses=RESPUESTAS_VALIDACION,
    summary="Consulta de stock en lenguaje natural",
    tags=["consultas"],
)
def consultar_inventario(datos: esquemas.ConsultaEntrada):
    """Responde con claridad si queda disponible un producto en el almacen."""
    respuesta, disponible = logica.consultar_stock_natural(datos.pregunta)
    return esquemas.ConsultaRespuesta(respuesta=respuesta, disponible=disponible)


@app.get(
    "/inventario/productos/{producto_id}",
    response_model=esquemas.ProductoDetalle,
    responses=RESPUESTAS_RECURSO,
    summary="Consultar detalle de un producto por codigo",
    tags=["inventario"],
)
def consultar_producto(
    producto_id: Annotated[
        str,
        Path(
            pattern=r"^PROD-\d{3}$",
            description="Codigo del producto con formato PROD-000",
            examples=["PROD-001"],
        ),
    ],
):
    """Devuelve el stock y estado actual de un producto especifico."""
    producto = logica.obtener_producto(producto_id)
    if producto is None:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontro el producto {producto_id} en el inventario.",
        )
    return esquemas.ProductoDetalle(**producto)


@app.post(
    "/inventario/entrada",
    response_model=esquemas.EntradaRespuesta,
    responses=RESPUESTAS_VALIDACION,
    summary="Procesar entrada de mercaderia por dictado o texto",
    tags=["inventario"],
)
def registrar_entrada(datos: esquemas.EntradaMercaderia):
    """Extrae productos y cantidades y solicita confirmacion humana antes de sumar stock."""
    resultado = logica.procesar_entrada_mercaderia(datos.texto)
    return esquemas.EntradaRespuesta(**resultado)


@app.post(
    "/inventario/confirmar",
    response_model=esquemas.ConfirmacionRespuesta,
    responses=RESPUESTAS_RECURSO,
    summary="Confirmar o cancelar ingreso de mercaderia pendiente",
    tags=["inventario"],
)
def confirmar_ingreso(datos: esquemas.ConfirmacionEntrada):
    """Aplica o descarta un borrador de mercaderia tras la validacion del comerciante."""
    resultado = logica.confirmar_borrador(datos.borrador_id, datos.aprobar)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontro el borrador {datos.borrador_id} pendiente de confirmacion.",
        )
    return esquemas.ConfirmacionRespuesta(**resultado)


@app.post(
    "/ventas/webhook",
    response_model=esquemas.VentaRespuesta,
    responses=RESPUESTAS_RECURSO,
    summary="Descontar stock por venta registrada en caja",
    tags=["ventas"],
)
def procesar_venta(datos: esquemas.VentaWebhook):
    """Descuenta las unidades vendidas del producto indicado."""
    resultado = logica.registrar_venta(datos.producto_id, datos.cantidad)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontro el producto {datos.producto_id} para descontar la venta.",
        )
    return esquemas.VentaRespuesta(**resultado)


@app.get(
    "/inventario/alertas",
    response_model=esquemas.AlertasRespuesta,
    responses=RESPUESTAS_BASE,
    summary="Listar productos con stock critico y reposicion sugerida",
    tags=["inventario"],
)
def listar_alertas():
    """Detecta productos bajo el umbral minimo y calcula cuanto conviene comprar."""
    alertas = logica.calcular_alertas_criticas()
    return esquemas.AlertasRespuesta(total_criticos=len(alertas), alertas=alertas)


@app.post(
    "/ordenes/generar",
    response_model=esquemas.OrdenCompraRespuesta,
    responses=RESPUESTAS_VALIDACION,
    summary="Generar borrador de orden de compra para proveedor",
    tags=["ordenes"],
)
def generar_orden(datos: esquemas.SolicitudOrden):
    """Redacta un mensaje cordial listo para copiar y enviar al distribuidor."""
    resultado = logica.generar_borrador_orden(datos.almacen, datos.proveedor)
    return esquemas.OrdenCompraRespuesta(**resultado)
