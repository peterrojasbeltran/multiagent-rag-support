from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RetrievalResult:
    documents: list[Any]
    sources: list[str]


@dataclass
class AgentResponse:
    domain: str
    answer: str
    sources: list[str] = field(default_factory=list)
    retrieved_chunks: int = 0


@dataclass
class EvaluationResult:
    score: float
    relevance: int
    completeness: int
    accuracy: int
    rationale: str
