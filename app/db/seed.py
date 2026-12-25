import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.db.models.doctor import Doctor
from app.db.models.doctor_schedule import DoctorSchedule


async def seed_database():
    async with AsyncSessionLocal() as session:

        doctors_data = [
            {"name": "Dr. Lina Mostafa", "specialty": "Family Medicine"},
            {"name": "Dr. Youssef Adel", "specialty": "Pediatrics"},
            {"name": "Dr. Nada Ibrahim", "specialty": "Dermatology"},
            {"name": "Dr. Karim Samir", "specialty": "Dentistry"},
            {"name": "Dr. Hala Nabil", "specialty": "Neurology"},
        ]

        for doctor_data in doctors_data:
            result = await session.execute(
                select(Doctor).where(
                    Doctor.name == doctor_data["name"]
                )
            )

            doctor = result.scalar_one_or_none()

            if doctor is None:
                doctor = Doctor(
                    name=doctor_data["name"],
                    specialty=doctor_data["specialty"],
                    is_active=True,
                )
                session.add(doctor)
                await session.flush()

            schedules = [
                (6, "09:00", "14:00"),
                (0, "09:00", "14:00"),
                (1, "09:00", "14:00"),
                (2, "09:00", "14:00"),
                (3, "09:00", "14:00"),
                (4, "09:00", "14:00"),
            ]

            for weekday, start_time, end_time in schedules:
                existing = await session.execute(
                    select(DoctorSchedule).where(
                        DoctorSchedule.doctor_id == doctor.id,
                        DoctorSchedule.weekday == weekday,
                    )
                )

                if existing.scalar_one_or_none() is None:
                    from datetime import time

                    session.add(
                        DoctorSchedule(
                            doctor_id=doctor.id,
                            weekday=weekday,
                            start_time=time.fromisoformat(start_time),
                            end_time=time.fromisoformat(end_time),
                            is_active=True,
                        )
                    )

        await session.commit()

    print("ShifaCare sample records are ready.")


async def main():
    await seed_database()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())