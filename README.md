# Multi-Agent RAG Support Router

## Descripción

Este proyecto implementa un **sistema multi‑agente basado en RAG
(Retrieval Augmented Generation)** para enrutar y responder consultas
internas dentro de una empresa SaaS.

El sistema simula un escenario común en empresas donde los usuarios
realizan preguntas que pueden pertenecer a distintos dominios
organizacionales:

-   Recursos Humanos (HR)
-   Soporte Técnico (IT)
-   Finanzas (Finance)

Para resolver esto se implementa un **orquestador de agentes** que
identifica el dominio de la consulta y la redirige al agente
especializado correspondiente.

Cada agente utiliza **RAG sobre documentación interna** para generar
respuestas fundamentadas en la base de conocimiento.

------------------------------------------------------------------------

# Arquitectura del Sistema

Flujo general:

    Pregunta del usuario
            ↓
    Orchestrator (clasificación de dominio)
            ↓
    Agente especializado
            ↓
    Retriever (búsqueda en base documental)
            ↓
    Contexto recuperado
            ↓
    LLM genera respuesta final

Componentes principales:

**Orchestrator** - Clasifica la intención de la consulta - Determina el
dominio: HR, IT o Finance - Redirige al agente adecuado

**Agentes especializados** - HR Agent - IT Agent - Finance Agent

Cada agente: - consulta su propia base documental - recupera documentos
relevantes - genera la respuesta usando un modelo LLM

------------------------------------------------------------------------

# Estructura del Proyecto

    src/
        main.py
        orchestrator.py
        config.py

        agents/
            base_agent.py
            hr_agent.py
            it_agent.py
            finance_agent.py

        rag/
            loader.py
            vectorstore.py
            splitter.py
            retriever.py

        observability/
            langfuse_setup.py

    data/
        hr/
        it/
        finance/

    tests/
        sample_queries.json

    requirements.txt
    .env.example
    README.md

------------------------------------------------------------------------

# Instalación

Instalar dependencias:

    pip install -r requirements.txt

------------------------------------------------------------------------

# Configuración

Crear archivo `.env`:

    cp .env.example .env

Agregar tu API key:

    OPENAI_API_KEY=tu_api_key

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

# Consultas de prueba

Archivo:

    tests/sample_queries.json

Ejemplos:

-   How do I reset my laptop password?
-   How do I request vacation days?
-   When are expense reimbursements processed?
-   ¿Cómo restablezco la contraseña de mi ordenador portátil?
-   ¿Cómo solicito días de vacaciones?
-   ¿Cuándo se procesan los reembolsos de gastos?

------------------------------------------------------------------------

# LangFuse
![alt text](image.png)

------------------------------------------------------------------------

# Conclusión

Este proyecto demuestra una arquitectura básica de **multi‑agent routing
con RAG**, donde distintos agentes especializados pueden responder
consultas usando conocimiento interno.
