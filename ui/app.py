import uuid
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/chat/"
CONFIRM_URL = "http://127.0.0.1:8000/chat/confirm"
REJECT_URL = "http://127.0.0.1:8000/chat/reject"

st.set_page_config(
    page_title="ShifaCare Medical Center",
    page_icon="🏥",
    layout="centered",
)

st.title("🏥 ShifaCare Medical Center")
st.subheader("ShifaCare Patient Assistant")
st.caption("Your assistant for clinic information and appointment management.")


# --------------------------------------------------
# Session State
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = str(uuid.uuid4())

if "pending_actions" not in st.session_state:
    st.session_state.pending_actions = []

if "confirmation_message" not in st.session_state:
    st.session_state.confirmation_message = None

if "confirmation_type" not in st.session_state:
    st.session_state.confirmation_type = "success"


# --------------------------------------------------
# Helper Functions
# --------------------------------------------------

def get_action_label(action_type):
    labels = {
        "book": "New Appointment",
        "cancel": "Appointment Cancellation",
        "reschedule": "Appointment Rescheduling",
    }
    return labels.get(action_type, action_type.replace("_", " ").title())


def get_success_message(action_type):
    messages = {
        "book": "✅ Your appointment has been booked successfully!",
        "cancel": "✅ Your appointment has been cancelled successfully.",
        "reschedule": "✅ Your appointment has been rescheduled successfully.",
    }
    return messages.get(action_type, "✅ Action completed successfully.")


def get_rejection_message(action_type):
    messages = {
        "book": "❌ Booking request rejected. No appointment was created.",
        "cancel": "❌ Cancellation request rejected. Your appointment remains unchanged.",
        "reschedule": "❌ Rescheduling request rejected. Your appointment remains unchanged.",
    }
    return messages.get(action_type, "❌ The requested action was rejected.")


def display_action_details(arguments):
    # Do not display sensitive patient information such as phone numbers.
    hidden_fields = {
        "patient_phone",
        "phone",
        "confirmed",
    }

    visible_arguments = {
        key: value
        for key, value in arguments.items()
        if key.lower() not in hidden_fields
    }

    labels = {
        "doctor_id": "Doctor ID",
        "doctor_name": "Doctor",
        "patient_name": "Patient",
        "appointment_id": "Appointment ID",
        "start_at": "Start Time",
        "end_at": "End Time",
        "new_start_at": "New Start Time",
        "new_end_at": "New End Time",
    }

    for key, value in visible_arguments.items():
        label = labels.get(key, key.replace("_", " ").title())
        st.write(f"**{label}:** {value}")


# --------------------------------------------------
# Confirmation Message
# --------------------------------------------------

if st.session_state.confirmation_message:
    if st.session_state.confirmation_type == "error":
        st.error(st.session_state.confirmation_message)
    else:
        st.success(st.session_state.confirmation_message)


# --------------------------------------------------
# Chat History
# --------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --------------------------------------------------
# Pending Actions
# --------------------------------------------------

if st.session_state.pending_actions:
    st.divider()
    st.subheader("⏳ Actions Waiting for Confirmation")

    st.info(
        "Please review the details carefully before confirming an action."
    )

    for action in st.session_state.pending_actions:
        action_id = action["action_id"]
        action_type = action["action_type"]

        with st.container(border=True):
            st.subheader(get_action_label(action_type))

            display_action_details(action.get("arguments", {}))

            col1, col2 = st.columns(2)

            # Confirm Action
            with col1:
                if st.button(
                    "✅ Confirm Action",
                    key=f"confirm_{action_id}",
                    use_container_width=True,
                ):
                    try:
                        response = requests.post(
                            CONFIRM_URL,
                            json={
                                "action_id": action_id,
                                "conversation_id": st.session_state.conversation_id,
                            },
                            timeout=180,
                        )

                        response.raise_for_status()
                        result = response.json()

                        completed_action = result.get(
                            "action_type",
                            action_type,
                        )

                        st.session_state.confirmation_message = (
                            get_success_message(completed_action)
                        )
                        st.session_state.confirmation_type = "success"

                        st.session_state.pending_actions = [
                            item
                            for item in st.session_state.pending_actions
                            if item["action_id"] != action_id
                        ]

                        st.rerun()

                    except requests.HTTPError as error:
                        st.error(
                            f"Confirmation failed: {error.response.text}"
                        )

                    except requests.RequestException as error:
                        st.error(f"Connection error: {error}")

                    except ValueError:
                        st.error("The server returned an invalid response.")

            # Reject Action
            with col2:
                if st.button(
                    "❌ Reject Action",
                    key=f"reject_{action_id}",
                    use_container_width=True,
                ):
                    try:
                        response = requests.post(
                            REJECT_URL,
                            json={
                                "action_id": action_id,
                                "conversation_id": st.session_state.conversation_id,
                            },
                            timeout=30,
                        )

                        response.raise_for_status()

                        st.session_state.pending_actions = [
                            item
                            for item in st.session_state.pending_actions
                            if item["action_id"] != action_id
                        ]

                        st.session_state.confirmation_message = (
                            get_rejection_message(action_type)
                        )
                        st.session_state.confirmation_type = "error"

                        st.rerun()

                    except requests.HTTPError as error:
                        st.error(
                            f"Rejection failed: {error.response.text}"
                        )

                    except requests.RequestException as error:
                        st.error(f"Connection error: {error}")


# --------------------------------------------------
# Chat Input
# --------------------------------------------------

if prompt := st.chat_input("How can I help you?"):

    st.session_state.confirmation_message = None

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    API_URL,
                    json={
                        "message": prompt,
                        "conversation_id": st.session_state.conversation_id,
                    },
                    timeout=180,
                )

                response.raise_for_status()
                data = response.json()

                answer = data["response"]

                st.session_state.pending_actions = data.get(
                    "pending_actions",
                    [],
                )

            except requests.HTTPError as error:
                answer = f"Server Error: {error.response.text}"

            except requests.RequestException as error:
                answer = f"Connection Error: {error}"

            except (ValueError, KeyError):
                answer = "The server returned an invalid response."

            st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    st.rerun()