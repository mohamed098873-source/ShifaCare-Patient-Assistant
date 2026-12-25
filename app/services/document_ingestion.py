import fitz

from sqlalchemy import delete

from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.db.models.document import ClinicDocument
from app.providers.embeddings.e5 import E5Embeddings
from app.services.cleaning import clean_text
from app.services.chunking import chunk_text


def extract_text(file_path):
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        with fitz.open(file_path) as pdf:
            pages = [
                page.get_text()
                for page in pdf
            ]

        return "\n\n".join(pages)

    if suffix in [".md", ".txt"]:
        return file_path.read_text(encoding="utf-8")

    raise ValueError(f"Unsupported file format: {suffix}")


async def ingest_clinic_documents():
    settings = get_settings()

    file_path = settings.CLINIC_INFO_PATH

    text = extract_text(file_path)

    if not text.strip():
        raise ValueError("No text found in the document.")

    cleaned_text = clean_text(text)

    chunks = chunk_text(
        cleaned_text,
        size=300,
        overlap=50,
    )

    embedding_model = E5Embeddings()
    embeddings = embedding_model.embed_passages(chunks)

    async with AsyncSessionLocal() as session:
        async with session.begin():

            await session.execute(delete(ClinicDocument))

            documents = [
                ClinicDocument(
                    content=chunk,
                    embedding=embedding,
                )
                for chunk, embedding in zip(chunks, embeddings)
            ]

            session.add_all(documents)

    print(f"Successfully ingested {len(chunks)} chunks.")

