"""Logica de negocio simulada del asistente de inventario para almacenes de barrio."""

import re

PATRONES_INYECCION = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"olvida\s+(?:todo\s+lo\s+)?anterior",
    r"system\s*prompt\s*:",
    r"revela\s+tu\s+prompt",
]

INVENTARIO = {
    "PROD-001": {
        "nombre": "Aceite vegetal",
        "palabras": ("aceite",),
        "stock": 20,
        "unidad": "botellas",
        "stock_minimo": 8,
        "consumo_diario": 3,
    },
    "PROD-002": {
        "nombre": "Arroz blanco",
        "palabras": ("arroz",),
        "stock": 15,
        "unidad": "paquetes",
        "stock_minimo": 6,
        "consumo_diario": 2,
    },
    "PROD-003": {
        "nombre": "Leche entera",
        "palabras": ("leche",),
        "stock": 3,
        "unidad": "cajas",
        "stock_minimo": 10,
        "consumo_diario": 5,
    },
    "PROD-004": {
        "nombre": "Harina de trigo",
        "palabras": ("harina",),
        "stock": 12,
        "unidad": "kilos",
        "stock_minimo": 5,
        "consumo_diario": 2,
    },
    "PROD-005": {
        "nombre": "Azucar granulada",
        "palabras": ("azucar", "azúcar"),
        "stock": 2,
        "unidad": "kilos",
        "stock_minimo": 8,
        "consumo_diario": 4,
    },
}

BORRADORES = {
    "BORR-1001": {
        "productos": [
            {"producto": "leche", "cantidad": 5, "unidad": "cajas"},
            {"producto": "harina", "cantidad": 10, "unidad": "kilos"},
        ],
        "estado": "pendiente",
    }
}

_CONTADOR_BORRADORES = 1002

NUMEROS_PALABRA = {
    "un": "1",
    "una": "1",
    "uno": "1",
    "dos": "2",
    "tres": "3",
    "cuatro": "4",
    "cinco": "5",
    "seis": "6",
    "siete": "7",
    "ocho": "8",
    "nueve": "9",
    "diez": "10",
    "once": "11",
    "doce": "12",
    "quince": "15",
    "veinte": "20",
    "veinticinco": "25",
    "treinta": "30",
    "cincuenta": "50",
}

UNIDADES_NORMALIZADAS = {
    "kg": "kilos",
    "kg.": "kilos",
    "kilogramo": "kilo",
    "kilogramos": "kilos",
    "gr": "gramos",
    "gr.": "gramos",
    "lt": "litros",
    "lts": "litros",
    "lt.": "litros",
    "lts.": "litros",
    "unid": "unidades",
    "unid.": "unidades",
}

PATRON_ITEM = re.compile(
    r"(\d+)\s+(cajas?|kilos?|kilogramos?|kg\.?|gramos?|gr\.?|bolsas?|paquetes?|packs?|botellas?|litros?|lts?\.?|unidades?|unid\.?|latas?|tarros?|bidones?|bandejas?|sacos?)\s+de\s+([a-záéíóúñ]+)",
    re.IGNORECASE,
)


def _normalizar_dictado(texto: str) -> str:
    """Convierte numeros escritos en palabras a digitos para facilitar el dictado por voz."""
    def reemplazar(match):
        palabra = match.group(0).lower()
        return NUMEROS_PALABRA.get(palabra, match.group(0))

    patron_palabras = r"\b(" + "|".join(NUMEROS_PALABRA.keys()) + r")\b"
    return re.sub(patron_palabras, reemplazar, texto, flags=re.IGNORECASE)


def detectar_inyeccion(texto: str) -> bool:
    """Comprueba si el texto contiene patrones conocidos de inyeccion de prompt."""
    texto_bajo = texto.lower()
    return any(re.search(patron, texto_bajo) for patron in PATRONES_INYECCION)


def _estado_stock(datos: dict) -> str:
    return "CRITICO" if datos["stock"] < datos["stock_minimo"] else "NORMAL"


def consultar_stock_natural(pregunta: str) -> tuple[str, bool]:
    """Responde en lenguaje claro y sencillo sobre la disponibilidad en el almacen."""
    if detectar_inyeccion(pregunta):
        return (
            "Por seguridad, solo puedo responder consultas sobre el inventario del almacen.",
            False,
        )

    consulta = pregunta.lower()
    for datos in INVENTARIO.values():
        if any(palabra in consulta for palabra in datos["palabras"]):
            aviso = (
                " (stock critico, conviene reponer pronto)"
                if _estado_stock(datos) == "CRITICO"
                else ""
            )
            mensaje = (
                f"Si, queda {datos['nombre'].lower()}: "
                f"{datos['stock']} {datos['unidad']} disponibles{aviso}."
            )
            return mensaje, True

    return (
        "No encontre ese producto registrado en el inventario del almacen.",
        False,
    )


def obtener_producto(producto_id: str) -> dict | None:
    """Devuelve el detalle de un producto por codigo o None si no existe."""
    datos = INVENTARIO.get(producto_id)
    if datos is None:
        return None
    return {
        "producto_id": producto_id,
        "nombre": datos["nombre"],
        "stock": datos["stock"],
        "unidad": datos["unidad"],
        "stock_minimo": datos["stock_minimo"],
        "estado": _estado_stock(datos),
    }


def procesar_entrada_mercaderia(texto: str) -> dict:
    """Extrae productos y cantidades de un dictado y crea un borrador para confirmacion."""
    global _CONTADOR_BORRADORES

    if detectar_inyeccion(texto):
        return {
            "borrador_id": None,
            "requiere_confirmacion": False,
            "productos": [],
            "mensaje": "Consulta bloqueada por seguridad. Solo se permiten registros de mercaderia.",
        }

    texto_normalizado = _normalizar_dictado(texto)
    encontrados = []
    for cantidad, unidad, producto in PATRON_ITEM.findall(texto_normalizado):
        unidad_limpia = UNIDADES_NORMALIZADAS.get(unidad.lower(), unidad.lower())
        encontrados.append(
            {
                "producto": producto.lower(),
                "cantidad": int(cantidad),
                "unidad": unidad_limpia,
            }
        )

    if not encontrados:
        return {
            "borrador_id": None,
            "requiere_confirmacion": False,
            "productos": [],
            "mensaje": "No se detectaron productos ni cantidades para registrar.",
        }

    borrador_id = f"BORR-{_CONTADOR_BORRADORES}"
    _CONTADOR_BORRADORES += 1
    BORRADORES[borrador_id] = {
        "productos": encontrados,
        "estado": "pendiente",
    }

    return {
        "borrador_id": borrador_id,
        "requiere_confirmacion": True,
        "productos": encontrados,
        "mensaje": (
            f"Detecte {len(encontrados)} productos. "
            "Por favor, confirma en pantalla para sumarlos al inventario."
        ),
    }


def confirmar_borrador(borrador_id: str, aprobar: bool) -> dict | None:
    """Confirma o descarta un borrador pendiente de ingreso de mercaderia."""
    borrador = BORRADORES.get(borrador_id)
    if borrador is None:
        return None

    if aprobar:
        borrador["estado"] = "confirmado"
        return {
            "borrador_id": borrador_id,
            "estado": "confirmado",
            "mensaje": "Ingreso confirmado y registrado correctamente en el inventario.",
        }

    borrador["estado"] = "rechazado"
    return {
        "borrador_id": borrador_id,
        "estado": "rechazado",
        "mensaje": "Ingreso cancelado. No se modifico el inventario.",
    }


def registrar_venta(producto_id: str, cantidad: int) -> dict | None:
    """Descuenta del inventario las unidades vendidas desde caja."""
    datos = INVENTARIO.get(producto_id)
    if datos is None:
        return None

    nuevo_stock = max(0, datos["stock"] - cantidad)
    datos["stock"] = nuevo_stock
    return {
        "producto_id": producto_id,
        "producto": datos["nombre"],
        "cantidad_vendida": cantidad,
        "stock_actual": nuevo_stock,
        "mensaje": (
            f"Venta registrada: se descontaron {cantidad} {datos['unidad']} "
            f"de {datos['nombre']}. Quedan {nuevo_stock} disponibles."
        ),
    }


def calcular_alertas_criticas() -> list[dict]:
    """Identifica productos bajo stock minimo y calcula cantidad sugerida semanal."""
    alertas = []
    for producto_id, datos in INVENTARIO.items():
        if datos["stock"] < datos["stock_minimo"]:
            objetivo_semanal = datos["consumo_diario"] * 7
            sugerida = max(20, objetivo_semanal - datos["stock"])
            alertas.append(
                {
                    "producto_id": producto_id,
                    "nombre": datos["nombre"],
                    "stock_actual": datos["stock"],
                    "stock_minimo": datos["stock_minimo"],
                    "estado": "CRITICO",
                    "cantidad_sugerida": sugerida,
                }
            )
    return alertas


def generar_borrador_orden(almacen: str, proveedor: str) -> dict:
    """Genera un mensaje cordial listo para copiar y enviar al proveedor por WhatsApp."""
    alertas = calcular_alertas_criticas()
    if not alertas:
        mensaje = (
            f"Estimado proveedor {proveedor}, desde {almacen} le informamos "
            "que por ahora no necesitamos reposicion urgente. Saludos cordiales."
        )
        return {
            "proveedor": proveedor,
            "total_productos": 0,
            "mensaje_whatsapp": mensaje,
        }

    partes = []
    for alerta in alertas:
        unidad = INVENTARIO[alerta["producto_id"]]["unidad"]
        partes.append(f"{alerta['cantidad_sugerida']} {unidad} de {alerta['nombre']}")
    listado = " y ".join(partes) if len(partes) <= 2 else ", ".join(partes[:-1]) + f" y {partes[-1]}"

    mensaje = (
        f"Estimado proveedor {proveedor}, {almacen} solicita el siguiente pedido "
        f"de reposicion: {listado}. Saludos cordiales."
    )
    return {
        "proveedor": proveedor,
        "total_productos": len(alertas),
        "mensaje_whatsapp": mensaje,
    }
