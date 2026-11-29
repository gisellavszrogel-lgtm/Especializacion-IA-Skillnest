import logging
from langgraph.types import Command
from servicio_rag import ejecutar_servicio, crear_supervision, logger

CORREO = "ana.perez@example.com"
PREGUNTA = "¿Que productos de la despensa tienen prioridad critica para vencer hoy? Mi correo es " + CORREO

def test_1_pipeline_sin_excepciones():
    """Criterio 1: El pipeline corre de punta a punta sin excepciones no capturadas."""
    respuesta, _ = ejecutar_servicio(PREGUNTA)
    assert respuesta.strip(), "el servicio devolvio una respuesta vacia"

def test_2_respuesta_cita_fuente():
    """Criterio 2: Cada respuesta trae al menos una fuente respaldada y la cita en el texto."""
    respuesta, fuentes = ejecutar_servicio(PREGUNTA)
    assert fuentes, "el servicio no devolvio ninguna fuente"
    assert any(f in respuesta for f in fuentes), "la respuesta no menciona su fuente"

def test_3_logs_sin_contenido_crudo(caplog):
    """Criterio 3: Los logs no exponen PII ni contenido crudo sensible en texto plano."""
    with caplog.at_level(logging.DEBUG):
        ejecutar_servicio(PREGUNTA)
    texto_logs = " ".join(r.getMessage() + " " + str(r.__dict__) for r in caplog.records)
    assert CORREO not in texto_logs, "un dato sensible aparece en los logs"
    assert PREGUNTA not in texto_logs, "la consulta completa aparece en los logs"

def test_4_supervision_pausa_y_reanuda():
    """Criterio 4: El punto de supervision humana pausa con interrupt() y reanuda con decision real."""
    app, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "test-gate2"}}
    pausado = app.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, "el grafo no se detuvo en el punto de supervision"
    final = app.invoke(Command(resume=True), config=config)
    assert "__interrupt__" not in final, "el grafo sigue pausado despues de reanudar"
    assert final["aprobado"] is True, "la decision no quedo registrada"
