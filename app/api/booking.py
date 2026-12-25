from fastapi import APIRouter, HTTPException, status


from app.schemas.booking import BookingRequest, CancelBookingRequest, RescheduleBookingRequest
from app.services.booking import book_appointment, cancel_appointment, reschedule_appointment


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"],
)


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_booking(data: BookingRequest):

    try:
        appointment = await book_appointment(
            doctor_id=data.doctor_id,
            patient_name=data.patient_name,
            patient_phone=data.patient_phone,
            start_at=data.start_at,
            end_at=data.end_at,
        )

        return {
            "message": "Appointment booked successfully.",
            "appointment_id": appointment.id,
            "status": appointment.status,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.post("/cancel")
async def cancel_booking(data: CancelBookingRequest):

    success = await cancel_appointment(
        appointment_id=data.appointment_id,
        patient_phone=data.patient_phone,
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found or patient information is incorrect.",
        )

    return {
        "message": "Appointment cancelled successfully."
    }

@router.post("/reschedule")
async def reschedule_booking(data: RescheduleBookingRequest):

    try:
        appointment = await reschedule_appointment(
            appointment_id=data.appointment_id,
            patient_phone=data.patient_phone,
            new_start_at=data.new_start_at,
            new_end_at=data.new_end_at,
        )

        return {
            "message": "Appointment rescheduled successfully.",
            "appointment_id": appointment.id,
            "new_start_at": appointment.start_at,
            "new_end_at": appointment.end_at,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )