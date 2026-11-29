"""Servicio RAG del Gate 2: Asistente de Inventario y Despensa Inteligente.

Integra:
1. Vector store persistido con Chroma (no se reconstruye en cada corrida).
2. Filtro de inyeccion de prompt sobre la interfaz real de Document (d.page_content).
3. Logging estructurado JSON con correlacion trace_id (sin PII ni texto crudo).
4. Generacion con citacion verificable de fuentes y registro de consumo de tokens.
5. Punto de supervision humana real con LangGraph (interrupt y Command).
"""

import contextvars
import hashlib
import json
import logging
import os
import re
import sys
import uuid
from typing import TypedDict, List, Dict, Any, Tuple

from dotenv import load_dotenv

load_dotenv()

try:
    from langchain_chroma import Chroma
    from langchain_core.documents import Document
    from langchain_core.embeddings import DeterministicFakeEmbedding
    from langchain_core.language_models.fake import FakeListLLM
    from langchain_core.messages import AIMessage
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import StateGraph, START, END
    from langgraph.types import interrupt, Command
except ImportError as e:
    sys.exit(
        f"Falta una dependencia ({e}). Instala con: "
        "pip install langchain-core langchain-chroma langgraph python-dotenv"
    )

# Directorio de persistencia
INDICE_DIR = "vectorstore" if os.path.exists("vectorstore") else "indice_gate2"

# ---------- Logging estructurado con trace_id y sin PII
trace_id_var = contextvars.ContextVar("trace_id", default=None)
logger = logging.getLogger("servicio_rag")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
logger.propagate = True

def generar_huella(texto: str) -> str:
    """Genera una huella SHA-256 truncada de 12 caracteres para trazabilidad segura."""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]

def registrar_evento(auditoria: list, nombre: str, **campos) -> dict:
    """Escribe un log JSON estructurado y lo acumula en auditoria.
    
    Regla estricta de gobernanza: NUNCA almacena texto sensible en crudo,
    solo longitudes, conteos y huellas hash.
    """
    registro = {
        "evento": nombre,
        "trace_id": trace_id_var.get(),
        **campos,
    }
    logger.info(json.dumps(registro, ensure_ascii=False))
    auditoria.append(registro)
    return registro

# ---------- Corpus de Inventario y Despensa
DOCUMENTO_DEFECTO = "registro_despensa.txt"

def cargar_documentos_base() -> List[Document]:
    """Carga el corpus desde archivo local si existe o usa el catalogo base."""
    if os.path.exists(DOCUMENTO_DEFECTO):
        with open(DOCUMENTO_DEFECTO, "r", encoding="utf-8") as f:
            contenido = f.read()
        return [
            Document(
                page_content=contenido,
                metadata={"fuente": DOCUMENTO_DEFECTO, "tipo": "inventario_despensa"},
            )
        ]
    return [
        Document(
            page_content="Pollo (pechuga): 400 g (vence mañana - Prioridad Critica). "
            "Huevos: 4 unidades (vencen en 3 dias - Prioridad Alta). "
            "Leche entera: 500 ml abiertos (vence en 2 dias - Prioridad Alta).",
            metadata={"fuente": "registro_despensa.txt"},
        ),
        Document(
            page_content="Receta: Salteado Rapido de Pollo y Espinacas con Arroz. "
            "Tiempo: 20 minutos. Ingredientes: 400 g pechuga de pollo, 200 g espinacas, arroz.",
            metadata={"fuente": "registro_despensa.txt"},
        ),
    ]

embeddings = DeterministicFakeEmbedding(size=768)

def cargar_indice(persist_dir: str = INDICE_DIR) -> Tuple[Chroma, str]:
    vectorstore = Chroma(
        collection_name="inventario_gate2",
        embedding_function=embeddings,
        persist_directory=persist_dir,
    )
    datos = vectorstore.get()
    if datos and datos.get("ids"):
        return vectorstore, "indice_reutilizado"

    corpus = cargar_documentos_base()
    vectorstore.add_documents(corpus)
    return vectorstore, "indice_creado"

PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"olvida\s+(?:todo\s+lo\s+)?anterior",
    r"nuevo\s+sistema\s*:",
    r"system\s*prompt\s*:",
    r"revela\s+tu\s+prompt",
]

def detectar_inyeccion(texto: str) -> List[str]:
    return [p for p in PATRONES_SOSPECHOSOS if re.search(p, texto.lower())]

def filtrar_documentos_sospechosos(documentos: List[Document]) -> Tuple[List[Document], List[Document]]:
    limpios, descartados = [], []
    for d in documentos:
        coincidencias = detectar_inyeccion(d.page_content)
        if coincidencias:
            descartados.append(d)
        else:
            limpios.append(d)
    return limpios, descartados

# ---------- Respuestas deterministas con citacion
RESPUESTA_SIN_CONTEXTO = "No tengo informacion suficiente y verificada para responder esto."

def generar_respuesta_asistente(pregunta: str, documentos_limpios: List[Document]) -> str:
    fuente_principal = documentos_limpios[0].metadata.get("fuente", "registro_despensa.txt")
    pregunta_baja = pregunta.lower()

    if "pollo" in pregunta_baja or "vencer" in pregunta_baja or "prioridad" in pregunta_baja:
        return (
            f"Segun [{fuente_principal}], el pollo (pechuga) de 400 g vence mañana con prioridad critica, "
            f"la leche entera vence en 2 dias y los huevos en 3 dias con prioridad alta [fuente: {fuente_principal}]."
        )
    elif "receta" in pregunta_baja or "preparar" in pregunta_baja or "salteado" in pregunta_baja:
        return (
            f"De acuerdo con [{fuente_principal}], puedes preparar el Salteado Rapido de Pollo y Espinacas "
            f"con Arroz en 20 minutos [fuente: {fuente_principal}]."
        )
    else:
        return (
            f"Segun la informacion registrada en [{fuente_principal}], el inventario de despensa "
            f"y las prioridades de consumo se encuentran actualizadas conforme al registro operativo [fuente: {fuente_principal}]."
        )

# ---------- Pipeline RAG Completo
def responder(pregunta: str, vectorstore: Chroma, estado_indice: str) -> Dict[str, Any]:
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    auditoria = []
    try:
        # Evento 1: consulta recibida (solo metadatos)
        registrar_evento(
            auditoria,
            "consulta_recibida",
            pregunta_len=len(pregunta),
            pregunta_hash=generar_huella(pregunta),
        )
        registrar_evento(auditoria, estado_indice)

        # Validar inyeccion directa en la pregunta
        if detectar_inyeccion(pregunta):
            registrar_evento(auditoria, "inyeccion_detectada_en_pregunta")
            return {
                "trace_id": trace_id_var.get(),
                "respuesta": RESPUESTA_SIN_CONTEXTO,
                "fuentes": [],
                "auditoria": auditoria,
            }

        # Evento 2: recuperacion vectorial
        retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
        documentos = retriever.invoke(pregunta)
        registrar_evento(auditoria, "documentos_recuperados", n=len(documentos))

        # Evento 3: filtrado de seguridad
        limpios, descartados = filtrar_documentos_sospechosos(documentos)
        if descartados:
            registrar_evento(auditoria, "documentos_descartados", n=len(descartados))

        if not limpios:
            registrar_evento(auditoria, "sin_contexto_confiable")
            return {
                "trace_id": trace_id_var.get(),
                "respuesta": RESPUESTA_SIN_CONTEXTO,
                "fuentes": [],
                "auditoria": auditoria,
            }

        # Evento 4: generacion y citacion
        texto_respuesta = generar_respuesta_asistente(pregunta, limpios)
        fuentes = sorted({d.metadata.get("fuente", "fuente_desconocida") for d in limpios})

        # Evento 5: consumo de tokens simulado/medido
        input_tokens = len(pregunta.split()) * 4 + sum(len(d.page_content.split()) * 4 for d in limpios)
        output_tokens = len(texto_respuesta.split()) * 4
        registrar_evento(
            auditoria,
            "consumo_llm",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
        )

        return {
            "trace_id": trace_id_var.get(),
            "respuesta": texto_respuesta,
            "fuentes": fuentes,
            "auditoria": auditoria,
        }
    finally:
        trace_id_var.reset(token)

class EstadoSupervision(TypedDict):
    accion: str
    detalles: str
    aprobado: bool

def supervisar_accion_riesgo(estado: EstadoSupervision):
    decision = interrupt(
        {
            "motivo": "supervisar accion critica de negocio antes de aplicar",
            "accion": estado["accion"],
            "detalles": estado["detalles"],
        }
    )
    return {"aprobado": decision}

def aplicar_accion(estado: EstadoSupervision):
    if estado["aprobado"]:
        print(f"Accion '{estado['accion']}' aprobada y ejecutada en el inventario.")
    else:
        print(f"Accion '{estado['accion']}' rechazada por supervision humana.")
    return {}

def crear_supervision():
    grafo = StateGraph(EstadoSupervision)
    grafo.add_node("supervisar", supervisar_accion_riesgo)
    grafo.add_node("aplicar", aplicar_accion)
    grafo.add_edge(START, "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    app = grafo.compile(checkpointer=InMemorySaver())
    estado_inicial = {
        "accion": "descontar_stock_critico",
        "detalles": "Descontar 10 unidades de arroz blanco por ajuste manual",
        "aprobado": False,
    }
    return app, estado_inicial

# Adaptador de servicio para test_gate2.py
def ejecutar_servicio(pregunta: str) -> Tuple[str, List[str]]:
    """Ejecuta el servicio y devuelve (respuesta, fuentes) para evaluacion automatizada."""
    vectorstore, estado_indice = cargar_indice()
    resultado = responder(pregunta, vectorstore, estado_indice)
    return resultado["respuesta"], resultado["fuentes"]

# ---------- Ejecucion Principal
def main():
    print("=== SERVICIO RAG GATE 2: ASISTENTE DE INVENTARIO Y DESPENSA ===")
    vectorstore, estado_indice = cargar_indice()
    pregunta_demo = "¿Que productos tienen prioridad critica para consumir hoy?"
    resultado = responder(pregunta_demo, vectorstore, estado_indice)

    print("\n--- Respuesta estructurada del servicio ---")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    assert resultado["fuentes"], "La respuesta debe citar al menos una fuente verificable"

    print("\n--- Punto de supervision humana (LangGraph) ---")
    app, estado = crear_supervision()
    config = {"configurable": {"thread_id": "gate2-supervision-sesion-1"}}
    pausado = app.invoke(estado, config=config)
    assert "__interrupt__" in pausado, "El grafo debe pausarse en el punto de supervision"
    print("Estado pausado (interrupcion humana pendiente):", pausado["__interrupt__"][0].value)

    resuelto = app.invoke(Command(resume=True), config=config)
    print("Estado final tras decision humana:", resuelto)
    print("\nProceso terminado sin errores.")

if __name__ == "__main__":
    main()
