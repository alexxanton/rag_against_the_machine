import bm25s
import Stemmer
from tqdm import tqdm
from pathlib import Path
from typing import TypedDict
from .file import File
from .rules import py_rules, md_rules
from .pipeline_step import PipelineStep

from chonkie import (
    Chunk,
    CodeChunker,
    RecursiveChunker,
    OverlapRefinery
)


class ChunkDict(TypedDict):
    """Defines the chunk dictionary structure."""
    text: str
    start_index: int
    end_index: int
    file_path: str


class Index(PipelineStep):
    """Loads the corpus to split it into chunks and indexes them."""

    def __init__(self, max_chunk_size: int) -> None:
        """Initialize the index class."""
        self.max_chunk_size = max_chunk_size

    def _load_corpus(self) -> list[Path]:
        """Load all the python and markdown files."""
        files = [
            f for f in Path("data/raw").rglob("*")
            if f.suffix in {".py", ".md"}
        ]
        return files

    def _store_chunks(
        self, chunks: list[Chunk], file: Path
    ) -> list[ChunkDict]:
        """Store the chunks into a list."""
        stored_chunks: list[ChunkDict] = []

        for chunk in chunks:
            stored_chunks.append({
                "text": chunk.text,
                "file_path": str(file),
                #"file_type": file.suffix,
                "start_index": chunk.start_index,
                "end_index": chunk.end_index,
            })
        return stored_chunks

    def _create_chunks(self, files: list[Path]) -> list[ChunkDict]:
        """Split the files to create the chunks."""
        py_chunker = RecursiveChunker(
            rules=py_rules, chunk_size=self.max_chunk_size
        )

        md_chunker = RecursiveChunker(
            rules=md_rules, chunk_size=self.max_chunk_size
        )

        overlap_refinery = OverlapRefinery(
            tokenizer="character",
            context_size=0.2,
            method="justified",
            merge=True
        )

        stored_chunks = []

        for file in tqdm(files, desc="Chunking", unit="file"):
            chunker = py_chunker if file.suffix == ".py" else md_chunker
            chunks = chunker.chunk(file.read_text())
            chunks = overlap_refinery(chunks)
            for chunk in chunks:
                if chunk.end_index - chunk.start_index > self.max_chunk_size:
                    #chunk.text = chunk.text[0:self.max_chunk_size]
                    chunk.end_index = chunk.start_index + self.max_chunk_size

            stored_chunks.extend(self._store_chunks(chunks, file))

        return stored_chunks

    def _index(self, chunks: list[ChunkDict]) -> None:
        """Index the chunks."""
        stemmer = Stemmer.Stemmer("english")
        corpus_texts = [record["text"] for record in chunks]
        corpus_tokens = bm25s.tokenize(
            corpus_texts, stopwords="en", stemmer=stemmer
        )

        retriever = bm25s.BM25()
        retriever.index(corpus_tokens)
        retriever.save("data/processed/", corpus=chunks)

    def execute(self) -> None:
        """Execute chunking and indexing."""
        if not self._is_valid("max_chunk_size", int):
            return
        files = self._load_corpus()
        chunks = self._create_chunks(files)
        if not chunks:
            print("Couldn't generate the chunks.")
            return
        self._index(chunks)
