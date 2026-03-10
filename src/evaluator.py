from __future__ import annotations

import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from src.config import settings
from src.observability.langfuse_client import langfuse_manager
from src.schemas import EvaluationResult


class ResponseEvaluator:
    def __init__(self) -> None:
        self.llm = ChatOpenAI(model=settings.chat_model, temperature=0)
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """
You are evaluating the quality of a support answer.
Score each dimension from 1 to 10:
- relevance
- completeness
- accuracy

Return valid JSON with this schema:
{
  "relevance": int,
  "completeness": int,
  "accuracy": int,
  "rationale": "short explanation"
}
""".strip(),
                ),
                (
                    "human",
                    """
Question:
{question}

Answer:
{answer}
""".strip(),
                ),
            ]
        )

    def evaluate(self, question: str, answer: str) -> EvaluationResult:
        with langfuse_manager.span("evaluation.run", input_data={"question": question, "answer": answer}):
            raw = (self.prompt | self.llm).invoke({"question": question, "answer": answer}).content
            data = json.loads(raw)
            score = round((data["relevance"] + data["completeness"] + data["accuracy"]) / 3, 1)
            result = EvaluationResult(
                score=score,
                relevance=int(data["relevance"]),
                completeness=int(data["completeness"]),
                accuracy=int(data["accuracy"]),
                rationale=data["rationale"],
            )
            langfuse_manager.score_current_trace(
                name="answer_quality",
                value=result.score,
                comment=result.rationale,
                metadata={
                    "relevance": result.relevance,
                    "completeness": result.completeness,
                    "accuracy": result.accuracy,
                },
            )
            return result
