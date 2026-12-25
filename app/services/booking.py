from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.db.models.doctor import Doctor
from app.db.models.appointment import Appointment
from app.db.models.doctor_schedule import DoctorSchedule
from app.db.models.holiday import Holiday

from zoneinfo import ZoneInfo

CAIRO_TZ = ZoneInfo("Africa/Cairo")

def normalize_cairo_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("Datetime must include a timezone.")

    return value.astimezone(CAIRO_TZ)


async def _check_availability(
    session: AsyncSession,
    doctor_id: int,
    start_at: datetime,
    end_at: datetime,
) -> bool:

    start_at = normalize_cairo_datetime(start_at)
    end_at = normalize_cairo_datetime(end_at)

    # باقي كود الدالة كما هو

    if start_at >= end_at:
        return False

    if start_at.date() != end_at.date():
        return False

    doctor = await session.get(Doctor, doctor_id)

    if not doctor or not doctor.is_active:
        return False

    schedule_query = select(DoctorSchedule).where(
        DoctorSchedule.doctor_id == doctor_id,
        DoctorSchedule.weekday == start_at.weekday(),
        DoctorSchedule.is_active.is_(True),
    )

    result = await session.execute(schedule_query)
    schedule = result.scalar_one_or_none()

    if not schedule:
        return False

    if (
        start_at.time() < schedule.start_time
        or end_at.time() > schedule.end_time
    ):
        return False

    holiday_query = select(Holiday).where(
        Holiday.holiday_date == start_at.date(),
        (
            (Holiday.doctor_id == doctor_id)
            | (Holiday.doctor_id.is_(None))
        ),
    )

    result = await session.execute(holiday_query)

    if result.scalar_one_or_none():
        return False

    appointment_query = select(Appointment).where(
        Appointment.doctor_id == doctor_id,
        Appointment.status == "booked",
        Appointment.start_at < end_at,
        Appointment.end_at > start_at,
    )

    result = await session.execute(appointment_query)

    return result.scalar_one_or_none() is None


async def check_availability(
    doctor_id: int,
    start_at: datetime,
    end_at: datetime,
) -> bool:

    async with AsyncSessionLocal() as session:
        return await _check_availability(
            session,
            doctor_id,
            start_at,
            end_at,
        )


async def book_appointment(
    doctor_id: int,
    patient_name: str,
    patient_phone: str,
    start_at: datetime,
    end_at: datetime,
) -> Appointment:

    async with AsyncSessionLocal() as session:
        async with session.begin():

            # Lock the doctor row to serialize booking attempts
            doctor_query = (
                select(Doctor)
                .where(Doctor.id == doctor_id)
                .with_for_update()
            )

            result = await session.execute(doctor_query)
            doctor = result.scalar_one_or_none()

            if not doctor or not doctor.is_active:
                raise ValueError("Doctor is not available.")

            is_available = await _check_availability(
                session,
                doctor_id,
                start_at,
                end_at,
            )

            if not is_available:
                raise ValueError("The requested time is not available.")

            appointment = Appointment(
                doctor_id=doctor_id,
                patient_name=patient_name,
                patient_phone=patient_phone,
                start_at=start_at,
                end_at=end_at,
                status="booked",
            )

            session.add(appointment)
            await session.flush()

        return appointment

async def cancel_appointment(
    appointment_id: int,
    patient_phone: str,
) -> bool:

    async with AsyncSessionLocal() as session:
        async with session.begin():

            query = (
                select(Appointment)
                .where(Appointment.id == appointment_id)
                .with_for_update()
            )

            result = await session.execute(query)
            appointment = result.scalar_one_or_none()

            if not appointment:
                return False

            if appointment.patient_phone != patient_phone:
                return False

            if appointment.status != "booked":
                return False

            appointment.status = "cancelled"

        return True

async def reschedule_appointment(
    appointment_id: int,
    patient_phone: str,
    new_start_at: datetime,
    new_end_at: datetime,
) -> Appointment:

    async with AsyncSessionLocal() as session:
        async with session.begin():

            # Lock the existing appointment
            appointment_query = (
                select(Appointment)
                .where(Appointment.id == appointment_id)
                .with_for_update()
            )

            result = await session.execute(appointment_query)
            appointment = result.scalar_one_or_none()

            if not appointment:
                raise ValueError("Appointment not found.")

            if appointment.patient_phone != patient_phone:
                raise ValueError("Patient information does not match.")

            if appointment.status != "booked":
                raise ValueError("Appointment is not active.")

            # Lock the doctor to protect the new time slot
            doctor_query = (
                select(Doctor)
                .where(Doctor.id == appointment.doctor_id)
                .with_for_update()
            )

            await session.execute(doctor_query)

            # Temporarily exclude the current appointment
            old_start_at = appointment.start_at
            old_end_at = appointment.end_at

            appointment.status = "rescheduling"

            is_available = await _check_availability(
                session,
                appointment.doctor_id,
                new_start_at,
                new_end_at,
            )

            if not is_available:
                raise ValueError("The new time is not available.")

            appointment.start_at = new_start_at
            appointment.end_at = new_end_at
            appointment.status = "booked"

        return appointment

