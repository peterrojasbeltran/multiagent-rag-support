from __future__ import annotations

from typing import Iterable


class ConsolePrinter:
    def banner(self) -> None:
        print("=" * 30)
        print("MULTI AGENT SUPPORT ROUTER")
        print("=" * 30)
        print()

    def question(self, question: str) -> None:
        print("USER QUESTION:")
        print(question)
        print()

    def log(self, actor: str, message: str) -> None:
        print(f"[{actor}] {message}")

    def blank(self) -> None:
        print()

    def sources(self, actor: str, sources: Iterable[str]) -> None:
        srcs = list(sources)
        if not srcs:
            self.log(actor, "Sources used: none")
            return

        self.log(actor, "Sources used:")
        for source in srcs:
            print(f" - {source}")

    def answer(self, text: str) -> None:
        print()
        print("-" * 30)
        print("FINAL ANSWER")
        print("-" * 30)
        print(text)
        print()

    def evaluation(self, score: float, rationale: str) -> None:
        print("-" * 30)
        print("EVALUATION")
        print("-" * 30)
        print(f"Quality score: {score:.1f}/10")
        print(rationale)
        print()
