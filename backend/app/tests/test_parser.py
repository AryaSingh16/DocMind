from pathlib import Path

from app.services.parser import parse_document


def test_parse_txt_file(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"

    file_path.write_text("Hello DocMind")

    result = parse_document(file_path)

    assert len(result) == 1
    assert result[0]["page"] == 1
    assert result[0]["text"] == "Hello DocMind"