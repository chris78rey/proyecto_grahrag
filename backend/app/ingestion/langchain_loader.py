"""Carga y fragmentación de documentos con LangChain (componente api-orquestacion.langchain)."""
from langchain_text_splitters import RecursiveCharacterTextSplitter


class DocumentChunk:
    def __init__(self, text: str, metadata: dict[str, object]) -> None:
        self.text = text
        self.metadata = metadata


class Chunker:
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 80) -> None:
        self._splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def chunk_text(self, text: str, metadata: dict[str, object]) -> list[DocumentChunk]:
        pieces = self._splitter.split_text(text)
        return [DocumentChunk(piece, {**metadata, "chunk_index": i}) for i, piece in enumerate(pieces)]
