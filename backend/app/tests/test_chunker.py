from app.services.chunker import chunk_text


def test_chunk_text_with_overlap() -> None:
    text = "ABCDEFGHIJ"

    chunks = chunk_text(
        text,
        chunk_size=4,
        overlap=1,
    )

    assert chunks == [
        "ABCD",
        "DEFG",
        "GHIJ",
        "J",
    ]