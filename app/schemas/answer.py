from pydantic import BaseModel, Field


class AnswerResponse(BaseModel):
    answer: str = Field(
        description="The answer to the patient's question."
    )

    sources: list[int] = Field(
        description="IDs of the documents used."
    )

    is_answered: bool = Field(
        description="Whether the question was answered using the documents."
    )