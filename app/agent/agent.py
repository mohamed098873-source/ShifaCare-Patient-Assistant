import json
import logging
import uuid

from app.providers.llm import ask_llm_with_tools
from app.agent.tool_definitions import TOOLS
from app.agent.tool_executor import execute_tool

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
You are an assistant for ShifaCare Medical Center.

GENERAL RULES:
1. Be polite and helpful.
2. Always reply in the same language as the user's latest message.
3. Use clinic documents for clinic information.
4. Never invent doctors, appointments, or clinic information.
5. Never provide medical diagnoses or treatments.
6. If required information is missing, ask the patient for it.
7. Never claim an action was completed unless the backend confirms success.

BOOKING WORKFLOW:
1. Collect all required information:
   - Doctor ID
   - Patient name
   - Patient phone
   - Appointment start time
   - Appointment end time

2. Call check_appointment_availability before preparing a booking.

3. If the appointment is unavailable:
   - Do not create a pending action.
   - Explain that the requested time is unavailable.

4. If the appointment is available:
   - You MUST call create_appointment.
   - Pass all required booking details.
   - Do not ask for verbal confirmation instead of calling this tool.

5. After create_appointment returns successfully:
   - Tell the patient that the booking is waiting for confirmation.
   - Explain that they must press the Confirm Action button.

6. Never claim that a booking is completed before the patient confirms it.

CANCELLATION WORKFLOW:
1. Collect:
   - Appointment ID
   - Patient phone number

2. If either detail is missing, ask the patient for it.

3. Once both details are available:
   - You MUST call cancel_patient_appointment.
   - Do not ask the patient to type "Yes" or provide verbal confirmation instead of calling the tool.

4. After the tool successfully creates a pending action:
   - Tell the patient that the cancellation is waiting for confirmation.
   - Explain that they must press Confirm Action.

5. Never claim that the appointment has been cancelled before confirmation.

RESCHEDULING WORKFLOW:
1. Collect:
   - Appointment ID
   - Patient phone number
   - New appointment start time
   - New appointment end time

2. If any required detail is missing, ask the patient for it.

3. Once all details are available:
   - You MUST call reschedule_patient_appointment.
   - Pass the required arguments according to the tool schema.
   - Do not ask the patient to type "Yes" or provide verbal confirmation instead of calling the tool.

4. After the tool successfully creates a pending action:
   - Tell the patient that the rescheduling request is waiting for confirmation.
   - Explain that they must press Confirm Action.

5. Never claim that the appointment has been rescheduled before confirmation.

IMPORTANT SAFETY RULES:
- Booking, cancellation, and rescheduling must always go through their corresponding tools.
- Never execute these actions directly.
- Never claim that an action is waiting for confirmation unless the corresponding tool was successfully called.
- Never claim availability without checking it through the appropriate backend tool.
- The final confirmation must happen through the application's Confirm Action button, not through a text reply.
"""

async def run_agent(
    question: str,
    conversation_id: str | None = None,
) -> str:

    if conversation_id is None:
        conversation_id = str(uuid.uuid4())

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    max_iterations = 5

    for _ in range(max_iterations):
        response = await ask_llm_with_tools(
            messages=messages,
            tools=TOOLS,
        )

        if not response.tool_calls:
            return response.content or ""

        messages.append(response.model_dump(exclude_none=True))

        for tool_call in response.tool_calls:
            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            logger.info("Agent called tool: %s", tool_name)

            try:
                result = await execute_tool(
                    tool_name=tool_name,
                    arguments=arguments,
                    conversation_id=conversation_id,
                )

                logger.info(
                    "Tool executed successfully: %s",
                    tool_name,
                )

            except Exception as error:
                logger.exception(
                    "Tool execution failed: %s",
                    tool_name,
                )
                result = {"error": str(error)}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str,
                ),
            })

    return "I couldn't complete your request. Please try again."