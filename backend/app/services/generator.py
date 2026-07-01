from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

_MODEL_NAME = "google/flan-t5-small"

tokenizer = None
model = None

FALLBACK_ANSWER = (
    "I could not find that information in the uploaded documents."
)


def load_model() -> None:
    global tokenizer, model

    if tokenizer is None or model is None:
        tokenizer = AutoTokenizer.from_pretrained(_MODEL_NAME)
        model = AutoModelForSeq2SeqLM.from_pretrained(_MODEL_NAME)


def generate_answer(question: str, context: str) -> str:
    load_model()

    clean_context = " ".join(context.split())

    prompt = (
        "Answer ONLY using the context below.\n"
        f"If the answer is not present, say exactly:\n"
        f'"{FALLBACK_ANSWER}"\n\n'
        f"Context:\n{clean_context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )

    outputs = model.generate(
        **inputs,
        max_new_tokens=64,
        num_beams=2,
        early_stopping=True,
    )

    answer = tokenizer.decode(
        outputs[0],
        skip_special_tokens=True,
    ).strip()

    if not answer:
        return FALLBACK_ANSWER

    if answer.lower() == clean_context.lower():
        return FALLBACK_ANSWER

    if FALLBACK_ANSWER.lower() in answer.lower():
        return FALLBACK_ANSWER

    return answer