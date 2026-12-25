from sqlalchemy import select, func

from app.db.session import AsyncSessionLocal
from app.db.models.document import ClinicDocument


async def semantic_search(
    query_vector: list[float],
    limit: int = 3,
):
    distance = ClinicDocument.embedding.cosine_distance(
        query_vector
    ).label("distance")

    statement = (
        select(ClinicDocument, distance)
        .order_by(distance)
        .limit(limit)
    )

    async with AsyncSessionLocal() as session:
        result = await session.execute(statement)
        return result.all()

async def keyword_search(
    query: str,
    limit: int = 3,
):
    search_vector = func.to_tsvector(
        "english",
        ClinicDocument.content,
    )

    search_query = func.plainto_tsquery(
        "english",
        query,
    )

    statement = (
        select(
            ClinicDocument,
            func.ts_rank(
                search_vector,
                search_query,
            ).label("rank"),
        )
        .where(search_vector.op("@@")(search_query))
        .order_by(func.ts_rank(search_vector, search_query).desc())
        .limit(limit)
    )

    async with AsyncSessionLocal() as session:
        result = await session.execute(statement)
        return result.all()

async def hybrid_search(
    query: str,
    query_vector: list[float],
    limit: int = 3,
    k: int = 60,
):
    semantic_results = await semantic_search(
        query_vector, limit=limit
    )

    keyword_results = await keyword_search(
        query, limit=limit
    )

    scores = {}

    # Semantic ranking
    for rank, (document, _) in enumerate(semantic_results, start=1):
        scores[document.id] = {
            "document": document,
            "score": 1 / (k + rank),
        }

    # Keyword ranking
    for rank, (document, _) in enumerate(keyword_results, start=1):
        if document.id not in scores:
            scores[document.id] = {
                "document": document,
                "score": 0,
            }

        scores[document.id]["score"] += 1 / (k + rank)

    ranked_results = sorted(
        scores.values(),
        key=lambda item: item["score"],
        reverse=True,
    )

    return [
        (item["document"], item["score"])
        for item in ranked_results[:limit]
    ]