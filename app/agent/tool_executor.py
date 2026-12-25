import json
from datetime import datetime

from app.agent.pending_actions import create_pending_action

from app.agent.tools import (
    list_doctors,
    search_clinic_docs,
    check_appointment_availability,
)


async def execute_tool(
    tool_name: str,
    arguments: str,
    conversation_id: str,
):
    args = json.loads(arguments)

    # List doctors
    if tool_name == "list_doctors":
        return await list_doctors()

    # Search clinic documents
    if tool_name == "search_clinic_docs":
        return await search_clinic_docs(
            question=args["question"]
        )

    # Check availability
    if tool_name == "check_appointment_availability":
        return await check_appointment_availability(
            doctor_id=args["doctor_id"],
            start_at=datetime.fromisoformat(args["start_at"]),
            end_at=datetime.fromisoformat(args["end_at"]),
        )

    # Prepare booking for confirmation
    if tool_name == "create_appointment":
        return create_pending_action(
            conversation_id=conversation_id,
            action_type="book",
            arguments={
                "doctor_id": args["doctor_id"],
                "patient_name": args["patient_name"],
                "patient_phone": args["patient_phone"],
                "start_at": args["start_at"],
                "end_at": args["end_at"],
            },
        )

    # Prepare cancellation for confirmation
    if tool_name == "cancel_patient_appointment":
        return create_pending_action(
            conversation_id=conversation_id,
            action_type="cancel",
            arguments={
                "appointment_id": args["appointment_id"],
                "patient_phone": args["patient_phone"],
            },
        )

    # Prepare rescheduling for confirmation
    if tool_name == "reschedule_patient_appointment":
        return create_pending_action(
            conversation_id=conversation_id,
            action_type="reschedule",
            arguments={
                "appointment_id": args["appointment_id"],
                "patient_phone": args["patient_phone"],
                "new_start_at": args["new_start_at"],
                "new_end_at": args["new_end_at"],
            },
        )

    raise ValueError(f"Unknown tool: {tool_name}")