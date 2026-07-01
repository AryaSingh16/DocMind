from pathlib import Path

import re
import fitz


def parse_document(file_path: Path) -> list[dict]:
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        doc = fitz.open(file_path)

        return [
            {
                "page": page.number + 1,
                "text": re.sub(r"\s+", " ", page.get_text()).strip(),
            }
            for page in doc
        ]

    if suffix == ".txt":
        return [
            {
                "page": 1,
                "text": re.sub(r"\s+", " ", file_path.read_text(encoding="utf-8")).strip(),
            }
        ]

    raise ValueError(f"Unsupported file type: {suffix}")