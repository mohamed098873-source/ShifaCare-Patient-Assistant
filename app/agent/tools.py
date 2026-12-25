from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.db.models.doctor import Doctor

from app.providers.embeddings.e5 import E5Embeddings
from app.providers.reranker import ClinicReranker
from app.services.retrieval import hybrid_search

from app.services.booking import (
    check_availability,
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
)


async def list_doctors():
    """Return all active doctors and their specialties."""

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Doctor).where(Doctor.is_active == True)
        )

        doctors = result.scalars().all()

        return [
            {
                "doctor_id": doctor.id,
                "name": doctor.name,
                "specialty": doctor.specialty,
            }
            for doctor in doctors
        ]


async def search_clinic_docs(
    question: str,
    limit: int = 6,
) -> list[str]:

    embedding_model = E5Embeddings()
    query_vector = embedding_model.embed_queries([question])[0]

    results = await hybrid_search(
        question,
        query_vector,
        limit=limit,
    )

    documents = [
        document.content
        for document, score in results
    ]

    reranker = ClinicReranker()
    reranked_results = reranker.rerank(
        question,
        documents,
    )

    return [
        document
        for document, score in reranked_results[:3]
    ]


async def check_appointment_availability(
    doctor_id: int,
    start_at,
    end_at,
) -> bool:
    return await check_availability(
        doctor_id,
        start_at,
        end_at,
    )


async def create_appointment(
    doctor_id: int,
    patient_name: str,
    patient_phone: str,
    start_at,
    end_at,
    confirmed: bool,
):
    if not confirmed:
        raise ValueError("Patient confirmation is required.")

    return await book_appointment(
        doctor_id,
        patient_name,
        patient_phone,
        start_at,
        end_at,
    )


async def cancel_patient_appointment(
    appointment_id: int,
    patient_phone: str,
    confirmed: bool,
):
    if not confirmed:
        raise ValueError("Patient confirmation is required.")

    return await cancel_appointment(
        appointment_id,
        patient_phone,
    )


async def reschedule_patient_appointment(
    appointment_id: int,
    patient_phone: str,
    new_start_at,
    new_end_at,
    confirmed: bool,
):
    if not confirmed:
        raise ValueError("Patient confirmation is required.")

    return await reschedule_appointment(
        appointment_id,
        patient_phone,
        new_start_at,
        new_end_at,
    )