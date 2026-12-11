import json
from pathlib import Path
from pydantic import BaseModel
from typing import Any
from .data_models import RagDataset, StudentSearchResults


class File:
    def __init__(
        self,
        path: str,
        results: dict[Any, Any] = dict(),
        **kwargs: bool
    ) -> None:
        """Initialize the file class."""
        self._content = ""
        self._path = Path(path)
        self._json = dict()

        self._dataset = RagDataset.model_validate(
            {"rag_questions": []}
        )
        self._results = StudentSearchResults.model_validate(
            {"search_results": [], "k": 0}
        )

        if results:
            self._results = StudentSearchResults.model_validate(results)

        if kwargs.get("json"):
            if self._path.exists():
                self._json = json.loads(self._path.read_text())
                self._dataset = RagDataset.model_validate(self._json)

    def __str__(self) -> str:
        #print(self._path.name)
        return str(self._path.name)

    def get(self) -> list[tuple[str, str]]:
        return [
            (q_id[1], q[1])
            for q_id, q in self._dataset.rag_questions
            if len(q[1]) != 0
        ]

    def save(self, name: str) -> None:
        print(name)
        save_file = self._path / name
        save_file.parent.mkdir(parents=True, exist_ok=True)
        save_file.write_text(self._results.json())
