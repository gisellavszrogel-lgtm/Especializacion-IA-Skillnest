import base64
from typing import List, Literal
from typing import Optional
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

load_dotenv()


# Molde individual de cada producto
class MovimientoInventario(BaseModel):
  producto: str = Field(
      description=(
          "Nombre del producto comenzando con mayúscula (ej: 'Puré de papas',"
          " 'Arroz'). Obligatorio."
      )
  )
  tipo_movimiento: Literal["entrada", "salida"] = Field(
      description=(
          "'entrada' si ingresa/compra o 'salida' si se consume/merma/vende."
          " Obligatorio."
      )
  )
  cantidad: float = Field(
      description="Cantidad numérica del movimiento. Obligatorio."
  )
  precio_unitario: Optional[float] = Field(
    default=None,
    description="Precio de compra por unidad. Obligatorio si es 'entrada'. Déjalo vacío (None) si es 'salida'."
)
  unidad: str = Field(
      default="unidades",
      description="Unidad de medida: kilos, litros y/o unidades. Opcional.",
  )


# Contenedor para capturar múltiples productos a la vez
class ListaMovimientos(BaseModel):
  movimientos: List[MovimientoInventario] = Field(
      description="Lista con todos los productos mencionados en el mensaje"
  )


# Modelo y extractor actualizado
modelo = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0)

extractor = modelo.with_structured_output(ListaMovimientos)

def procesar_mensaje(mensaje: str):
  if not mensaje or not mensaje.strip():
    print("Aviso: El mensaje está vacío.")
    return []

  try:
    resultado = extractor.invoke(mensaje)
    movimientos_validos = []

    for item in resultado.movimientos:
      if item.cantidad <= 0:
        print(f"Omitido ({item.producto}): la cantidad debe ser mayor a cero.")
        continue

      if item.tipo_movimiento == "entrada" and item.precio_unitario is None:
        print(
            f"Omitido ({item.producto}): falta el precio unitario de compra."
        )
        continue

      movimientos_validos.append(item)

    return movimientos_validos

  except Exception as error:
    print(f"Error al conectar con la IA: {error}")
    return []

def procesar_audio(ruta_audio: str, mime_type: str = "audio/ogg"):
  try:
    with open(ruta_audio, "rb") as archivo:
      audio_b64 = base64.b64encode(archivo.read()).decode("utf-8")

    mensaje = HumanMessage(
        content=[
            {
                "type": "text",
                "text": "Extrae los movimientos de inventario de este audio.",
            },
            {"type": "media", "data": audio_b64, "mime_type": mime_type},
        ]
    )

    resultado = extractor.invoke([mensaje])
    movimientos_validos = []

    for item in resultado.movimientos:
      if item.cantidad <= 0:
        print(f"Omitido ({item.producto}): la cantidad debe ser mayor a cero.")
        continue
      if item.tipo_movimiento == "entrada" and item.precio_unitario is None:
        print(
            f"Omitido ({item.producto}): falta el precio unitario de compra."
        )
        continue
      movimientos_validos.append(item)

    return movimientos_validos

  except FileNotFoundError:
    print(f"Error: No encontré el archivo en '{ruta_audio}'.")
    return []
  except Exception as error:
    print(f"Error al procesar el audio: {error}")
    return []

# --- BOTÓN DE PRUEBA ---
""" if __name__ == "__main__":
  casos_prueba = [
      # Caso 1: Éxito mixto (1 entrada con precio + 1 salida sin precio)
      (
          "Compramos 4 paquetes de Fideos a 850 pesos cada uno y consumimos 2"
          " litros de Leche"
      ),
      # Caso 2: Filtro previo (mensaje vacío)
      "   ",
      # Caso 3: Regla de negocio (entrada SIN precio -> debe omitirse)
      "Ayer llegaron 10 kilos de Arroz",
      # Caso 4: Regla de negocio (cantidad negativa o cero -> debe omitirse)
      "Vendimos 0 botellas de Aceite",
      # Caso 5: Múltiples productos válidos en una sola frase
      (
          "Ingresaron 5 cajas de Té a 1200 cada una y 3 kilos de Sal a 500 el"
          " kilo"
      ),
  ]

  for i, mensaje in enumerate(casos_prueba, 1):
    print(f"\n--- Prueba {i}: '{mensaje}' ---")
    fichas = procesar_mensaje(mensaje)
    print(f"Resultado válido: {fichas}") """

if __name__ == "__main__":
  # Ajusta la ruta y el mime_type ("audio/mp3" si es mp3, "audio/ogg" si es nota de voz)
  fichas = procesar_audio("src/prueba.m4a", mime_type="audio/ogg")
  print("\n--- Ficha Extraída desde Audio ---")
  for item in fichas:
    print(item)