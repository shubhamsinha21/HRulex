# HRULEX — Agentic HR Policy & Employee Support Assistant

HRULEX is an end-to-end Forward Deployed Engineering (FDE) portfolio project that demonstrates how an enterprise HR support workflow can be engineered using Agentic RAG, LangGraph, FastAPI, and modern web technologies.

Built around a fictional organization, **NovaRetail Technologies**, HRULEX allows employees to interact with internal HR documentation through a conversational interface, while enforcing role-based and department-based document access.

The system also supports public-information queries through external web search, keeping internal company knowledge separate from public sources.

---

## 1. The Business Problem

### Customer Context

**NovaRetail Technologies** is a fictional organization with approximately 3,000 employees.

Its HR team manages documentation covering:

- Leave and attendance policies
- Remote-work guidelines
- Payroll and employee benefits
- Onboarding procedures
- Workplace conduct
- HR operations and support procedures

Employees often contact HR for repetitive questions whose answers already exist in company documentation.

Traditional keyword search can make relevant information difficult to find, while generic AI chatbots may generate answers that are not supported by official company policies.

### The Solution

HRULEX provides an internal HR support assistant that:

1. Retrieves relevant information from private HR documents.
2. Enforces access permissions based on employee roles and departments.
3. Evaluates retrieved evidence before generating an answer.
4. Uses external web search for public-information questions.
5. Returns source-backed responses and execution traces.
6. Maintains conversation context across chat sessions.
7. Allows HR Admins to upload and ingest additional documents.

The system is designed to avoid inventing company policies when supporting evidence is unavailable.

---

## 2. System Architecture

![HRULEX System Architecture](docs/Architecture.png)

### Application Architecture

```text
                 Employee / HR Admin
                         |
                         v
                  React Frontend
                         |
                         v
                    FastAPI
                         |
              Authentication & RBAC
                         |
                         v
                 LangGraph Workflow
                         |
                   Question Routing
                         |
             +-----------+-----------+
             |                       |
        Internal HR Query       Public Query
             |                       |
             v                       v
       Pinecone Retrieval       Tavily Search
             |                       |
             v                       v
       Access Filtering         Web Evidence
             |                   Evaluation
             v                       |
       Evidence Evaluation          |
             |                       |
             v                       v
        Groq Generation        Groq Generation
             |                       |
             +-----------+-----------+
                         |
                         v
                  Final Response
                         |
                         v
                React Chat Interface
```

---

## 3. Agentic RAG Workflow

HRULEX uses LangGraph to coordinate question routing, retrieval, evidence evaluation, and answer generation.

### Internal HR Questions

```text
Employee Question
       |
       v
Question Routing
       |
       v
Private HR Knowledge Base
       |
       v
Pinecone Retrieval
       |
       v
Role & Department Filtering
       |
       v
Evidence Evaluation
       |
   +---+---+
   |       |
  GOOD    WEAK
   |       |
   v       v
 Groq    Insufficient
 Answer  Evidence Response
```

Internal HR questions are answered using the company's private knowledge base.

If the retrieved evidence is insufficient, HRULEX returns an insufficient-evidence response instead of searching the public web for internal company policies.

### Public-Information Questions

```text
Public Information Question
           |
           v
      Question Router
           |
           v
       Tavily Search
           |
           v
    Web Evidence Evaluation
           |
       +---+---+
       |       |
      GOOD    WEAK
       |       |
       v       v
    Groq     Insufficient
    Answer   Evidence Response
```

Public-information questions, such as current regulatory information or public developments, can use Tavily.

This separation helps prevent external information from being mistaken for official company policy.

### Conversation Context

HRULEX also maintains conversation history and uses previous messages to understand follow-up questions.

For example, an employee can ask a follow-up about an earlier leave-policy response without repeating the complete question.

---

## 4. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 19, Vite | Employee and HR Admin interface |
| Styling | Tailwind CSS 4 | UI styling |
| Backend | FastAPI | REST API and application services |
| Agent orchestration | LangGraph | Stateful workflow and conditional routing |
| LLM inference | Groq | Routing, evidence evaluation and response generation |
| LLM model | `openai/gpt-oss-120b` | Language model served through Groq |
| Embeddings | Hugging Face | Semantic text embeddings |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | 384-dimensional embeddings |
| Vector database | Pinecone | HR document retrieval |
| External search | Tavily | Public-information search |
| Relational database | PostgreSQL | Users, sessions, chat and document metadata |
| ORM and migrations | SQLAlchemy, Alembic | Database operations and schema migrations |
| Authentication | Session cookies, Argon2 | Authentication and password hashing |
| Document storage | Local Storage, Supabase S3 | Uploaded document storage |
| Audit logging | SQLite | Application audit events |
| Containerization | Docker, Docker Compose | Backend and database environment |
| Package management | uv, npm | Python and frontend dependencies |

**LLM and embedding distinction:** Groq is used for LLM inference. Hugging Face Sentence Transformers generates embeddings. HRULEX does not use the OpenAI API.

---

## 5. Key Features

### Employee Experience
- Secure employee login and logout.
- Conversational HR support.
- Context-aware follow-up questions.
- Chat session history.
- Source-backed answers.
- Clear insufficient-evidence responses.

### HR Admin Capabilities
- HR Admin authentication.
- Invitation-based employee registration.
- HR document upload and ingestion.
- Document visibility configuration.
- Role- and department-based access restrictions.

### Agent Workflow
- Conditional question routing.
- Private knowledge retrieval.
- Public web search.
- Evidence evaluation.
- Query rewriting and retrieval retries where configured.
- Workflow execution trace.

### Access Control
- Employee and HR Admin roles.
- Department-level document filtering.
- Restricted document visibility.
- Session ownership validation.
- Admin-only document ingestion.

---

## 6. Project Structure

The following is the cleaned source structure based on the current repository. Generated files, dependencies, build output, caches, and runtime uploads are excluded.

```text
HRULEX/
│
├── alembic/
│   ├── versions/
│   │   └── 6546476c4209_create_initial_hrulex_database_tables.py
│   ├── env.py
│   └── script.py.mako
│
├── app/
│   ├── api/
│   │   ├── auth.py
│   │   ├── dependencies.py
│   │   └── routes.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── logging.py
│   │
│   ├── models/
│   │   ├── audit.py
│   │   ├── base.py
│   │   ├── chat.py
│   │   ├── document.py
│   │   ├── invitation.py
│   │   ├── session.py
│   │   └── user.py
│   │
│   ├── rag/
│   │   ├── state.py
│   │   ├── vectorstore.py
│   │   └── workflow.py
│   │
│   ├── schemas/
│   │   └── auth.py
│   │
│   ├── services/
│   │   ├── audit.py
│   │   ├── ingestion.py
│   │   ├── security.py
│   │   └── storage.py
│   │
│   └── main.py
│
├── data/
│   └── sample_kb/
│       ├── company_hr_handbook.md
│       └── hr_operations_runbook.md
│
├── docs/
│   ├── Architecture.png
│   └── Enterprise_HR_Agentic_RAG_Problem_Statement_DigitalOcean.pdf
│
├── frontend/
│   ├── public/
│   │   ├── favicon.svg
│   │   └── icons.svg
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── AgentTrace.jsx
│   │   │   ├── ChatInput.jsx
│   │   │   ├── ChatMessage.jsx
│   │   │   ├── ChatWindow.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   └── UploadModal.jsx
│   │   │
│   │   ├── services/
│   │   │   └── api.js
│   │   │
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── eslint.config.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── scripts/
│   └── create_admin.py
│
├── tests/
│   ├── config_test.py
│   ├── conftest.py
│   ├── ingestion_test.py
│   ├── test_auth.py
│   ├── test_chat.py
│   └── test_document_acl.py
│
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── ingest_sample_kb.py
├── main.py
├── run.py
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── LICENSE
└── README.md
```

---

## 7. Running HRULEX Locally

The primary project walkthrough and demonstration use the local development environment.

### Prerequisites

Install the following:

- Python 3.13+
- uv
- Node.js and npm
- Docker Desktop
- Groq API key
- Pinecone API key
- Tavily API key

### Step 1 — Clone the Repository

```bash
git clone https://github.com/shubhamsinha21/yt.git

cd yt
```

### Step 2 — Configure Environment Variables

Create a local environment file:

```bash
cp .env.example .env
```

Configure your API keys and local development settings.

The following are the important local settings:

```env
# Application
APP_ENV=development

# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

# Tavily
TAVILY_API_KEY=your_tavily_api_key

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=hrulex-kb
PINECONE_NAMESPACE=company-hr-kb-acl-v1

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Local PostgreSQL
DATABASE_URL=postgresql+psycopg://hrulex_user:local_dev_password@localhost:5432/hrulex

# Local document storage
STORAGE_BACKEND=local

# Local frontend origin
CORS_ORIGINS=["http://localhost:5173"]

# Local session cookie settings
SESSION_COOKIE_SECURE=false
SESSION_COOKIE_SAMESITE=lax
```

Keep your actual API credentials in `.env`. Never commit this file to GitHub.

### Step 3 — Start PostgreSQL

From the project root:

```bash
docker compose up -d postgres
```

Check the running container:

```bash
docker compose ps
```

### Step 4 — Install Backend Dependencies

```bash
uv sync
```

### Step 5 — Apply Database Migrations

```bash
uv run alembic upgrade head
```

This creates the required application tables in PostgreSQL.

### Step 6 — Create the Initial HR Admin

```bash
uv run python scripts/create_admin.py
```

Enter the administrator details when prompted.

### Step 7 — Ingest Sample HR Documents

```bash
uv run python ingest_sample_kb.py
```

This loads the sample HR handbook and HR operations runbook into Pinecone.

**Pinecone requirement:** Create the `hrulex-kb` index with a dimension of `384` to match the configured embedding model.

### Step 8 — Start the Backend

```bash
uv run python run.py
```

The FastAPI backend runs at:

```text
http://127.0.0.1:8080
```

API documentation:

```text
http://127.0.0.1:8080/docs
```

### Step 9 — Start the Frontend

Open a second terminal:

```bash
cd frontend

npm install

npm run dev
```

The React application runs at:

```text
http://localhost:5173
```

Log in using the HR Admin account created earlier.

The HR Admin can invite employees, and employees can register through the invitation flow.

---

## 8. Infrastructure Setup & Deployment

HRULEX was configured using separate infrastructure services for application hosting, database persistence, document storage, vector retrieval, model inference, and external search.

The deployment architecture uses:

| Service | Responsibility |
|---|---|
| Supabase | PostgreSQL database and S3-compatible document storage |
| Render | FastAPI backend hosting |
| Cloudflare Workers | React frontend hosting |
| Pinecone | Vector database |
| Groq | LLM inference |
| Tavily | Public web search |

### 8.1 Supabase — PostgreSQL and Document Storage

Supabase provides the relational database and S3-compatible storage used by the application.

**A. Create the Supabase project**

1. Sign in to Supabase.
2. Create a new project.
3. Select the project region.
4. Set and securely store the database password.
5. Wait for the database to finish provisioning.

**B. Get the PostgreSQL connection string**

1. Open the Supabase project.
2. Navigate to **Connect**.
3. Select **Session Pooler**.
4. Copy the PostgreSQL connection string.
5. Replace the password placeholder with your database password.

The application uses the SQLAlchemy-compatible format:

```env
DATABASE_URL=postgresql+psycopg://postgres.<PROJECT_REF>:<URL_ENCODED_PASSWORD>@<POOLER_HOST>:5432/postgres?sslmode=require
```

URL-encode special characters in the password before inserting it into the connection string.

**C. Create the document storage bucket**

1. Open **Storage** in the Supabase dashboard.
2. Create a bucket named:

```text
hrulex-documents
```

3. Keep the bucket private.
4. Open the S3 access keys section.
5. Generate the S3 access credentials.
6. Store the access key and secret securely.

**D. Configure S3-compatible storage**

Use the Supabase S3 endpoint and region:

```env
STORAGE_BACKEND=s3

S3_REGION=eu-west-1
S3_BUCKET=hrulex-documents

S3_ENDPOINT=https://<PROJECT_REF>.storage.supabase.co/storage/v1/s3

S3_ACCESS_KEY_ID=your_s3_access_key
S3_SECRET_ACCESS_KEY=your_s3_secret_key
```

The endpoint format above is for the project's Supabase S3-compatible storage interface.

**E. Apply database migrations**

With the production database connection configured:

```bash
uv run alembic upgrade head
```

This creates the required application tables in Supabase PostgreSQL.

---

### 8.2 Render — Backend Deployment

Render hosts the FastAPI backend using the repository's Dockerfile.

**A. Create the backend service**

1. Sign in to Render.
2. Select **New → Web Service**.
3. Connect the GitHub repository.
4. Select the `main` branch.
5. Configure the service:

| Setting | Value |
|---|---|
| Service name | `hrulex-api` |
| Runtime | Docker |
| Branch | `main` |
| Dockerfile path | `./Dockerfile` |
| Build command | Leave blank |
| Start command | Leave blank |

The Dockerfile defines the application startup command.

**B. Configure environment variables**

Add the following variables in the Render service's Environment section.

```env
APP_ENV=production

# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

# Tavily
TAVILY_API_KEY=your_tavily_api_key

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=hrulex-kb
PINECONE_NAMESPACE=company-hr-kb-acl-v1

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Supabase PostgreSQL
DATABASE_URL=postgresql+psycopg://postgres.<PROJECT_REF>:<URL_ENCODED_PASSWORD>@<POOLER_HOST>:5432/postgres?sslmode=require

# Supabase S3 Storage
STORAGE_BACKEND=s3
S3_REGION=eu-west-1
S3_BUCKET=hrulex-documents
S3_ENDPOINT=https://<PROJECT_REF>.storage.supabase.co/storage/v1/s3
S3_ACCESS_KEY_ID=your_s3_access_key
S3_SECRET_ACCESS_KEY=your_s3_secret_key

# Session
SESSION_COOKIE_NAME=hrulex_session
SESSION_MAX_AGE=604800
SESSION_COOKIE_SECURE=true
SESSION_COOKIE_SAMESITE=none

# Observability
LANGSMITH_TRACING=false
```

Configure `CORS_ORIGINS` after creating the frontend Worker:

```env
CORS_ORIGINS=["<YOUR_CLOUDFLARE_WORKER_ORIGIN>"]
```

Use the actual frontend origin in the Render environment. Do not include a trailing slash.

Add secret values through Render's Environment dashboard rather than committing them to the repository.

**C. Deploy the backend**

1. Save the environment variables.
2. Trigger deployment.
3. Render builds the application using `Dockerfile`.
4. Wait for the deployment to complete.
5. Check the backend health endpoint.

The Dockerfile starts the FastAPI application using the configured `PORT` environment variable, with `8080` as the fallback.

**D. Create the initial HR Admin**

Run the existing admin creation script in an environment configured to use the deployed database:

```bash
uv run python scripts/create_admin.py
```

This creates the initial HR Admin account in the application database.

---

### 8.3 Cloudflare Workers — Frontend Deployment

The React/Vite frontend is deployed as static assets through Cloudflare Workers.

**A. Prepare the frontend API configuration**

The frontend uses an environment variable to communicate with the backend.

In `frontend/src/services/api.js`:

```javascript
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
```

API requests use the configured base URL:

```javascript
fetch(`${API_BASE_URL}/api/...`)
```

This allows the same frontend code to work with the local backend and the hosted backend.

**B. Build the frontend locally**

From the project root:

```bash
cd frontend

npm install

npm run build
```

Vite generates the production build inside:

```text
frontend/dist/
```

**C. Configure Cloudflare Workers**

1. Sign in to the Cloudflare dashboard.
2. Open **Workers & Pages**.
3. Create a new application connected to the GitHub repository.
4. Select the HRULEX repository.
5. Select the `main` branch.
6. Configure the build settings:

| Setting | Value |
|---|---|
| Project root directory | `frontend` |
| Framework preset | Vite |
| Build command | `npm run build` |
| Build output directory | `dist` |

**D. Configure the frontend environment variable**

Add the following build-time variable:

```env
VITE_API_BASE_URL=<YOUR_RENDER_BACKEND_ORIGIN>
```

This must point to the backend service origin, without a trailing slash.

**E. Deploy**

1. Save the Worker configuration.
2. Trigger the initial deployment.
3. Cloudflare installs frontend dependencies.
4. Vite builds the React application.
5. Cloudflare deploys the generated static assets.
6. Verify that the frontend can communicate with the backend.

For subsequent updates, push changes to the connected GitHub branch to trigger the configured build and deployment process.

**F. Configure backend CORS**

Return to the Render service's Environment section and configure:

```env
CORS_ORIGINS=["<YOUR_CLOUDFLARE_WORKER_ORIGIN>"]
```

Save the changes and redeploy the backend.

This allows browser requests from the frontend origin.

---

### 8.4 Pinecone — Vector Database Setup

Pinecone stores the embedded HR documents used for semantic retrieval.

1. Create a Pinecone account.
2. Create a new index named:

```text
hrulex-kb
```

3. Configure the index dimension:

```text
384
```

4. Generate an API key.
5. Configure the backend environment:

```env
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=hrulex-kb
PINECONE_NAMESPACE=company-hr-kb-acl-v1
```

6. Run the sample knowledge-base ingestion script:

```bash
uv run python ingest_sample_kb.py
```

The ingestion process creates embeddings using `all-MiniLM-L6-v2` and stores the document vectors in the configured Pinecone namespace.

---

### 8.5 Groq — LLM Inference Setup

Groq provides the language model inference used by the agent workflow.

1. Create a Groq account.
2. Generate an API key.
3. Configure the backend:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

The backend uses LangChain's `ChatGroq` integration for model inference.

---

### 8.6 Tavily — External Search Setup

Tavily provides external search capabilities for public-information questions.

1. Create a Tavily account.
2. Generate an API key.
3. Configure:

```env
TAVILY_API_KEY=your_tavily_api_key
```

The key is used by the LangGraph workflow when a question is classified for public-information search.

---

## 9. UI Showcase

The following screenshots will showcase the application running locally.

### Employee Chat Interface

![HRULEX Employee Chat](docs/images/employee-chat.png)

### HR Admin Interface

![HRULEX HR Admin](docs/images/hr-admin.png)

### Agent Execution Trace

![HRULEX Agent Trace](docs/images/agent-trace.png)

*Add the actual screenshots to `docs/images/` using the filenames above.*

---

## 10. Project Walkthrough

A short walkthrough video will demonstrate the complete application running locally.

The demonstration covers:

1. HR Admin login.
2. Employee invitation and registration.
3. Employee login and HR policy questions.
4. Internal knowledge retrieval and source-backed responses.
5. Conversation follow-ups and session history.
6. Agent workflow execution trace.
7. HR Admin document upload.

**Demo video:** Add the recorded walkthrough to `docs/demo/hrulex-demo.mp4` or replace this section with the YouTube video link.

---

## 11. Testing

The backend test suite covers configuration, ingestion, authentication, chat functionality, and document access control.

Run the tests from the project root:

```bash
uv run pytest -v
```

---

## 12. Engineering Scope

HRULEX brings together several engineering areas:

- Enterprise problem understanding and solution design.
- Agentic RAG and stateful workflow orchestration.
- Semantic retrieval and vector database integration.
- Role-based and department-based document access.
- Authentication and session management.
- REST API development.
- React frontend and backend integration.
- Relational database design and migrations.
- Document ingestion and storage.
- External API integrations.
- Docker-based application packaging.
- Cloud infrastructure configuration and deployment.

---

## Project Context

HRULEX is a portfolio engineering project built around a fictional company's HR knowledge base.

NovaRetail Technologies and its internal HR policies are illustrative. Public regulatory information should be independently verified before being used for organizational decisions.

The project demonstrates an engineering approach to building an enterprise HR assistant—not a certified HR compliance or legal-advice system.

## License

MIT License. See [LICENSE](LICENSE).