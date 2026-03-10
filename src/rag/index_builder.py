from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


def build_vectorstore(
    docs: List[Document],
    domain: str,
    persist_base_dir: str = ".chroma",
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> Chroma:
    if not docs:
        raise ValueError(f"No documents loaded for domain: {domain}")

    persist_dir = Path(persist_base_dir) / domain
    persist_dir.mkdir(parents=True, exist_ok=True)

    embeddings = OpenAIEmbeddings()

    vectordb = Chroma(
        collection_name=f"{domain}_documents",
        embedding_function=embeddings,
        persist_directory=str(persist_dir),
    )

    try:
        existing = vectordb.get()
        if existing and existing.get("ids"):
            return vectordb
    except Exception:
        pass

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    chunks = splitter.split_documents(docs)

    if not chunks:
        raise ValueError(f"No chunks generated for domain: {domain}")

    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=f"{domain}_documents",
        persist_directory=str(persist_dir),
    )

    return vectordb