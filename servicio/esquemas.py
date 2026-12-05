"""Esquemas Pydantic de entrada, salida y errores para el servicio de inventario."""

from pydantic import BaseModel, ConfigDict, Field


class SaludRespuesta(BaseModel):
    estado: str
    servicio: str


class ConsultaEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        ...,
        description="Pregunta del comerciante sobre la disponibilidad de productos en lenguaje natural.",
        examples=["¿Me queda arroz?"],
        min_length=3,
        max_length=500,
    )


class ConsultaRespuesta(BaseModel):
    respuesta: str
    disponible: bool


class ProductoDetalle(BaseModel):
    producto_id: str
    nombre: str
    stock: int
    unidad: str
    stock_minimo: int
    estado: str


class EntradaMercaderia(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    texto: str = Field(
        ...,
        description="Transcripcion de voz o mensaje en lenguaje natural con la mercaderia recibida.",
        examples=["Llegó el camión y me dejó 5 cajas de leche y 10 kilos de harina"],
        min_length=3,
        max_length=500,
    )


class ItemExtraido(BaseModel):
    producto: str
    cantidad: int
    unidad: str


class EntradaRespuesta(BaseModel):
    borrador_id: str | None = None
    requiere_confirmacion: bool
    productos: list[ItemExtraido]
    mensaje: str


class ConfirmacionEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    borrador_id: str = Field(
        ...,
        pattern=r"^BORR-\d{4}$",
        description="Identificador del borrador pendiente con formato BORR-0000.",
        examples=["BORR-1001"],
    )
    aprobar: bool = Field(
        ...,
        description="True para confirmar el ingreso al inventario, False para descartarlo.",
    )


class ConfirmacionRespuesta(BaseModel):
    borrador_id: str
    estado: str
    mensaje: str


class VentaWebhook(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    producto_id: str = Field(
        ...,
        pattern=r"^PROD-\d{3}$",
        description="Codigo del producto vendido con formato PROD-000.",
        examples=["PROD-001"],
    )
    cantidad: int = Field(
        ...,
        gt=0,
        le=1000,
        description="Cantidad de unidades vendidas (mayor que cero).",
        examples=[3],
    )


class VentaRespuesta(BaseModel):
    producto_id: str
    producto: str
    cantidad_vendida: int
    stock_actual: int
    mensaje: str


class AlertaStock(BaseModel):
    producto_id: str
    nombre: str
    stock_actual: int
    stock_minimo: int
    estado: str
    cantidad_sugerida: int


class AlertasRespuesta(BaseModel):
    total_criticos: int
    alertas: list[AlertaStock]


class SolicitudOrden(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    almacen: str = Field(
        ...,
        description="Nombre del almacen de barrio que solicita el pedido.",
        examples=["Almacén La Esquina"],
        min_length=2,
        max_length=120,
    )
    proveedor: str = Field(
        ...,
        description="Nombre del proveedor o distribuidor mayorista.",
        examples=["Distribuidora Central"],
        min_length=2,
        max_length=120,
    )


class OrdenCompraRespuesta(BaseModel):
    proveedor: str
    total_productos: int
    mensaje_whatsapp: str


class DetalleCampo(BaseModel):
    campo: str
    problema: str


class ErrorRespuesta(BaseModel):
    codigo: str
    mensaje: str


class ErrorValidacion(BaseModel):
    codigo: str
    mensaje: str
    campos: list[DetalleCampo]
