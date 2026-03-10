from langfuse import observe
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import os

class Orchestrator:
    def __init__(self) -> None:
        self.llm = ChatOpenAI(
            model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
            temperature=0,
        )

        self.prompt = ChatPromptTemplate.from_template(
            """
You are a routing agent for an internal SaaS support system.

Classify the user question into exactly one of these domains:
- HR
- IT
- FINANCE
- UNKNOWN

Guidance:
- HR: leave, payroll, benefits, onboarding, reviews, remote work policies
- IT: laptops, keyboard, mouse, devices, login, password, software, VPN, wifi, email, technical support
- FINANCE: reimbursements, invoices, purchase requests, budgets, expenses, cards

Examples:
Question: How do I request vacation days?
Answer: HR

Question: My laptop does not turn on
Answer: IT

Question: How do I type accents on my keyboard?
Answer: IT

Question: When are reimbursements processed?
Answer: FINANCE

Return only one label and nothing else.

Question:
{question}
"""
        )

    def _keyword_route(self, question: str) -> str | None:
        q = question.lower()

        it_keywords = [
            "laptop", "portátil", "mouse", "teclado", "keyboard", "vpn",
            "wifi", "network", "correo", "email", "login", "password",
            "pantalla", "usb", "software", "app", "sistema", "computadora",
            "pc", "monitor", "acento", "acento", "letras", "bluetooth",
            "internet", "impresora", "printer"
        ]

        hr_keywords = [
            "vacaciones", "permiso", "beneficios", "benefits", "payroll",
            "salario", "licencia", "onboarding", "evaluación", "desempeño",
            "leave", "time off", "parental", "remote work"
        ]

        finance_keywords = [
            "reembolso", "reembolsos", "expense", "expenses", "invoice",
            "factura", "budget", "presupuesto", "compra", "purchase",
            "corporate card", "gasto", "gastos", "travel"
        ]

        if any(word in q for word in it_keywords):
            return "it"

        if any(word in q for word in hr_keywords):
            return "hr"

        if any(word in q for word in finance_keywords):
            return "finance"

        return None

    @observe(name="orchestrator-route", as_type="chain")
    def route(self, question: str) -> str:
        print("[Orchestrator] Classifying intent...")

        keyword_result = self._keyword_route(question)
        if keyword_result:
            print(f"[Orchestrator] Routed by keyword rule to: {keyword_result}")
            return keyword_result

        chain = self.prompt | self.llm
        response = chain.invoke({"question": question})

        raw_label = response.content.strip().upper()

        if raw_label == "HR":
            domain = "hr"
        elif raw_label == "IT":
            domain = "it"
        elif raw_label == "FINANCE":
            domain = "finance"
        else:
            domain = "unknown"

        print(f"[Orchestrator] Routed to: {domain}")
        return domain