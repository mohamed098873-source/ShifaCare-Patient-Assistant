from app.providers.embeddings.e5 import E5Embeddings
from app.services.retrieval import hybrid_search
from app.services.answer_generation import generate_grounded_answer


async def chat_with_user(message: str) -> str:
    # 1. Convert user question into embedding
    embedding_model = E5Embeddings()
    query_vector = embedding_model.embed_queries([message])[0]

    # 2. Retrieve relevant clinic documents
    search_results = await hybrid_search(
        query=message,
        query_vector=query_vector,
        limit=3,
    )

    # 3. Extract document content
    documents = [
        document.content
        for document, score in search_results
    ]

    # 4. Generate grounded answer
    result = await generate_grounded_answer(
        question=message,
        documents=documents,
    )

    return result.answer
