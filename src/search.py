import bm25s
from typing import Optional, Any
from .file import File
from .pipeline_step import PipelineStep
import Stemmer


class Search(PipelineStep):
    """Retrieves the indexed sources to perform queries."""

    def __init__(self, k: int, query: Optional[str] = None) -> None:
        """Initialize the search class."""
        self.k = k
        self.query = query or ""
        self._retriever = self._load_retriever()

    def _load_retriever(self) -> bm25s.BM25 | None:
        try:
            retriever = bm25s.BM25.load("data/processed/", load_corpus=True)
            return retriever
        except FileNotFoundError as e:
            print(e)
            return None

    def execute(self) -> None:
        """Execute a single query and print the output."""
        if (
            not self._is_valid("query", str)
            or not self._is_valid("k", int)
            or self._retriever is None
        ):
            return

        query_tokens = bm25s.tokenize(self.query, stopwords="en")
        results, scores = self._retriever.retrieve(query_tokens, k=self.k)

        for doc, score in zip(results[0], scores[0]):
            print(
                f"[{float(score):.2f}] "
                f"{doc['file_path']} ({doc['start_index']}:{doc['end_index']})"
            )
            print(doc["text"][:150], "...\n")

    def execute_dataset(self, dataset_path: str, save_directory: str) -> None:
        """Execute queries on a dataset and save the output into a JSON."""
        if (not self._is_valid("k", int) or self._retriever is None):
            return
        stemmer = Stemmer.Stemmer("english")

        dataset = File(dataset_path, json=True)
        res: dict[str, Any] = {"search_results": [], "k": self.k}
        for question_id, query in dataset.get():
            query_tokens = bm25s.tokenize(query, stopwords="en", stemmer=stemmer)
            results, scores = self._retriever.retrieve(query_tokens, k=self.k)
            #print(results[0], scores)
            #return
            res["search_results"].append({
                "question_id": question_id,
                "question": query,
                "retrieved_sources": [{
                    "file_path": r["file_path"],
                    "first_character_index": r["start_index"],
                    "last_character_index": r["end_index"]
                } for r in results[0]]
            })
        search_results = File(save_directory, res)
        search_results.save(str(dataset))
