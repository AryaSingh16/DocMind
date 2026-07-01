from unittest.mock import patch

from app.services.generator import generate_answer


def test_generate_answer() -> None:
    answer = generate_answer(
        "Who is this?",
        "Hello This is Arya Singh",
    )

    assert isinstance(answer, str)
    assert len(answer) > 0