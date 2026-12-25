from uuid import uuid4
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from app.services.booking import (
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
)

CAIRO_TZ = ZoneInfo("Africa/Cairo")

pending_actions = {}
EXPIRATION_MINUTES = 10


def parse_cairo_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=CAIRO_TZ)

    return parsed.astimezone(CAIRO_TZ)


def create_pending_action(
    conversation_id: str,
    action_type: str,
    arguments: dict,
) -> dict:
    action_id = str(uuid4())

    pending_actions[action_id] = {
        "conversation_id": conversation_id,
        "action_type": action_type,
        "arguments": arguments,
        "created_at": datetime.now(timezone.utc),
    }

    return {
        "status": "confirmation_required",
        "action_id": action_id,
        "action_type": action_type,
        "message": "Please review the details and confirm this action.",
    }


def get_pending_action(action_id: str):
    action = pending_actions.get(action_id)

    if not action:
        return None

    age = datetime.now(timezone.utc) - action["created_at"]

    if age > timedelta(minutes=EXPIRATION_MINUTES):
        pending_actions.pop(action_id, None)
        return None

    return action


def remove_pending_action(action_id: str):
    return pending_actions.pop(action_id, None)


def get_conversation_pending_actions(conversation_id: str):
    now = datetime.now(timezone.utc)

    expired_ids = [
        action_id
        for action_id, action in pending_actions.items()
        if now - action["created_at"] > timedelta(
            minutes=EXPIRATION_MINUTES
        )
    ]

    for action_id in expired_ids:
        pending_actions.pop(action_id, None)

    return [
        {
            "action_id": action_id,
            "action_type": action["action_type"],
            "arguments": action["arguments"],
        }
        for action_id, action in pending_actions.items()
        if action["conversation_id"] == conversation_id
    ]


async def confirm_pending_action(
    action_id: str,
    conversation_id: str,
):
    # Claim the action before the first await to prevent duplicate execution.
    action = pending_actions.pop(action_id, None)

    if not action:
        raise ValueError(
            "Pending action not found, expired, or already used."
        )

    if action["conversation_id"] != conversation_id:
        pending_actions[action_id] = action
        raise ValueError(
            "This action does not belong to this conversation."
        )

    age = datetime.now(timezone.utc) - action["created_at"]

    if age > timedelta(minutes=EXPIRATION_MINUTES):
        raise ValueError("Pending action has expired.")

    args = action["arguments"]
    action_type = action["action_type"]

    try:
        if action_type == "book":
            result = await book_appointment(
                doctor_id=args["doctor_id"],
                patient_name=args["patient_name"],
                patient_phone=args["patient_phone"],
                start_at=parse_cairo_datetime(args["start_at"]),
                end_at=parse_cairo_datetime(args["end_at"]),
            )

        elif action_type == "cancel":
            result = await cancel_appointment(
                appointment_id=args["appointment_id"],
                patient_phone=args["patient_phone"],
            )

            if not result:
                raise ValueError("Appointment could not be cancelled.")

        elif action_type == "reschedule":
            result = await reschedule_appointment(
                appointment_id=args["appointment_id"],
                patient_phone=args["patient_phone"],
                new_start_at=parse_cairo_datetime(args["new_start_at"]),
                new_end_at=parse_cairo_datetime(args["new_end_at"]),
            )

            if not result:
                raise ValueError("Appointment could not be rescheduled.")

        else:
            raise ValueError("Unknown pending action.")

    except Exception:
        # Restore the action if execution fails, allowing a retry.
        pending_actions[action_id] = action
        raise

    return {
        "status": "completed",
        "action_type": action_type,
        "result": str(result),
    }


def reject_pending_action(action_id: str, conversation_id: str):
    action = get_pending_action(action_id)

    if not action:
        raise ValueError("Pending action not found or expired.")

    if action["conversation_id"] != conversation_id:
        raise ValueError(
            "This action does not belong to this conversation."
        )

    remove_pending_action(action_id)

    return {
        "status": "rejected",
        "message": "The pending action was rejected.",
    }