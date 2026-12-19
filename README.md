# HRULEX — Agentic HR Policy & Employee Support Assistant

An end-to-end Forward Deployed Engineering (FDE) project that transforms enterprise HR documentation into an intelligent employee-support system using Agentic RAG, LangGraph, Groq, Pinecone, Tavily, and FastAPI.

HRULEX helps employees find reliable answers from internal company policies first, intelligently falls back to external information when necessary, and uses evidence evaluation to reduce unsupported responses.

---

## 1. The Business Problem

### Customer

**NovaRetail** — a fictional retail organization with approximately 3,000 employees.

### The Challenge

HR teams manage a large collection of internal documents, including:

- Employee leave and attendance policies
- Remote-work guidelines
- Payroll and compensation information
- Employee benefits
- Onboarding procedures
- Workplace conduct policies
- HR operations and support runbooks

Despite having these documents, employees frequently contact HR for answers to repetitive questions.

Traditional keyword search often returns irrelevant documents, while generic AI chatbots can produce answers that are inaccurate or unsupported by company policies.

Another challenge arises when employees ask about current public information that may not exist in the internal knowledge base.

### The Solution

HRULEX introduces an Agentic RAG workflow that:

1. Understands and routes incoming employee questions.
2. Retrieves relevant information from the private HR knowledge base.
3. Evaluates whether retrieved evidence is sufficient.
4. Uses external web search only when internal evidence is insufficient.
5. Grades external evidence before generating an answer.
6. Rewrites ambiguous or unsuccessful queries and retries retrieval.
7. Generates answers grounded in available evidence.
8. Exposes the agent's decision path for transparency and debugging.

The objective is to make HR information easier to access while reducing unsupported answers and unnecessary HR support requests.

---

## 2. Why This Is an FDE Project

Building an LLM-powered chatbot is only one part of solving an enterprise problem.

This project follows a broader Forward Deployed Engineering approach: understanding a business problem, designing a solution, integrating enterprise knowledge, building an agentic workflow, developing an API and user interface, and making the solution usable.

**Engineering lifecycle:**

```text
Business Problem Discovery
          ↓
Requirements & Solution Design
          ↓
Enterprise Knowledge Integration
          ↓
Agentic RAG Development
          ↓
API & Backend Engineering
          ↓
Frontend Development
          ↓
Testing & Auditability
          ↓
Deployment & Iteration
```

---

## 3. System Architecture

![HRULEX System Architecture](docs/architecture.png)

### High-Level Architecture

```text
             Employee / HR User
                     |
                     v
          HTML / CSS / JavaScript
                     |
                     v
                 FastAPI
                     |
                     v
           LangGraph Controller
                     |
              Question Routing
                     |
                     v
           Private HR Knowledge Base
                     |
                  Pinecone
                     |
              Evidence Grading
                     |
             +-------+-------+
             |               |
           GOOD             WEAK
             |               |
             v               v
       Groq LLM          Tavily Search
             |               |
             |          Evidence Grading
             |               |
             |          +----+----+
             |          |         |
             |        GOOD       WEAK
             |          |         |
             |          v         v
             |      Groq LLM   Query Rewrite
             |                    |
             |                    v
             |              Retry Retrieval
             |                    |
             +---------+----------+
                       |
                       v
                Grounded Answer
                       |
                       v
                 Employee UI
```

---

## 4. Agentic RAG Workflow

Unlike a conventional RAG pipeline, HRULEX uses LangGraph to make conditional decisions throughout the retrieval and generation process.

### Workflow

**Step 1 — Question Routing**

The system identifies whether the incoming message is a greeting/simple interaction or an HR-related question.

Simple interactions can be answered directly without unnecessary retrieval.

**Step 2 — Private Knowledge Retrieval**

For HR questions, the system searches the company's private Pinecone knowledge base.

**Step 3 — Private Evidence Grading**

The retrieved documents are evaluated for relevance and usefulness.

- GOOD: Sufficient evidence is available to generate an answer from internal HR documents.
- WEAK: Internal evidence is insufficient, so the workflow moves to external search.

**Step 4 — External Web Search**

Tavily is invoked only when the private knowledge base cannot sufficiently answer the question.

This prevents unnecessary external searches when company policies already contain the required information.

**Step 5 — Web Evidence Grading**

Retrieved web results are evaluated before answer generation.

Relevant external evidence can be used to generate an answer, clearly identified as external information requiring HR validation.

**Step 6 — Query Rewriting**

When evidence remains insufficient, the agent rewrites the original question and retries private knowledge retrieval.

**Step 7 — Final Answer**

The workflow generates a grounded answer when sufficient evidence exists. Otherwise, it returns an insufficient-evidence response rather than inventing policy details.

### Workflow Visualization

```text
                Employee Question
                       |
                       v
                 Question Router
                       |
              +--------+--------+
              |                 |
           Simple             HR Query
              |                 |
              v                 v
         Direct Answer    Private KB Retrieval
                                |
                                v
                         Grade KB Evidence
                                |
                       +--------+--------+
                       |                 |
                      GOOD              WEAK
                       |                 |
                       v                 v
                 Private Answer    Tavily Search
                                         |
                                         v
                                  Grade Web Evidence
                                         |
                                  +------+------+
                                  |             |
                                 GOOD          WEAK
                                  |             |
                                  v             v
                             Web Answer    Rewrite Query
                                                |
                                                v
                                         Retry Private KB
                                                |
                                                v
                                         Retry Limit Check
                                                |
                                                v
                                      Answer / Insufficient
```

---

## 5. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Agent orchestration | LangGraph | Stateful workflows and conditional routing |
| LLM inference | Groq | Question routing, grading, rewriting and generation |
| Embeddings | Hugging Face Sentence Transformers | Semantic text embeddings |
| Embedding model | all-MiniLM-L6-v2 | Text vector generation |
| Vector database | Pinecone | Private HR knowledge storage and retrieval |
| External search | Tavily | Conditional web-search fallback |
| Backend | FastAPI | REST API and application services |
| Frontend | HTML, CSS, JavaScript | Employee-facing interface |
| Audit logging | SQLite | Workflow and decision-path logging |
| Deployment | Docker | Containerized application packaging |

**Important:** HRULEX uses Groq for LLM inference and Hugging Face for embeddings. OpenAI APIs and OpenAI embedding models are not part of this implementation.

---

## 6. Project Structure

```text
HRULEX/
│
├── app/
│   ├── api/
│   │   └── routes.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── logging.py
│   │
│   ├── rag/
│   │   ├── state.py
│   │   ├── vectorstore.py
│   │   └── workflow.py
│   │
│   ├── services/
│   │   ├── audit.py
│   │   └── ingestion.py
│   │
│   └── main.py
│
├── data/
│   └── sample_kb/
│       ├── company_hr_handbook.md
│       └── hr_operations_runbook.md
│
├── docs/
│   ├── architecture.png
│   └── images/
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
├── templates/
│   └── index.html
│
├── uploads/
│
├── .env.example
├── .gitignore
├── Dockerfile
├── ingest_sample_kb.py
├── requirements.txt
├── run.py
└── README.md
```

---

## 7. Getting Started

### Prerequisites

- Python 3.10+
- Groq API key
- Pinecone API key
- Tavily API key

### Step 1 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/hrulex-agentic-rag.git

cd hrulex-agentic-rag
```

### Step 2 — Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables

Create a `.env` file using `.env.example`.

```env
# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model

# Hugging Face Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=hrulex-kb
PINECONE_NAMESPACE=company-hr-kb

# Tavily
TAVILY_API_KEY=your_tavily_api_key

# Application
APP_ENV=development
ADMIN_API_KEY=change-me-before-use
```

Use the model identifier supported by your Groq account and application configuration.

### Step 5 — Ingest Sample HR Documents

```bash
python ingest_sample_kb.py
```

This loads the sample HR knowledge documents, generates embeddings and indexes them in Pinecone.

### Step 6 — Run the Application

```bash
python run.py
```

Open the application:

```text
http://127.0.0.1:8080
```

FastAPI documentation:

```text
http://127.0.0.1:8080/docs
```

---

## 8. Demo Scenarios

The following scenarios demonstrate the agent's decision-making capabilities.

### Scenario 1 — Private Knowledge Base Success

**Question:**

"How many annual leave days do employees receive?"

**Expected workflow:**

```text
Question Router
      ↓
Private KB Retrieval
      ↓
Evidence Grading → GOOD
      ↓
Groq Answer Generation
      ↓
Grounded HR Response
```

The system should answer using internal HR policy without invoking Tavily.

### Scenario 2 — Internal Company Policy

**Question:**

"How many days per week can I work remotely?"

**Expected result:**

The agent retrieves the relevant remote-work policy and generates an answer based on internal company documentation.

### Scenario 3 — External Information Fallback

**Question:**

"What are the latest public holiday rules in Bangladesh?"

**Expected workflow:**

```text
Question Router
      ↓
Private KB Retrieval
      ↓
Evidence Grading → WEAK
      ↓
Tavily Web Search
      ↓
Web Evidence Grading → GOOD
      ↓
Groq Answer Generation
      ↓
External Information + HR Validation Notice
```

The system uses external information when private company documentation is insufficient and clearly distinguishes it from official company policy.

### Scenario 4 — Query Rewriting

**Question:**

"What happens if mine is wrong?"

**Expected behavior:**

The question is ambiguous. The agent can rewrite it, retry private retrieval and evaluate the available evidence.

If sufficient evidence cannot be found within the configured retry limit, the system returns an insufficient-evidence response.

---

## 9. UI Showcase

HRULEX includes a web-based interface designed to make enterprise HR knowledge accessible through a conversational experience.

The interface provides an employee-facing interaction layer for submitting questions and viewing responses.

### Application Overview

![HRULEX Application UI](docs/images/hrulex-dashboard.png)

### HR Knowledge Conversation

![HRULEX Chat Interface](docs/images/hrulex-chat.png)

### Agent Workflow & Decision Path

![HRULEX Agent Workflow](docs/images/hrulex-workflow.png)

> Replace these image paths with actual screenshots captured from the running application. Additional screenshots can be added to showcase document management, responses and other implemented features.

---

## 10. Key Engineering Concepts Demonstrated

Through this project, the following concepts are explored and implemented:

- Agentic RAG architecture
- Stateful AI workflows with LangGraph
- Conditional routing and decision-making
- Semantic search and vector retrieval
- Evidence relevance grading
- Query rewriting and retrieval retries
- Conditional external search integration
- Grounded LLM response generation
- API development with FastAPI
- Frontend and backend integration
- Knowledge ingestion and vector indexing
- Application logging and observability

---

## 11. Project Scope & Limitations

HRULEX is a portfolio and learning project built around a fictional company's HR knowledge base.

- NovaRetail and its HR policies are fictional.
- External web information should not be treated as official company policy.
- Public regulatory information requires validation by qualified HR personnel.
- The application is an engineering demonstration, not a production-certified HR compliance system.
- Authentication, authorization, secrets management and infrastructure hardening must be reviewed before any real organizational deployment.

---

## Built As An FDE Portfolio Project

HRULEX demonstrates how an enterprise problem can be translated into an AI-powered application by combining retrieval, agent orchestration, API engineering, frontend development and external knowledge integration.

**The goal is not just to build a chatbot, but to engineer a system that knows when to retrieve, when to search, when to retry, and when the available evidence is insufficient.**
