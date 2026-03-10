from typing import List, Dict, Any

from langfuse import observe
from langchain_openai import ChatOpenAI
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
import os


class BaseAgent:
    def __init__(self, name: str, domain: str, retriever) -> None:
        self.name = name
        self.domain = domain
        self.retriever = retriever
        self.llm = ChatOpenAI(
            model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
            temperature=0,
        )

        self.prompt = ChatPromptTemplate.from_template(
            """
        You are a specialized internal support agent for the {domain} domain.

        Your task is to answer the user's question using the retrieved internal context.

        Rules:
        - Base your answer primarily on the retrieved context.
        - If the context is directly relevant, provide a practical and useful answer.
        - If the context is partially relevant, give the best possible guidance based on that context and clearly mention any limitation.
        - Only say that the information is not available if the retrieved context is clearly unrelated to the question.
        - Keep the answer concise and actionable.
        - Reply in the same language as the user's question.

        User question:
        {question}

        Retrieved context:
        {context}
        """
        )

    @observe(name="agent-retrieval", as_type="retriever")
    def retrieve(self, question: str) -> List[Document]:
        print(f"[{self.name}] Searching knowledge base...")
        documents = self.retriever.invoke(question)
        print(f"[{self.name}] Retriever found {len(documents)} relevant chunks")
        return documents

    def _extract_sources(self, documents: List[Document]) -> List[str]:
        sources = []
        seen = set()

        for doc in documents:
            source = doc.metadata.get("source", "unknown_source")
            if source not in seen:
                seen.add(source)
                sources.append(source)

        return sources

    def _format_context(self, documents: List[Document]) -> str:
        chunks = []

        for index, doc in enumerate(documents, start=1):
            chunks.append(f"[Chunk {index}]\n{doc.page_content}")

        return "\n\n".join(chunks)

    @observe(name="agent-generation", as_type="generation")
    def generate_answer(self, question: str, documents: List[Document]) -> str:
        print(f"[{self.name}] Generating answer with LLM...")

        context = self._format_context(documents)
        chain = self.prompt | self.llm
        response = chain.invoke(
            {
                "domain": self.domain.upper(),
                "question": question,
                "context": context,
            }
        )

        answer = response.content.strip()
        print(f"[{self.name}] Answer generated successfully")
        return answer

    @observe(name="domain-agent-run", as_type="agent")
    def run(self, question: str) -> Dict[str, Any]:
        documents = self.retrieve(question)
        sources = self._extract_sources(documents)

        if sources:
            print(f"[{self.name}] Sources used:")
            for source in sources:
                print(f" - {source}")

        answer = self.generate_answer(question, documents)

        return {
            "answer": answer,
            "sources": sources,
            "retrieved_count": len(documents),
        }