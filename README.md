# 🏥 ShifaCare Patient Assistant

ShifaCare is an AI-powered outpatient-center assistant designed to help visitors access service information through natural language conversations and retrieve accurate answers from clinic documents using Retrieval-Augmented Generation (RAG).

This project is an educational prototype built to explore AI Agents, RAG systems, embeddings, semantic search, and backend integration.

## 🎯 Project Overview

This variant uses a fictional outpatient-center profile, revised service departments, updated visiting hours, and a refreshed sample-doctor dataset.

The ShifaCare Patient Assistant aims to provide patients with an intelligent interface to:

- Ask questions about clinic information.
- Retrieve information from clinic documents.
- Find doctors and their medical specialties.
- Get information about clinic working hours.
- Communicate in Arabic and English.

The system is designed with a focus on reliability, information accuracy, and patient data protection.

## 🏗️ Architecture

The current RAG pipeline follows this architecture:

```text
                Patient
                   |
                   v
              Chat Layer
                   |
                   v
             E5 Embeddings
                   |
                   v
             Hybrid Search
              /        \
             /          \
    Semantic Search   Keyword Search
             \          /
              \        /
                   |
                   v
             Retrieved Documents
                   |
                   v
           Answer Generation
                   |
                   v
               LLM (Groq)
                   |
                   v
             Final Response
```

### Document Processing Pipeline

```text
PDF / Markdown Documents
          |
          v
     Text Extraction
          |
          v
       Cleaning
          |
          v
       Chunking
          |
          v
      Embeddings
          |
          v
    PostgreSQL + pgvector
```

## 🛠️ Technologies Used

| Technology            | Purpose                              |
| --------------------- | ------------------------------------ |
| Python                | Main programming language            |
| FastAPI               | Backend API                          |
| PostgreSQL            | Database                             |
| pgvector              | Vector storage and similarity search |
| SQLAlchemy            | Database ORM                         |
| Sentence Transformers | Text embeddings                      |
| Multilingual E5 Small | Embedding model                      |
| Groq API              | LLM inference                        |
| PyMuPDF               | PDF text extraction                  |
| Docker                | Database containerization            |
| Streamlit             | User interface                       |

## ✨ Implemented Features

- PDF document text extraction.
- Text cleaning and chunking.
- Multilingual text embeddings.
- Vector storage using PostgreSQL and pgvector.
- Semantic search.
- Keyword search using PostgreSQL Full-Text Search.
- Hybrid search using Reciprocal Rank Fusion (RRF).
- RAG-based answer generation.
- Source references in generated answers.
- Arabic and English conversations.
- Basic protection against unsupported medical advice.

## 🧪 Current Testing

The following components have been tested:

| Component             | Status |
| --------------------- | ------ |
| PDF Extraction        | ✅     |
| Text Chunking         | ✅     |
| Embedding Generation  | ✅     |
| Vector Storage        | ✅     |
| Semantic Search       | ✅     |
| Keyword Search        | ✅     |
| Hybrid Retrieval      | ✅     |
| RAG Answer Generation | ✅     |
| English Questions     | ✅     |
| Arabic Questions      | ✅     |

## 🚀 Getting Started

### Prerequisites

- Python
- uv package manager
- Docker Desktop
- Groq API Key

### 1. Clone the Repository

```bash
git clone https://github.com/amr22-1907/shifacare-patient-assistant.git

cd shifacare-patient-assistant
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure your Groq API key and database connection settings.

Never commit your `.env` file or expose API keys.

### 4. Start PostgreSQL

```bash
docker compose up -d
```

### 5. Run the Application

The application entry point and database initialization steps should be followed according to the current project setup.

## 🔒 Safety & Limitations

- The assistant does not provide medical diagnoses.
- It does not recommend treatments or prescribe medication.
- It only provides information supported by the available clinic documents.
- It may direct patients to an appropriate medical specialist.
- This project is an educational prototype and is not intended for real clinical use.

## 🔮 Future Improvements

- Complete appointment booking and cancellation workflows.
- AI Agent integration with backend tools.
- Doctor availability management.
- Appointment scheduling and validation.
- Streamlit user interface.
- Improved document management and ingestion.
- More comprehensive automated testing.


## 👨‍💻 Author

**ShifaCare Project Team**

Educational prototype for exploring conversational AI, retrieval-augmented generation, and appointment workflows.

Customize this section with the actual contributors before submission.
