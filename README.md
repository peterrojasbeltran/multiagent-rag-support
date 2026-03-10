# Multi-Agent RAG Support Router

## Descripción

Este proyecto implementa un **sistema multi-agente basado en RAG (Retrieval Augmented Generation)** para enrutar y responder consultas internas dentro de una empresa SaaS.

El sistema simula un escenario común en empresas donde los usuarios realizan preguntas que pueden pertenecer a distintos dominios organizacionales:

- Recursos Humanos (HR)
- Soporte Técnico (IT)
- Finanzas (Finance)

Para resolver esto se implementa un **orquestador de agentes** que identifica el dominio de la consulta y la redirige al agente especializado correspondiente.

Cada agente utiliza **RAG sobre documentación interna** para generar respuestas fundamentadas en la base de conocimiento.

Además el proyecto incluye:

- API con FastAPI
- Interfaz web tipo Chat
- Visualización del pipeline del agente

---

# Arquitectura del Sistema

Flujo general:

Pregunta del usuario  
↓  
Router (clasificación de dominio)  
↓  
Agente especializado  
↓  
Retriever (búsqueda en base documental)  
↓  
Contexto recuperado  
↓  
LLM genera respuesta final  

---

## Componentes principales

### Orchestrator

- Clasifica la intención de la consulta
- Determina el dominio: HR, IT o Finance
- Redirige al agente adecuado

### Agentes especializados

- HR Agent
- IT Agent
- Finance Agent

Cada agente:

- consulta su propia base documental
- recupera documentos relevantes
- genera la respuesta usando un modelo LLM

---

# Estructura del Proyecto

```
src/
    main.py
    api.py
    orchestrator.py
    config.py

    agents/
        base_agent.py
        hr_agent.py
        it_agent.py
        finance_agent.py

    rag/
        loaders.py
        index_builder.py

    observability/
        langfuse_client.py

data/
    hr_docs/
    tech_docs/
    finance_docs/

templates/
    chat.html

tests/
    sample_queries.json

requirements.txt
.env.example
README.md
```

---

# Instalación

Crear entorno virtual:

```
python -m venv .venv
```

Activar entorno

Mac / Linux

```
source .venv/bin/activate
```

Windows

```
.venv\Scripts\activate
```

Instalar dependencias

```
pip install -r requirements.txt
```

---

# Configuración

Crear archivo `.env` basado en `.env.example`

Ejemplo:

```
OPENAI_API_KEY=your-key-here
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

LANGFUSE_PUBLIC_KEY=pk-lf-xxx
LANGFUSE_SECRET_KEY=sk-lf-xxx
LANGFUSE_HOST=https://cloud.langfuse.com

CHROMA_DIR=storage/chroma
TOP_K=4
CHUNK_SIZE=450
CHUNK_OVERLAP=90
```
------------------------------------------------------------------------

# Ejecutar el proyecto

Ejecutar con una consulta:

    python -m src.main --query "¿Cómo solicito días de vacaciones?"
    python -m src.main --query "How do I request vacation days?"

------------------------------------------------------------------------

# Ejemplo de ejecución

    ==============================
    MULTI AGENT SUPPORT ROUTER
    ==============================

    USER QUESTION:
    ¿Cómo solicito días de vacaciones?

    [Orchestrator] Classifying intent...
    [Orchestrator] Routed to: hr

    [HRAgent] Searching knowledge base...
    [HRAgent] Retriever found 4 relevant chunks
    [HRAgent] Sources used:
     - reimbursement_policy.txt
     - corporate_card_policy.txt

    [HRAgent] Generating answer with LLM...
    [HRAgent] Answer generated successfully

    ------------------------------
    FINAL ANSWER
    ------------------------------
    Para solicitar días de vacaciones, debes seguir estos pasos:

    1. **Presentar la solicitud**: Utiliza el portal de recursos humanos para enviar tu solicitud de vacaciones.
    2. **Plazo**: Asegúrate de hacerlo al menos diez días calendario antes del primer día de tu ausencia.
    3. **Revisión del gerente**: Tu gerente directo revisará la disponibilidad, la cobertura de carga de trabajo y las ausencias aprobadas en el calendario del equipo.
    4. **Validación de HR**: Recursos Humanos validará tu saldo de días de vacaciones y confirmará el cumplimiento de la política antes de cerrar la solicitud en el sistema.

    Recuerda que es importante utilizar el portal oficial para que haya un registro adecuado de las aprobaciones y los tiempos.

------------------------------------------------------------------------

# Levantar la API

El proyecto incluye una API basada en **FastAPI**.

Ejecutar:

```
uvicorn src.api:app --reload
```

Servidor disponible en:

```
http://127.0.0.1:8000
```

---

# Endpoints

Health check

```
GET /
```

Consulta al sistema

```
POST /ask
```

Ejemplo request

```
{
  "question": "Mi laptop no enciende"
}
```

Ejemplo response

```
{
  "domain": "it",
  "answer": "...",
  "sources": ["laptops_and_devices.md"],
  "retrieved_chunks": 5
}
```

---

# Swagger

FastAPI genera documentación automática:

```
http://127.0.0.1:8000/docs
```

---

# Interfaz Web (Chat)

El proyecto incluye una interfaz web tipo chat.

Archivo:

```
templates/chat.html
```

Para usarla:

1. Levantar la API

```
uvicorn src.api:app --reload
```

2. Abrir en el navegador

```
http://127.0.0.1:8000
```

El chat mostrará el pipeline del sistema:

```
🧠 Router analizando...
🔎 Buscando en base de conocimiento...
🤖 Generando respuesta...
```

Luego mostrará:

- Dominio al que fue derivada la consulta
- Cantidad de chunks recuperados
- Respuesta renderizada en Markdown

---

# Consultas de prueba

Archivo:

```
tests/sample_queries.json
```

Ejemplos:

- How do I reset my laptop password?
- How do I request vacation days?
- When are expense reimbursements processed?
- ¿Cómo restablezco la contraseña de mi ordenador portátil?
- ¿Cómo solicito días de vacaciones?
- ¿Cuándo se procesan los reembolsos de gastos?

---

# LangFuse

El proyecto utiliza **LangFuse** para observabilidad del sistema y trazabilidad de consultas.

---

# Notas

- No subir `.env` al repositorio
- No subir `storage/chroma`
- El vector store se genera automáticamente
- Python recomendado: **3.11 o 3.12**

---

# LangFuse
![alt text](image-1.png)

------------------------------------------------------------------------

# Conclusión

Este proyecto demuestra una arquitectura de **multi-agent routing con RAG**, donde distintos agentes especializados pueden responder consultas usando conocimiento interno.

También incluye:

- API REST con FastAPI
- Chat web para interactuar con los agentes
- Visualización del pipeline de decisión del sistema
