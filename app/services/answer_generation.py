import json

from app.providers.llm import ask_llm
from app.schemas.answer import AnswerResponse


SYSTEM_PROMPT = """
You are an assistant for ShifaCare Medical Center.

Answer using only the provided clinic documents.

Rules:
1. Never invent clinic information.
2. If the answer is unavailable, say so.
3. Respond in the user's language.
4. Never provide medical diagnoses or treatments.
5. Be polite and concise.
6. Return valid JSON only, without Markdown code blocks.

Return this structure:
{
    "answer": "Your answer",
    "sources": [1],
    "is_answered": true
}
"""


def clean_json_response(response: str) -> str:
    response = response.strip()

    if response.startswith("```json"):
        response = response[len("```json"):]

    elif response.startswith("```"):
        response = response[len("```"):]

    if response.endswith("```"):
        response = response[:-3]

    return response.strip()


async def generate_grounded_answer(
    question: str,
    documents: list[str],
) -> AnswerResponse:

    context = "\n\n".join(
        f"[{index}] {document}"
        for index, document in enumerate(documents, start=1)
    )

    prompt = f"""
{SYSTEM_PROMPT}

Clinic Documents:
{context}

Patient Question:
{question}
"""

    response = await ask_llm(prompt)
    cleaned_response = clean_json_response(response)

    answer_data = json.loads(cleaned_response)
    result = AnswerResponse.model_validate(answer_data)

    # Validate source references
    valid_sources = list(range(1, len(documents) + 1))

    result.sources = [
        source
        for source in result.sources
        if source in valid_sources
    ]

    return result