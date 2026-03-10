from langfuse import observe
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class Orchestrator:
    def __init__(self) -> None:
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0,
        )

        self.prompt = ChatPromptTemplate.from_template(
            """
You are a routing agent for an internal SaaS support system.

Classify the user question into exactly one of these domains:
- HR
- IT
- FINANCE

Rules:
- Return only one label.
- Do not explain your answer.
- If the question is ambiguous, return the closest domain.
- If it does not fit any domain, return UNKNOWN.

Question:
{question}
"""
        )

    @observe(name="orchestrator-route", as_type="chain")
    def route(self, question: str) -> str:
        print("[Orchestrator] Classifying intent...")

        chain = self.prompt | self.llm
        response = chain.invoke({"question": question})

        raw_label = response.content.strip().upper()

        if "HR" == raw_label:
            domain = "hr"
        elif "IT" == raw_label:
            domain = "it"
        elif "FINANCE" == raw_label:
            domain = "finance"
        else:
            domain = "unknown"

        print(f"[Orchestrator] Routed to: {domain}")
        return domain