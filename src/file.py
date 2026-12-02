import json
from pathlib import Path
from .data_models import RagDataset


class File:
    def __init__(self, path: str, **kwargs: bool) -> None:
        self._path = Path(path)
        self._content = ""
        self._json = dict()

        if kwargs.get("json"):
            self._json = json.loads(self._path.read_text())
            self.dataset = RagDataset.model_validate(self._json)

    def __str__(self) -> str:
        return str(self._path)
