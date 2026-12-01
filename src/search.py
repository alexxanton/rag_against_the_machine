import bm25s
from .pipeline_step import PipelineStep
from typing import Optional


class Search(PipelineStep):
    """Retrieves the indexed sources to perform queries."""

    def __init__(self, k: int, query: Optional[str] = None) -> None:
        """Initialize the search class."""
        self.k = k
        self.query = query or ""

    def execute(self) -> None:
        """Execute a single query and print the output."""
        if not self._is_valid("query", str):
            return
        if not self._is_valid("k", int):
            return

    def execute_dataset(self, dataset_path: str, save_directory: str) -> None:
        """Execute queries on a dataset and save the output into a JSON."""
        if not self._is_valid("k", int):
            return

        try:
            retriever = bm25s.BM25.load("data/processed/", load_corpus=True)
        except FileNotFoundError as e:
            print(e)
            return

        query = "authentication middleware"

        query_tokens = bm25s.tokenize(query, stopwords="en")
        results, scores = retriever.retrieve(query_tokens, k=self.k)

        for doc, score in zip(results[0], scores[0]):
            print(
                f"[{float(score):.2f}] "
                f"{doc['file_path']} ({doc['start_index']}:{doc['end_index']})"
            )
            print(doc["text"][:150], "...\n")
