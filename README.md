# AI Lead Qualification & Automation Agent

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google)](https://ai.google.dev/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=for-the-badge)](https://www.sqlalchemy.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker)](https://www.docker.com/)
[![Pytest](https://img.shields.io/badge/Testing-Pytest-16A34A?style=for-the-badge&logo=pytest)](https://pytest.org/)

An AI-powered, domain-agnostic lead qualification and automation system designed to help businesses identify high-value prospects, automate sales workflows, and improve customer response times.

The platform combines Large Language Models (LLMs), explainable lead scoring, Retrieval-Augmented Generation (RAG), secure API design, and Human-in-the-Loop (HITL) approval workflows.

---

## Overview

Modern businesses receive hundreds of customer inquiries across different channels. Manually reviewing every inquiry wastes time and makes it difficult to identify high-intent prospects.

The AI Lead Qualification & Automation Agent addresses this challenge by automatically analyzing incoming inquiries, evaluating customer intent, assigning transparent lead scores, matching relevant business offerings, and routing qualified leads for further action.

### Key Features

- **Multi-Channel Lead Ingestion:** Accepts inquiries through web forms, WhatsApp, email, and REST APIs.
- **AI-Powered Extraction:** Uses Google Gemini to extract structured information from unstructured customer messages.
- **Prompt Injection Defense:** Applies input isolation and validation techniques to reduce prompt-injection risks.
- **Explainable Lead Scoring:** Assigns scores from 0–100 using transparent business rules.
- **Lead Classification:** Categorizes leads as HOT, WARM, COLD, or ESCALATED.
- **Domain-Agnostic RAG:** Matches customer requirements against configurable business catalogs.
- **Grounded AI Responses:** Generates responses using verified business information.
- **Human-in-the-Loop:** Requires human approval for important customer-facing decisions.
- **Database Persistence:** Stores lead information and audit records using SQLAlchemy.
- **Workflow Automation:** Integrates with n8n through webhooks.
- **Offline Fallback:** Supports deterministic extraction when the external AI service is unavailable.
- **Operator Dashboard:** Provides a centralized interface for reviewing and managing leads.

---

## System Architecture

```text
        CUSTOMER INQUIRIES
    Web / WhatsApp / Email / API
                 |
                 v
        FASTAPI GATEWAY
      Input Validation & Security
                 |
        +--------+--------+
        |                 |
        v                 v
   AI EXTRACTION       RAG ENGINE
   Gemini 2.5 Flash    Business Catalog
        |                 |
        +--------+--------+
                 |
                 v
       EXPLAINABLE SCORING
           Engine (0-100)
                 |
        +--------+--------+
        |                 |
        v                 v
   DATABASE           N8N WEBHOOK
   SQLAlchemy         Automation
        |
        v
   OPERATOR DASHBOARD
        |
        v
   HUMAN APPROVAL
```

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.11+ |
| Backend Framework | FastAPI |
| AI Model | Google Gemini 2.5 Flash |
| AI Integration | Google GenAI SDK |
| Data Validation | Pydantic v2 |
| Database ORM | SQLAlchemy 2.0 |
| Databases | SQLite / PostgreSQL |
| Retrieval System | Custom RAG Catalog Matcher |
| Automation | n8n |
| Frontend | HTML, CSS, JavaScript |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |

---

## Core Engineering Capabilities

### 1. AI-Powered Lead Extraction

Processes unstructured customer messages and extracts useful information, including:

- Customer requirements
- Budget expectations
- Purchase intent
- Urgency level
- Preferred communication channel

### 2. Explainable Lead Scoring

Each lead receives a score between 0 and 100.

| Classification | Score | Meaning |
|---|---:|---|
| HOT | 75–100 | High-priority potential customer |
| WARM | 40–74 | Interested customer requiring follow-up |
| COLD | 0–39 | Low-intent or incomplete inquiry |
| ESCALATED | Override | Requires human review |

The scoring engine combines AI-extracted signals with deterministic business rules to provide transparent and auditable decisions.

### 3. Retrieval-Augmented Generation (RAG)

The RAG component matches customer requirements against available business catalogs.

Supported catalog examples:

- General Services
- Real Estate
- Custom Business Profiles

The system uses catalog information to improve recommendation relevance and reduce unsupported pricing claims.

### 4. Security & AI Guardrails

Security mechanisms include:

- Pydantic request validation
- Input sanitization
- Prompt-injection isolation
- API rate limiting
- Environment-based secret management
- Human approval for sensitive workflows

### 5. Human-in-the-Loop Automation

High-priority and escalated leads can be routed for human review before important customer-facing actions are performed.

### 6. n8n Workflow Integration

Webhook integration enables further automation, including:

- CRM updates
- Email notifications
- WhatsApp workflows
- Sales team notifications
- Follow-up automation

---

## Project Structure

```text
ai-lead-qualification-agent/
│
├── ai/
│   ├── extractor.py
│   ├── reply_generator.py
│   └── scorer.py
│
├── backend/
│   ├── config.py
│   ├── main.py
│   ├── schemas.py
│   └── webhook.py
│
├── data/
│   └── catalogs/
│
├── database/
│   ├── models.py
│   └── session.py
│
├── frontend/
│   └── index.html
│
├── rag/
│   └── catalog_matcher.py
│
├── tests/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## Installation & Setup

### Prerequisites

- Python 3.11 or higher
- Git
- pip
- Docker (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/bilalsadozai-eng/ai-lead-qualification-agent.git

cd ai-lead-qualification-agent
```

### 2. Create a Virtual Environment

**Windows PowerShell**

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv venv

source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your environment file:

```bash
cp .env.example .env
```

For Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure your `.env` file:

```env
APP_ENV=development

DATABASE_URL=sqlite:///./leads.db

LLM_API_KEY=your_google_gemini_api_key

LLM_MODEL=gemini-2.5-flash

BUSINESS_PROFILE=general_service

N8N_WEBHOOK_URL=http://localhost:5678/webhook-test/new-lead
```

Never commit your actual API keys or secrets to GitHub.

### 5. Run the Application

```bash
uvicorn backend.main:app --reload
```

Access the application:

| Service | URL |
|---|---|
| Operator Dashboard | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |

---

## Docker Deployment

Launch the application using Docker Compose:

```bash
docker compose up --build
```

Available services:

| Service | Endpoint |
|---|---|
| FastAPI Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| n8n Dashboard | http://localhost:5678 |
| PostgreSQL | localhost:5432 |

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Operator Dashboard |
| GET | `/health` | Application Health Check |
| POST | `/api/v1/leads` | Submit and qualify a lead |
| GET | `/api/v1/leads` | Retrieve all leads |
| GET | `/api/v1/leads/{lead_id}` | Retrieve lead details |
| PATCH | `/api/v1/leads/{lead_id}/status` | Update lead status |

### Example API Request

**POST `/api/v1/leads`**

```json
{
  "customer_name": "Ayesha Siddiqui",
  "contact_info": "ayesha@techcorp.pk",
  "channel": "web_form",
  "raw_message": "We need an AI lead qualification and automation system for our sales team. Our budget is $2,200 and we need it urgently. Please contact us through WhatsApp."
}
```

---

## Testing

Run the automated test suite:

```bash
pytest -v
```

The tests are intended to cover:

- Request schema validation
- AI extraction
- Prompt-injection handling
- Deterministic fallback
- Lead scoring
- Escalation logic
- RAG catalog matching
- Database persistence
- Audit logging
- Webhook integration

---

## Customization

The system is designed to support different business domains.

To add a new business domain:

1. Create a JSON catalog inside `data/catalogs/`.
2. Define business services, pricing, keywords, and relevant information.
3. Configure the `BUSINESS_PROFILE` environment variable.
4. Restart the application.

This architecture allows businesses to customize their lead qualification workflows without changing the core application logic, provided the catalog schema is compatible.

---

## Business Impact

The project aims to help businesses:

- Reduce manual lead qualification.
- Identify high-intent customers faster.
- Improve sales team productivity.
- Standardize customer inquiry processing.
- Reduce unsupported AI-generated business claims.
- Automate repetitive sales workflows.
- Maintain human oversight of important decisions.

---
## 🚀 Live Demo
**Live App:** https://ai-lead-qualification-agent-088d5.containers.snapdeploy.app
*(Note: Hosted on a free tier container — initial wake-up may take 30–60 seconds on the first request.)*

## Future Improvements

- WhatsApp Business API integration.
- Email-based lead ingestion.
- Advanced vector database integration.
- Semantic search using embeddings.
- Multi-agent sales workflows.
- CRM integrations.
- Advanced analytics and reporting.
- Role-based access control.
- Production-grade authentication and monitoring.

---

## Author

**Muhammad Bilal Waheed**

AI & Machine Learning Engineer

- GitHub: [@bilalsadozai-eng](https://github.com/bilalsadozai-eng)
- LinkedIn: [Muhammad Bilal Waheed](https://www.linkedin.com/in/m-bilal-waheed-39a474391/)

---

## License

This project is intended for educational, research, and development purposes. A formal open-source license can be added when the project licensing terms are finalized.

---

**Built with Python, AI, and Automation.**
