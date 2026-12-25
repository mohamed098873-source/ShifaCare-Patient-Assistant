TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_doctors",
            "description": "Get all active doctors and their medical specialties from the clinic database.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_clinic_docs",
            "description": "Search clinic documents for information about the clinic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The patient's question."
                    }
                },
                "required": ["question"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_appointment_availability",
            "description": "Check whether a doctor's time slot is available.",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "integer"},
                    "start_at": {"type": "string"},
                    "end_at": {"type": "string"}
                },
                "required": ["doctor_id", "start_at", "end_at"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_appointment",
            "description": "Prepare an appointment booking for patient confirmation. Never claim it is booked until confirmation succeeds.",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "integer"},
                    "patient_name": {"type": "string"},
                    "patient_phone": {"type": "string"},
                    "start_at": {"type": "string"},
                    "end_at": {"type": "string"}
                },
                "required": [
                    "doctor_id",
                    "patient_name",
                    "patient_phone",
                    "start_at",
                    "end_at"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_patient_appointment",
            "description": "Prepare appointment cancellation for explicit patient confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "appointment_id": {"type": "integer"},
                    "patient_phone": {"type": "string"}
                },
                "required": ["appointment_id", "patient_phone"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "reschedule_patient_appointment",
            "description": "Prepare appointment rescheduling for explicit patient confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "appointment_id": {"type": "integer"},
                    "patient_phone": {"type": "string"},
                    "new_start_at": {"type": "string"},
                    "new_end_at": {"type": "string"}
                },
                "required": [
                    "appointment_id",
                    "patient_phone",
                    "new_start_at",
                    "new_end_at"
                ]
            }
        }
    }
]