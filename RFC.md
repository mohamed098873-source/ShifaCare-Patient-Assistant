
# RFC 001: ShifaCare Patient Assistant

## AI-Powered Clinic Information and Appointment Management System

| Field        | Description                            |
| ------------ | -------------------------------------- |
| RFC Number   | RFC 001                                |
| Project Name | ShifaCare Patient Assistant               |
| Status       | Proposed / Partially Implemented       |
| Author       | Amr Khaled                             |
| Category     | Software Architecture / AI Engineering |
| Version      | 1.0                                    |
| Date         | December 18, 2026                      |

---

# 1. Abstract

This RFC proposes the architecture and technical design of the ShifaCare Patient Assistant, an AI-powered conversational system designed to help patients interact with a clinic through a natural language interface.

The system aims to provide two primary capabilities:

1. Answering patient questions using information retrieved from clinic documents.
2. Supporting appointment-related operations, including booking, cancellation, and rescheduling.

The solution combines Retrieval-Augmented Generation (RAG), AI Agent capabilities, backend business logic, and a relational database.

The system is designed to support both English and Arabic conversations.

A key architectural principle is to avoid relying on Large Language Models (LLMs) for operations that can be handled more reliably through deterministic backend logic.

The LLM is responsible for understanding natural language and generating conversational responses, while the backend remains responsible for validating requests, checking availability, and executing appointment-related operations.

The system is an educational prototype and is not intended to replace professional medical systems or provide medical advice.

---

# 2. Introduction

Healthcare organizations frequently receive repetitive questions from patients regarding clinic information, available medical departments, doctors, and appointment scheduling.

Handling these requests manually can consume administrative time and introduce unnecessary communication overhead.

The ShifaCare Patient Assistant aims to simplify these interactions through an AI-powered conversational interface.

Patients can communicate with the system using natural language instead of navigating traditional forms or contacting clinic staff for every basic inquiry.

The assistant uses clinic documents as a knowledge source and connects to backend services to support appointment management.

The initial implementation uses a fictional clinic named ShifaCare Medical Center.

---

# 3. Problem Statement

Traditional clinic communication processes may involve several limitations:

- Patients may need to contact the clinic to obtain basic information.
- Appointment scheduling can require multiple manual interactions.
- Repetitive administrative questions consume staff time.
- Patients may experience difficulty finding information about doctors and medical departments.
- Language barriers can make accessing clinic information more difficult.

The proposed system addresses these challenges by introducing a conversational interface that combines document-based information retrieval with controlled appointment management.

---

# 4. Goals and Non-Goals

## 4.1 Goals

The main goals of the project are:

- Provide a conversational interface for clinic-related questions.
- Support Arabic and English conversations.
- Retrieve relevant information from clinic documents.
- Generate answers grounded in retrieved information.
- Identify the appropriate doctor or medical specialty based on patient requests.
- Check appointment availability through backend services.
- Support appointment booking, cancellation, and rescheduling.
- Require explicit patient confirmation before executing sensitive appointment actions.
- Maintain a clear separation between AI reasoning and backend business logic.
- Protect patient information and minimize unnecessary data exposure.

## 4.2 Non-Goals

The system is not intended to:

- Diagnose medical conditions.
- Recommend medications or treatments.
- Prescribe medication.
- Replace doctors or healthcare professionals.
- Make medical decisions on behalf of patients.
- Replace a production-grade Hospital Information System.
- Guarantee real-world appointment availability without integration with an actual clinic scheduling system.

If a patient asks for medical advice, the assistant should avoid providing diagnosis or treatment recommendations and may direct the patient to an appropriate medical professional.

---

# 5. Proposed Solution

The proposed solution consists of a conversational AI application supported by a backend API, a relational database, and a document retrieval pipeline.

The system is divided into the following major components:

## 5.1 User Interface

Streamlit provides the conversational interface.

Patients can:

- Send messages.
- View conversation history.
- Ask questions in Arabic or English.
- Review pending appointment actions.
- Confirm or reject appointment operations.

The UI communicates with the backend through HTTP requests.

## 5.2 Backend API

FastAPI provides the application backend.

Its responsibilities include:

- Receiving chat requests.
- Managing application workflows.
- Communicating with AI services.
- Accessing the database.
- Validating appointment operations.
- Handling confirmation and rejection requests.

## 5.3 Retrieval-Augmented Generation

The RAG pipeline allows the assistant to answer questions using clinic documents.

The pipeline includes:

1. Document loading.
2. Text extraction.
3. Text cleaning.
4. Text chunking.
5. Embedding generation.
6. Vector storage.
7. Semantic retrieval.
8. Context preparation.
9. Grounded answer generation.

## 5.4 AI Agent

The AI Agent is responsible for interpreting patient intentions and coordinating supported operations.

Examples include:

- Asking for missing booking information.
- Identifying the requested doctor.
- Calling appointment availability tools.
- Preparing appointment actions.
- Requesting patient confirmation.

The Agent must not directly modify database records.

All actual appointment operations must be performed through validated backend functions.

## 5.5 Database

PostgreSQL stores structured application data.

The pgvector extension supports vector similarity search for document retrieval.

The database is responsible for maintaining structured information such as:

- Doctors.
- Doctor schedules.
- Appointments.
- Holidays and schedule exceptions.
- Clinic documents and embeddings.

---

# 6. System Architecture

The system follows a layered architecture to separate presentation, application logic, AI processing, and data persistence.

## 6.1 High-Level Architecture

```text
                    Patient
                       |
                       v
                Streamlit UI
                       |
                  HTTP Requests
                       |
                       v
                 FastAPI Backend
                       |
              Application Services
                       |
             +---------+---------+
             |                   |
             v                   v
          AI Agent             RAG System
             |                   |
       Agent Tools          Document Retrieval
             |                   |
             v                   v
      Booking Services       Embeddings
             |                   |
             +---------+---------+
                       |
                       v
                   PostgreSQL
                     + pgvector
```

## 6.2 Architectural Responsibilities

### Presentation Layer

Responsible for displaying the application and collecting patient input.

Technology:

- Streamlit.

### API Layer

Responsible for exposing application endpoints and receiving HTTP requests.

Technology:

- FastAPI.

### Application Layer

Responsible for coordinating workflows and executing business operations.

Examples:

- Chat processing.
- Appointment booking.
- Appointment cancellation.
- Appointment rescheduling.

### AI Layer

Responsible for language understanding, retrieval, and response generation.

Components:

- LLM provider.
- Embedding model.
- Retrieval services.
- Answer generation.
- AI Agent.

### Data Layer

Responsible for structured and vector data persistence.

Technology:

- PostgreSQL.
- pgvector.
- SQLAlchemy.

---

# 7. Technology Stack

The project uses the following technologies:

| Technology            | Purpose                                      |
| --------------------- | -------------------------------------------- |
| Python                | Main programming language                    |
| FastAPI               | Backend API framework                        |
| Streamlit             | User interface                               |
| PostgreSQL            | Relational database                          |
| pgvector              | Vector similarity search                     |
| SQLAlchemy            | Database interaction and ORM                 |
| Groq API              | LLM inference provider                       |
| OpenAI Python SDK     | LLM API client compatibility                 |
| Sentence Transformers | Text embedding generation                    |
| multilingual-e5-small | Multilingual embedding model                 |
| PyMuPDF               | PDF text extraction                          |
| Pydantic              | Data validation and settings management      |
| Docker                | Database containerization                    |
| uv                    | Python dependency and environment management |
| Git                   | Version control                              |
| GitHub                | Source code hosting                          |

## 7.1 LLM Provider

The initial implementation uses Groq as the inference provider.

The application communicates with the provider through the OpenAI-compatible Python SDK.

The model is configured through environment variables rather than hardcoded values.

## 7.2 Embedding Model

The selected embedding model is:

`intfloat/multilingual-e5-small`

The model generates 384-dimensional embeddings.

Its multilingual capability makes it suitable for retrieving information from English and Arabic queries.

The implementation uses different prefixes for queries and document passages:

- `query: `
- `passage: `

Embeddings are normalized before storage and retrieval.

---

# 8. Document Processing and RAG Pipeline

## 8.1 Document Ingestion

The system supports clinic information documents.

The current implementation supports:

- PDF files.
- Markdown files.
- Plain text files.

PDF text extraction is handled using PyMuPDF.

## 8.2 Text Cleaning

Extracted text is passed through a cleaning process to remove unnecessary formatting artifacts and improve the quality of document processing.

## 8.3 Text Chunking

The cleaned text is divided into smaller chunks.

The current configuration uses:

| Parameter     | Value |
| ------------- | ----: |
| Chunk Size    |   300 |
| Chunk Overlap |    50 |

Chunking helps retrieve relevant sections without passing entire documents to the LLM.

## 8.4 Embedding Generation

Each document chunk is converted into a numerical vector using the selected embedding model.

The generated vectors are stored alongside the corresponding document content.

## 8.5 Retrieval Strategy

The retrieval layer supports:

- Semantic Search.
- Keyword Search.
- Hybrid Search.

Hybrid Search combines semantic and keyword retrieval to improve the relevance of retrieved information.

The current implementation uses Reciprocal Rank Fusion (RRF) to combine retrieval results.

## 8.6 Answer Generation

Retrieved document chunks are passed to the answer generation service.

The LLM receives:

- The patient's question.
- Relevant retrieved context.
- Instructions to generate a grounded response.

The response generation process uses structured output validation and source references.

The assistant should not invent clinic information when the retrieved documents do not contain sufficient evidence.

## 8.7 RAG Workflow

```text
Clinic Documents
       |
       v
Text Extraction
       |
       v
Text Cleaning
       |
       v
Text Chunking
       |
       v
Embedding Generation
       |
       v
PostgreSQL + pgvector
       |
       |
Patient Question
       |
       v
Query Embedding
       |
       v
Hybrid Retrieval
       |
       v
Retrieved Context
       |
       v
LLM Answer Generation
       |
       v
Grounded Response
```

---

# 9. AI Agent and Appointment Management

## 9.1 Agent Responsibilities

The AI Agent handles appointment-related conversational workflows.

It should understand patient intentions and collect the information required to execute an operation.

Supported operations include:

- Booking an appointment.
- Cancelling an appointment.
- Rescheduling an appointment.

## 9.2 Booking Workflow

The proposed booking workflow is:

1. The patient requests an appointment.
2. The Agent identifies the requested doctor or medical specialty.
3. The Agent collects the required patient information.
4. The Agent collects the preferred appointment date and time.
5. The backend validates the request.
6. The booking service checks doctor availability.
7. The system prepares a pending booking action.
8. The patient reviews the appointment details.
9. The patient explicitly confirms or rejects the action.
10. The backend executes the confirmed operation.
11. The system returns the operation result.

## 9.3 Confirmation Mechanism

Appointment operations must require explicit patient confirmation.

The Agent must not treat a conversational statement as confirmation unless the patient has clearly approved the displayed action.

The confirmation mechanism separates preparation from execution.

```text
Patient Request
      |
      v
Agent Processing
      |
      v
Backend Validation
      |
      v
Availability Check
      |
      v
Pending Action
      |
      v
Patient Review
      |
      +------------------+
      |                  |
      v                  v
   Confirm              Reject
      |                  |
      v                  v
Execute Action       Discard Action
      |                  |
      v                  v
Update Database     No Database Change
```

## 9.4 Backend Business Logic

The backend is the source of truth for appointment operations.

It must validate:

- Doctor existence.
- Appointment time validity.
- Doctor availability.
- Schedule constraints.
- Clinic holidays.
- Conflicting appointments.
- Appointment ownership or authorization.
- Confirmation validity.

The LLM must never be trusted to determine whether an appointment is actually available.

## 9.5 Conversation State Management

The Agent must preserve relevant information throughout a multi-step conversation.

Important booking fields include:

- Patient name.
- Patient phone number.
- Doctor ID or doctor name.
- Medical specialty.
- Appointment start time.
- Appointment end time.
- Conversation ID.
- Pending action ID.

The system should avoid asking patients to repeat information that has already been provided and validated.

Conversation state should be maintained through an explicit and reliable mechanism rather than relying exclusively on the LLM's conversational memory.

---

# 10. Database Design

PostgreSQL is used as the primary relational database.

The pgvector extension supports vector storage and similarity search.

The database design separates structured clinic information from document embeddings.

## 10.1 Main Entities

### Doctor

Stores information about clinic doctors.

Potential attributes:

- Doctor ID.
- Doctor Name.
- Medical Specialty.

### Doctor Schedule

Stores doctors' available working schedules.

Potential attributes:

- Schedule ID.
- Doctor ID.
- Day of Week.
- Start Time.
- End Time.

### Holiday

Stores clinic holidays and schedule exceptions.

Potential attributes:

- Holiday ID.
- Holiday Date.
- Description.

### Appointment

Stores appointment information.

Potential attributes:

- Appointment ID.
- Patient Name.
- Patient Phone.
- Doctor ID.
- Start Time.
- End Time.
- Appointment Status.

### Clinic Document

Stores document chunks and their corresponding embeddings.

Potential attributes:

- Document ID.
- Content.
- Embedding.

## 10.2 Database Design Principles

The database should enforce important business constraints whenever possible.

Examples include:

- Valid appointment time ranges.
- Valid doctor references.
- Prevention of conflicting confirmed appointments.
- Appropriate appointment status transitions.

Database constraints and transactional operations should be used to reduce race conditions and maintain data consistency.

The exact schema and constraints must remain aligned with the implemented SQLAlchemy models.

---

# 11. API Design

FastAPI exposes HTTP endpoints used by the Streamlit interface.

The current UI expects the following endpoints:

| Method | Endpoint          | Purpose                  |
| ------ | ----------------- | ------------------------ |
| POST   | `/chat/`        | Submit a chat message    |
| POST   | `/chat/confirm` | Confirm a pending action |
| POST   | `/chat/reject`  | Reject a pending action  |

## 11.1 Chat Request

Example:

```json
{
  "message": "I want to book an appointment.",
  "conversation_id": "conversation-uuid"
}
```

## 11.2 Chat Response

The UI expects a response containing:

```json
{
  "response": "Please provide your preferred appointment date.",
  "pending_actions": []
}
```

The exact response schema should be defined and validated using Pydantic models.

## 11.3 Confirmation Request

```json
{
  "action_id": "action-uuid",
  "conversation_id": "conversation-uuid"
}
```

## 11.4 Rejection Request

```json
{
  "action_id": "action-uuid",
  "conversation_id": "conversation-uuid"
}
```

These endpoints represent the interface contract expected by the current Streamlit application.

---

# 12. Security and Privacy

The system handles patient-related information, including names and phone numbers.

Therefore, security and privacy must be considered throughout the architecture.

## 12.1 API Key Protection

Sensitive API keys must be stored in environment variables.

The `.env` file must not be committed to the Git repository.

An `.env.example` file may be provided with placeholder values.

## 12.2 Patient Information

The application should:

- Avoid exposing phone numbers unnecessarily.
- Avoid logging sensitive patient information.
- Restrict access to appointment records.
- Validate incoming requests.
- Protect appointment operations from unauthorized access.

## 12.3 Database Security

Database credentials must be configured through environment variables.

Database access should follow the principle of least privilege.

## 12.4 Confirmation Security

Confirmation endpoints must validate that:

- The pending action exists.
- The action belongs to the relevant conversation or authorized user.
- The action has not already been executed.
- The action has not expired.
- The requested operation is still valid.

## 12.5 LLM Safety

LLM output must not be treated as trusted application data.

All tool arguments and generated values must be validated by backend services before execution.

The system must not provide diagnosis, prescriptions, or treatment recommendations.

---

# 13. Error Handling and Reliability

The system should handle failures without exposing internal implementation details to patients.

Expected failure scenarios include:

- LLM provider unavailable.
- Database connection failure.
- Invalid user input.
- Missing clinic information.
- No relevant document retrieval results.
- Invalid appointment time.
- Doctor unavailable.
- Duplicate booking attempts.
- Expired confirmation requests.
- Invalid or repeated action confirmations.

The backend should return structured errors with appropriate HTTP status codes.

The user interface should display understandable error messages.

Database transactions should be used for appointment operations to preserve data consistency.

---

# 14. Testing Strategy

Testing is necessary to validate both AI behavior and deterministic application logic.

## 14.1 Document Processing Tests

Verify that:

- PDF documents can be loaded.
- Text extraction works correctly.
- Text cleaning produces usable content.
- Chunking generates appropriate sections.
- Embedding dimensions are correct.

## 14.2 Retrieval Tests

Verify that:

- Relevant chunks are retrieved.
- Semantic search works.
- Keyword search works.
- Hybrid retrieval combines results correctly.
- Arabic and English queries retrieve relevant clinic information.

## 14.3 RAG Tests

Verify that:

- Answers are based on retrieved context.
- The assistant returns accurate clinic information.
- The assistant avoids unsupported answers.
- Source references are valid.
- Arabic and English responses are understandable.

## 14.4 Conversational Tests

Test common patient questions, including:

- Clinic working hours.
- Available medical departments.
- Doctor information.
- Clinic working days.
- Appointment policies.

## 14.5 Appointment Tests

Test:

- Booking requests.
- Missing booking information.
- Doctor selection.
- Availability checking.
- Appointment confirmation.
- Appointment rejection.
- Cancellation.
- Rescheduling.
- Invalid appointment dates.
- Conflicting appointments.

## 14.6 Multilingual Tests

The application must be tested independently in both languages.

The testing process should evaluate:

- Intent recognition.
- Information extraction.
- Conversation state preservation.
- Retrieval accuracy.
- Response quality.
- Appointment workflow consistency.

## 14.7 Current Testing Observations

During manual testing on December 18, 2026:

**Successful observations:**

- FastAPI started successfully.
- Streamlit started successfully.
- English clinic information questions returned correct answers.
- Clinic working hours were retrieved correctly.
- The assistant identified the cardiologist as Dr. Ahmed Hassan.
- The appointment workflow started and collected patient information.

**Identified issue:**

The Agent did not reliably preserve the selected doctor throughout the booking conversation.

The issue was observed in both English and Arabic booking tests.

The Agent requested the doctor's name again even after the patient had already provided it.

This indicates a conversation context or state management problem that requires further investigation.

No code changes were made during this testing session.

---

# 15. Risks and Limitations

The project currently has several limitations that must be considered.

## 15.1 Conversation State Reliability

Multi-step conversations depend on preserving previously collected information.

If the Agent loses important information, patients may be asked repetitive questions or the workflow may fail.

## 15.2 LLM Reliability

LLMs may generate incorrect or unsupported information.

The RAG pipeline reduces this risk for document-based questions, but does not eliminate it completely.

## 15.3 Retrieval Limitations

Retrieval quality depends on document quality, chunking strategy, embedding quality, and search configuration.

## 15.4 Appointment Consistency

Appointment availability must be checked and enforced by the database and backend.

A previous availability result does not guarantee that a time slot remains available when a patient confirms the booking.

## 15.5 Prototype Limitations

The project uses fictional clinic information and is intended for educational and demonstration purposes.

It is not ready for production healthcare deployment.

---

# 16. Alternatives Considered

## 16.1 Using an LLM for All Operations

One possible approach is to let the LLM handle the entire application workflow.

This approach was not selected because LLMs are not suitable as the authority for database validation or appointment execution.

The selected architecture uses deterministic backend services for critical operations.

## 16.2 Traditional Keyword Search Only

A keyword-only search system could retrieve information based on exact words.

However, patients may express the same question in different ways.

Semantic retrieval provides better flexibility for natural language queries.

## 16.3 Direct Database Access from the UI

Allowing the frontend to communicate directly with the database would create security and architectural problems.

The selected design uses FastAPI as the controlled communication layer between the interface and application services.

## 16.4 Monolithic AI Workflow

Combining retrieval, business logic, database operations, and user interface code into a single component would make the application harder to maintain and test.

The project uses separate components with clearly defined responsibilities.

---

# 17. Future Improvements

The following improvements are proposed for future development:

1. Improve conversation state persistence.
2. Prevent repeated requests for already collected booking information.
3. Improve Arabic and English intent recognition.
4. Improve multilingual retrieval quality.
5. Add comprehensive automated tests.
6. Improve appointment conflict prevention.
7. Implement robust pending-action expiration.
8. Improve authentication and authorization.
9. Add structured application logging and monitoring.
10. Improve the Streamlit user experience.
11. Support multiple clinic documents with proper document-level management.
12. Improve error handling and recovery.
13. Add deployment configuration.
14. Evaluate retrieval and answer-generation quality using a test dataset.

These improvements should be implemented incrementally and validated through testing.

---

# 18. Design Principles

The project follows these architectural principles:

### Separation of Concerns

Each component should have a clear and independent responsibility.

### Backend as the Source of Truth

Critical business rules and database operations must be enforced by the backend.

### Grounded AI Responses

The assistant should use retrieved clinic information rather than inventing answers.

### Human Confirmation

Sensitive appointment operations require explicit patient approval.

### Data Minimization

Only necessary patient information should be collected and displayed.

### Modularity

Components should be independently testable and maintainable.

### Multilingual Support

Arabic and English must be considered throughout the retrieval and conversational pipelines.

---

# 19. Open Questions

The following questions require further technical decisions:

- What is the most reliable approach for persistent conversation state?
- Should conversation state be stored in PostgreSQL?
- How should pending appointment actions expire?
- What is the best strategy for handling ambiguous doctor names?
- How should Arabic keyword retrieval be improved?
- What authorization mechanism should be used for patient appointment management?
- What automated evaluation metrics should be used for RAG quality?
- What additional safeguards are required before any real-world deployment?

These questions may be addressed in future RFC revisions.

---

# 20. Conclusion

The ShifaCare Patient Assistant demonstrates an architectural approach to combining conversational AI with structured backend services.

By integrating Retrieval-Augmented Generation, multilingual embeddings, an AI Agent, FastAPI, Streamlit, and PostgreSQL with pgvector, the project aims to provide a practical conversational interface for clinic information and appointment management.

The architecture deliberately separates language understanding from business-critical operations.

The LLM interprets requests and generates responses, while backend services validate and execute appointment operations.

This separation improves control, maintainability, and reliability.

The current implementation has successfully demonstrated document ingestion, multilingual retrieval, grounded answer generation, and the initial conversational workflow.

Further development will focus on improving conversation state management, validating complete appointment workflows, strengthening security, and expanding automated testing.

The long-term objective is to build a modular, reliable, and extensible AI-powered clinic assistant.

---

# Appendix A: Repository Structure

The project is organized into separate modules for backend logic, AI services, database access, testing, and user interface components.

```text
shifacare-patient-assistant/
│
├── app/
│   ├── core/
│   ├── providers/
│   ├── db/
│   ├── services/
│   ├── schemas/
│   ├── api/
│   └── agent/
│
├── data/
│
├── tests/
│
├── ui/
│   └── app.py
│
├── compose.yaml
├── pyproject.toml
├── uv.lock
├── problem.md
├── README.md
└── RFC.md
```

The exact module contents may evolve as implementation progresses.

---

# Appendix B: Terminology

| Term             | Definition                                                 |
| ---------------- | ---------------------------------------------------------- |
| LLM              | Large Language Model                                       |
| RAG              | Retrieval-Augmented Generation                             |
| Agent            | AI component capable of coordinating tasks and using tools |
| Embedding        | Numerical representation of text                           |
| Vector Search    | Searching for semantically similar vectors                 |
| Hybrid Search    | Combining multiple retrieval strategies                    |
| API              | Application Programming Interface                          |
| ORM              | Object-Relational Mapping                                  |
| RRF              | Reciprocal Rank Fusion                                     |
| State Management | Maintaining information across multiple interactions       |
| Backend          | Application logic and data management layer                |
| Frontend         | User-facing application interface                          |
| Pending Action   | An operation prepared but not yet confirmed                |
