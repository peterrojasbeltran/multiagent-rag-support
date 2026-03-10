import argparse
import os

from dotenv import load_dotenv
from langfuse import get_client, observe

from src.orchestrator import Orchestrator
from src.rag.loaders import load_documents
from src.rag.index_builder import build_vectorstore
from src.agents.base_agent import BaseAgent
from pathlib import Path

load_dotenv()

langfuse = get_client()


def build_agent(domain: str) -> BaseAgent:
    project_root = Path(__file__).resolve().parent.parent

    data_paths = {
        "hr": project_root / "data" / "hr_docs",
        "it": project_root / "data" / "tech_docs",
        "finance": project_root / "data" / "finance_docs",
    }

    agent_names = {
        "hr": "HRAgent",
        "it": "ITAgent",
        "finance": "FinanceAgent",
    }

    folder = data_paths[domain]

    docs = load_documents(str(folder))
    vectordb = build_vectorstore(docs, domain=domain)
    top_k = int(os.getenv("TOP_K", 4))
    retriever = vectordb.as_retriever(search_kwargs={"k": top_k})

    return BaseAgent(
        name=agent_names[domain],
        domain=domain,
        retriever=retriever,
    )


@observe(name="multi-agent-support-router", as_type="chain")
def process_question(question: str) -> dict:
    print("=" * 30)
    print("MULTI AGENT SUPPORT ROUTER")
    print("=" * 30)
    print()
    print("USER QUESTION:")
    print(question)
    print()

    orchestrator = Orchestrator()
    domain = orchestrator.route(question)

    if domain == "unknown":
        print("[Orchestrator] Routed to: unknown")
        return {
            "domain": "unknown",
            "answer": "I could not determine the correct domain for this question.",
            "sources": [],
            "retrieved_count": 0,
        }

    agent = build_agent(domain)
    result = agent.run(question)

    print()
    print("-" * 30)
    print("FINAL ANSWER")
    print("-" * 30)
    print(result["answer"])

    return {
        "domain": domain,
        "answer": result["answer"],
        "sources": result["sources"],
        "retrieved_count": result["retrieved_count"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True, help="User question")
    args = parser.parse_args()

    print(f"[System] OPENAI_API_KEY loaded: {bool(os.getenv('OPENAI_API_KEY'))}")
    print(f"[System] LANGFUSE_PUBLIC_KEY loaded: {bool(os.getenv('LANGFUSE_PUBLIC_KEY'))}")
    print(f"[System] LANGFUSE_SECRET_KEY loaded: {bool(os.getenv('LANGFUSE_SECRET_KEY'))}")
    print()

    try:
        process_question(args.query)
    except Exception as exc:
        print()
        print("[System] Execution failed")
        print(f"[System] Error: {exc}")
        raise
    finally:
        try:
            langfuse.flush()
        except Exception:
            pass


if __name__ == "__main__":
    main()