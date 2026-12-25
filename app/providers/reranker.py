from sentence_transformers import CrossEncoder


class ClinicReranker:

    def __init__(self):
        self.model = CrossEncoder(
            "Horizon-Labs/multilingual-reranker-small",
            device="cpu",
        )

    def rerank(
        self,
        query: str,
        documents: list[str],
    ) -> list[tuple[str, float]]:

        pairs = [
            [query, document]
            for document in documents
        ]

        scores = self.model.predict(pairs)

        results = list(zip(documents, scores))

        return sorted(
            results,
            key=lambda item: float(item[1]),
            reverse=True,
        )