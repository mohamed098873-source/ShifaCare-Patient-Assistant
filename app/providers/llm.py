import logging

from openai import AsyncOpenAI, OpenAIError

from app.core.config import get_settings
from app.core.errors import LLMUnavailableError


logger = logging.getLogger(__name__)

settings = get_settings()

client = AsyncOpenAI(
    base_url=settings.LLM_BASE_URL,
    api_key=settings.LLM_API_KEY.get_secret_value(),
    timeout=settings.LLM_TIMEOUT_SECONDS,
)


async def ask_llm(message: str) -> str:
    try:
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "user", "content": message}
            ],
        )

        return response.choices[0].message.content or ""

    except OpenAIError as error:
        logger.exception("LLM request failed")

        print("\nPROVIDER ERROR DETAILS:")
        print(str(error))

        if hasattr(error, "response"):
            print("HTTP STATUS:", error.response.status_code)
            print("RESPONSE BODY:", error.response.text)

        raise LLMUnavailableError(
            "The AI assistant is temporarily unavailable."
        ) from error

async def ask_llm_with_tools(
    messages: list,
    tools: list,
):
    try:
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        return response.choices[0].message

    except OpenAIError as error:
        logger.exception("LLM tool calling failed")

        print("\nPROVIDER ERROR DETAILS:")
        print(str(error))

        if hasattr(error, "response"):
            print("HTTP STATUS:", error.response.status_code)
            print("RESPONSE BODY:", error.response.text)

        raise LLMUnavailableError(
            "The AI assistant is temporarily unavailable."
        ) from error

async def close_llm_client() -> None:
    await client.close()