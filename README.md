@'
# AI Lead Qualification & Automation Agent

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Google GenAI](https://img.shields.io/badge/Gemini_2.5_Flash-Structured_AI-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![SQLAlchemy 2.0](https://img.shields.io/badge/SQLAlchemy_2.0-PostgreSQL_%7C_SQLite-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Docker Compose](https://img.shields.io/badge/Docker-Production_Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Tests Passing](https://img.shields.io/badge/Pytest-18%2F18_Passed-16A34A?style=for-the-badge&logo=pytest&logoColor=white)](#testing--quality-assurance)

An enterprise-grade, **domain-agnostic AI Lead Qualification & Automation Engine** engineered to eliminate manual sales triage, neutralize prompt-injection attacks, ground responses strictly in verified business catalogs via RAG, and enforce **Human-in-the-Loop (HITL)** governance before high-stakes customer outreach.

---

## Executive Overview

Modern revenue teams lose high-intent deals to slow response times while wasting hours on unqualified inquiries. Unlike naive LLM wrappers that hallucinate pricing or leak system instructions, this system separates **probabilistic extraction** from **deterministic business logic**:

1. **Multi-Channel Lead Ingestion:** Accepts inquiries from Web Forms, WhatsApp, Email, and REST APIs with strict Pydantic v2 schema validation and per-IP rate limiting.
2. **Adversarial Prompt-Injection Defense:** Isolates untrusted user input inside escaped XML boundaries (`<untrusted_inquiry>`) and enforces deterministic fallback parsing when external LLM APIs are unavailable.
3. **Explainable Hybrid Scoring (0–100):** Combines LLM-extracted signals (intent clarity, budget tier, urgency, contact channel) with transparent, auditable rule-based point breakdowns (`HOT`, `WARM`, `COLD`, `ESCALATED`).
4. **Domain-Agnostic RAG Catalog Matching:** Dynamically switches business knowledge bases (`general_service`, `real_estate`, or custom JSON profiles) to rank verified offerings by semantic keyword overlap and budget compatibility.
5. **Human-in-the-Loop Command Center & n8n Orchestration:** Automatically routes `HOT` (75+) and `ESCALATED` leads for manager approval via a zero-dependency dark-mode dashboard while dispatching resilient, retry-backed webhooks to **n8n**.

---

## System Architecture

```text
+-----------------------------------------------------------------------------------+
|                        INBOUND CHANNELS (Web / WhatsApp / Email / API)            |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|  FastAPI Gateway (backend/main.py)                                                |
|  • Pydantic v2 Input Sanitization   • In-Memory Per-IP Rate Limiter               |
+-----------------------------------------+-----------------------------------------+
                                          |
                     +--------------------+--------------------+
                     v                                         v
+---------------------------------------+   +---------------------------------------+
|  AI Extraction & Defense (ai/)        |   |  Domain-Agnostic RAG (rag/)           |
|  • XML Tag Prompt-Injection Escaping  |   |  • JSON Catalog Loader                |
|  • Gemini 2.5 Flash Structured Output |   |  • Keyword + Budget Compatibility     |
|  • Deterministic Offline Fallback     |   |  • Verified Pricing Grounding         |
+--------------------+------------------+   +-------------------+-------------------+
                     |                                        |
                     +--------------------+-------------------+
                                          v
+-----------------------------------------------------------------------------------+
|  Explainable Scoring & Routing Engine (ai/scorer.py)                              |
|  • 0–100 Transparent Point Attribution  • Automatic Escalation Override           |
+--------------------+--------------------+-----------------------------------------+
                     |                    |
                     v                    v
+--------------------------------+  +-----------------------------------------------+
|  SQLAlchemy 2.0 Persistence    |  |  n8n Webhook Dispatcher (backend/webhook.py)  |
|  • PostgreSQL / SQLite         |  |  • Exponential Backoff Retries                |
|  • Immutable LeadAuditLog      |  |  • CRM / Slack / WhatsApp Automation          |
+--------------------+-----------+  +-----------------------------------------------+
                     |
                     v
+-----------------------------------------------------------------------------------+
|  Operator Command Center UI (frontend/index.html)                                 |
|  • Live Inquiry Simulator  • Score & RAG Inspector  • Human Approve/Reject Gate   |
+-----------------------------------------------------------------------------------+
