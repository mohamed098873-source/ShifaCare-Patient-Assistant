from sentence_transformers import SentenceTransformer


class E5Embeddings:

    QUERY_PREFIX = "query: "
    PASSAGE_PREFIX = "passage: "

    def __init__(self):
        self.model = SentenceTransformer(
            "intfloat/multilingual-e5-small",
            device="cpu"
        )

        self.dimension = self.model.get_embedding_dimension()

    def embed_queries(self, texts: list[str]) -> list[list[float]]:
        prepared_texts = [
            self.QUERY_PREFIX + text for text in texts
        ]

        return self._embed(prepared_texts)

    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        prepared_texts = [
            self.PASSAGE_PREFIX + text for text in texts
        ]

        return self._embed(prepared_texts)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(
            texts,
            normalize_embeddings=True
        )

        return vectors.tolist()