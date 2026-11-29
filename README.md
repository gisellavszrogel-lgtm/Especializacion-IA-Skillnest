# Especialización en Inteligencia Artificial Backend
### Por Gisella Velásquez Rogel
**Repositorio Central de Entregas y Evaluaciones de Hitos (Gate 1 y Gate 2)**

---

## GATE 2: Asistente de Inventario y Despensa Inteligente
**Módulo 2: RAG, Personalización, Observabilidad y Gobernanza**

### Descripción del Servicio (Gate 2)

Servicio RAG (Retrieval-Augmented Generation) de punta a punta para la gestión, consulta y control de inventario y despensa inteligente para negocios de barrio y hogares. El sistema permite responder dudas sobre disponibilidad de productos, prioridades de vencimiento crítico y recetas de aprovechamiento, manteniendo un control estricto de gobernanza, observabilidad estructurada y supervisión humana sobre acciones de alto riesgo operativo.

---

### Los 4 Criterios No Compensables (100% Cumplidos)

El servicio ha sido verificado mediante pruebas automatizadas (`test_gate2.py`) y ensayos funcionales en vivo (`ensayo_gate2.py` y `servicio_rag.py`):

1. **Pipeline de punta a punta sin excepciones**: Indexa, recupera y responde de forma robusta y determinista.
2. **Citación verificable de fuentes**: Cada respuesta cita explícitamente el documento de respaldo (`[fuente: registro_despensa.txt]`).
3. **Cero PII o datos sensibles en logs**: Los eventos se registran estructurados en JSON utilizando huellas hash SHA-256 truncadas, longitudes y conteos; nunca texto crudo de la consulta ni datos personales.
4. **Punto de supervisión humana real (LangGraph)**: Pausa la ejecución con `interrupt()` ante operaciones críticas (ej. descuento manual de stock o despliegue de prompts) y solo reanuda tras recibir una decisión explícita mediante `Command(resume=True)`.

---

### Arquitectura y Dimensiones de la Rúbrica (Gate 2)

| Dimensión | Peso | Implementación en el Repositorio |
| :--- | :---: | :--- |
| **1. Pipeline RAG Funcional** | **25%** | `servicio_rag.py`, `src/rag_indexer.py`. Vector store persistido con Chroma en `vectorstore/`. No se reconstruye en cada corrida (`indice_reutilizado`). |
| **2. Seguridad, Versionado y Gobernanza** | **20%** | `src/prevencion_prompt_inyection.py`, `src/matriz_riesgos.py`. Filtro anti-inyección en capas sobre `d.page_content`, versionado de prompts con SHA-256 y matriz de riesgos de 5 niveles. |
| **3. Calidad de Recuperación y Citación** | **15%** | `resultados_metricas.json`, `revision_manual.py`. Métricas de precisión, cobertura y F1 medidas sobre consultas del propio corpus. |
| **4. Personalización Justificada** | **15%** | `docs/decision_personalizacion.md`. Matriz fundamentada entre RAG, Fine-Tuning y PEFT (con PEFT como técnica elegida para consistencia sintáctica de JSON en dictados). |
| **5. Observabilidad y Trazabilidad** | **15%** | `rag_logs.jsonl`, `src/logs_rag.py`. Logging estructurado en JSON con aislamiento de `trace_id` vía `contextvars` y registro de consumo de tokens. |
| **6. Costo, Latencia y Checklist** | **10%** | `registro_latencia_costo_rag.jsonl`. Instrumentación de latencia por etapa (búsqueda, prompt, generación) y costo estimado en USD. |
| **Opcionales** | - | Integración de agente con memoria (`src/agente_con_memoria.py`) y orquestación con LangGraph (`InMemorySaver`, `interrupt`). |

---

### Verificación y Ensayos Operativos del Gate 2

```bash
# 1. Comprobar el entorno antes de la corrida (Python, dependencias, vectorstore, clave)
python verificar_entorno.py

# 2. Ejecutar la suite de pruebas no compensables (Pytest)
python -m pytest test_gate2.py

# 3. Ejecutar el ensayo funcional en vivo (interfaz d.page_content, filtro y trace_id)
python ensayo_gate2.py

# 4. Ejecutar el servicio RAG completo integrado
python servicio_rag.py

# 5. Cálculo del promedio ponderado oficial del Gate 2
python rubrica_gate2.py
```

---
---

## GATE 1: Integración Backend con Inteligencia Artificial
**Módulo 1: Consumo Modular de APIs, Extracción Estructurada y Consistencia de Prompts**

### Descripción del Proyecto (Gate 1)

Pipeline en Python para la ingesta, normalización y extracción estructurada de catálogos de e-commerce mediante Google Gemini API (`gemini-3.6-flash`), aplicando validación determinista de esquemas JSON para su integración con Shopify Admin API.

---

### Requisitos del Sistema

* **Python 3.10** o superior.
* Clave de API activa de Google Gemini (`GEMINI_API_KEY`).
* Git configurado en tu equipo.

---

### Guía de Instalación Paso a Paso

#### 1. Clonar el repositorio
Abre tu terminal y clona este proyecto:
```bash
git clone https://github.com/gisellavszrogel-lgtm/Especializacion-IA-Skillnest
cd plantilla-repositorio-base
```

#### 2. Crear y activar el entorno virtual
* En Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
* En macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

#### 4. Configurar variables de entorno
Copia la plantilla base y completa tu clave de API:
* En Windows (PowerShell):
```powershell
Copy-Item .env.example .env
```
* En macOS / Linux:
```bash
cp .env.example .env
```

Contenido requerido dentro de `.env`:
```env
GEMINI_API_KEY=tu_api_key_aqui
```

---

### Instrucciones de Ejecución del Gate 1

#### 1. Consumo funcional de la API
Ejecuta la llamada base modular para procesar una solicitud de producto, medir latencia y calcular costo:
```bash
python src/consumir_gemini.py
```
* **Salida esperada:** Registro de latencia en consola, costo estimado en USD y el objeto JSON normalizado según el esquema.

#### 2. Suite de consistencia de prompts
Ejecuta la batería de pruebas automatizadas sobre el banco de prompts (evaluación por triplicado):
```bash
python src/prompts/test_consistencia.py
```
* **Salida esperada:** 12 casos evaluados exitosamente (12/12 válidas) y actualización del reporte en `src/prompts/registro_resultados.json`.

---

### Registro Operativo y Métricas de Estabilidad (Gate 1)

Durante las fases de prueba local y la corrida de consistencia sobre el banco de prompts, el sistema registró **cero incidencias operativas**:

- **Tasa de éxito de peticiones:** 100% (12/12 evaluaciones válidas en la suite de consistencia).
- **Adherencia al esquema JSON:** 100% de cumplimiento determinista del contrato de datos.
- **Incidencias por cuota o timeout:** 0 caídas (latencia promedio observada: ~2.19 s por llamada).

---

### Estructura General del Repositorio

```text
plantilla-repositorio-base/
├── vectorstore/                 # Base de vectores persistida con Chroma (Gate 2)
├── docs/                        # Documentación técnica, personalización y límites de autonomía
│   ├── decision_arquitectura.md # Selección de modelo y arquitectura (Gate 1)
│   ├── decision_personalizacion.md # Justificación RAG vs Fine-Tuning vs PEFT (Gate 2)
│   └── limites_autonomia_agente.md # Definición de límites y acciones de riesgo del agente (Gate 2)
├── src/                         # Código fuente de ambos Gates
│   ├── consumir_gemini.py       # Consumo modular base Gemini API (Gate 1)
│   ├── prompts/                 # Banco de prompts y test de consistencia (Gate 1)
│   ├── rag_indexer.py           # Indexación, chunking y búsqueda vectorial (Gate 2)
│   ├── logs_rag.py              # Logging estructurado con trace_id y huellas hash (Gate 2)
│   ├── matriz_riesgos.py        # Matriz de riesgos y grafo de supervisión con LangGraph (Gate 2)
│   ├── prevencion_prompt_inyection.py # Filtro de inyección en capas (Gate 2)
│   ├── evaluador_rag.py         # Evaluación de recuperación RAG (Gate 2)
│   └── agente_con_memoria.py    # Agente autónomo con memoria y herramientas (Gate 2)
├── test/                        # Pruebas unitarias de componentes
├── servicio_rag.py              # Servicio RAG integrado de Gate 2
├── test_gate2.py                # Pytest oficial para los 4 criterios no compensables (Gate 2)
├── ensayo_gate2.py              # Ensayo funcional acumulativo (Gate 2)
├── verificar_entorno.py         # Script de verificación de entorno y dependencias (Gate 2)
├── rubrica_gate2.py             # Calculadora de promedio ponderado Gate 2
├── CHECKLIST_GATE2.md           # Checklist de entrega completo y detallado (Gate 2)
├── registro_despensa.txt        # Corpus del inventario y recetas de aprovechamiento (Gate 2)
├── registro_latencia_costo_rag.jsonl # Trazas de latencia y costos en corridas reales (Gate 2)
├── resultados_metricas.json     # Métricas de precisión y exhaustividad (Gate 2)
├── requirements.txt             # Dependencias del proyecto
└── README.md                    # Documentación unificada del repositorio
```
