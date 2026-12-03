import bm25s
from tqdm import tqdm
from pathlib import Path
from typing import TypedDict
from .file import File
from .pipeline_step import PipelineStep
import Stemmer

from chonkie import (
    Chunk,
    CodeChunker,
    RecursiveChunker,
    RecursiveRules,
    RecursiveLevel
)


class ChunkDict(TypedDict):
    """Defines the chunk dictionary structure."""
    text: str
    start_index: int
    end_index: int
    file_path: str


class Index(PipelineStep):
    """Loads the corpus to split it into chunks and indexes them."""

    py_rules = RecursiveRules(
        levels=[
            RecursiveLevel(delimiters=["\nclass ", "\ndef ", "\nasync def "], include_delim="next"),
            RecursiveLevel(delimiters=["\n    def ", "\n    async def "], include_delim="next"),
            RecursiveLevel(delimiters=["\n\n"]),
            RecursiveLevel(delimiters=["\n"]),
            RecursiveLevel(whitespace=True),
        ]
    )

    md_rules = RecursiveRules(
        levels=[
            RecursiveLevel(
                delimiters=[
                    "\n# ", "\n## ", "\n### ",
                    "\n#### ", "\n##### ", "\n###### "
                ],
                include_delim="next"
            ),
            RecursiveLevel(delimiters=["\n\n"]),
            RecursiveLevel(delimiters=["\n"]),
            RecursiveLevel(
                delimiters=[". ", "! ", "? "],
                include_delim="prev"
            ),
            RecursiveLevel(whitespace=True),
        ]
    )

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
            rules=self.py_rules, chunk_size=self.max_chunk_size, tokenizer="character"
        )

        md_chunker = RecursiveChunker(
            rules=self.md_rules, chunk_size=self.max_chunk_size#, tokenizer="character"
        )

        stored_chunks = []

        for file in tqdm(files, desc="Chunking", unit="file"):
            chunker = py_chunker if file.suffix == ".py" else md_chunker
            chunks = chunker.chunk(file.read_text())

            stored_chunks.extend(self._store_chunks(chunks, file))

        return stored_chunks

    def _index(self, chunks: list[ChunkDict]) -> None:
        """Index the chunks."""
        stemmer = Stemmer.Stemmer("english")
        corpus_texts = [record["text"] for record in chunks]
        corpus_tokens = bm25s.tokenize(corpus_texts, stopwords="en", stemmer=stemmer)

        retriever = bm25s.BM25()
        retriever.index(corpus_tokens)
        retriever.save("data/processed/", corpus=chunks)

    def execute(self) -> None:
        """Execute chunking and indexing."""
        if not self._is_valid("max_chunk_size", int):
            return
        files = self._load_corpus()
        chunks = self._create_chunks(files)
        self._index(chunks)
