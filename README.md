# AI Lead Qualification & Automation Agent

A domain-agnostic, production-ready AI system that ingests raw customer inquiries across channels, extracts structured requirements with prompt-injection defenses, computes explainable qualification scores, retrieves verified catalog offerings via RAG, drafts grounded responses, and routes high-value or sensitive leads through a Human-in-the-Loop Command Center and n8n automation workflows.

## Architecture
- FastAPI Backend (backend/): Async REST API with Pydantic v2 validation, per-IP rate limiting, and resilient n8n webhook dispatcher.
- AI Qualification Engine (ai/): Structured extraction via Gemini 2.5 Flash (with offline fallback), XML prompt-injection escaping, explainable 0-100 scoring, and grounded reply drafting.
- Domain-Agnostic RAG (rag/): JSON-driven business catalogs (general_service, real_estate) with keyword and budget ranking.
- Persistence & Audit Trail (database/): SQLAlchemy 2.0 ORM supporting PostgreSQL and SQLite with immutable LeadAuditLog tracking.
- Operator Command Center (frontend/index.html): Zero-dependency dark-mode dashboard served at / for live inquiry testing, score inspection, and human approval.

## Quick Start
1. python -m venv venv
2. .\venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. Copy-Item .env.example .env
5. pytest -v
6. uvicorn backend.main:app --reload

Open http://localhost:8000 for the Command Center, or http://localhost:8000/docs for Swagger API docs.
