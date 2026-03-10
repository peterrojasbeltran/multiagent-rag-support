from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader


def load_documents(folder: str | Path) -> List[Document]:
    folder = Path(folder)

    if not folder.exists():
        raise FileNotFoundError(f"Directory not found: '{folder}'")

    documents: List[Document] = []

    patterns = ["**/*.txt", "**/*.md"]

    for pattern in patterns:
        for file_path in folder.glob(pattern):
            loader = TextLoader(str(file_path), encoding="utf-8")
            docs = loader.load()

            for document in docs:
                source = document.metadata.get("source", str(file_path))
                source_path = Path(source)

                try:
                    document.metadata["relative_source"] = str(
                        source_path.relative_to(folder.parent.parent)
                    )
                except Exception:
                    document.metadata["relative_source"] = source_path.name

            documents.extend(docs)

    if not documents:
        raise ValueError(f"No supported documents were found in: {folder}")

    return documents