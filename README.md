# Lumina

**Natural Language to SQL Intelligence Platform**

> *Illuminate Your Data*

Lumina is an enterprise-grade data intelligence platform that transforms natural language questions into powerful SQL insights. Powered by Azure OpenAI, Snowflake, and RAG (Retrieval-Augmented Generation), Lumina enables business users to query complex databases using conversational language.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Development](#development)
- [Security](#security)
- [License](#license)

---

## Features

### Core Capabilities

- **Natural Language to SQL** - Convert plain English questions to optimized Snowflake SQL queries
- **Multi-turn Conversations** - Context-aware query refinement with conversation history
- **RAG-Powered Schema Understanding** - Semantic search over database schema for accurate SQL generation
- **Intelligent Retry Logic** - Automatic SQL correction with error-aware regeneration (up to 3 attempts)
- **Query Result Caching** - Redis-backed caching for improved performance

### User Interface

- **Chat-based Query Interface** - Intuitive conversational experience
- **Interactive Visualizations** - Auto-generated charts (bar, line, pie, area, scatter) via Plotly
- **Schema Browser** - Explore tables and columns with descriptions
- **Query History** - Track and replay previous queries
- **Data Export** - Download results as CSV or JSON
- **Keyboard Shortcuts** - Power user productivity features

### Enterprise Features

- **API Key Authentication** - Secure header-based authentication
- **Rate Limiting** - Configurable request throttling (60 req/min default)
- **Azure Key Vault Integration** - Centralized secrets management
- **Health Monitoring** - Real-time component status checks
- **CORS Configuration** - Flexible cross-origin policies

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Lumina Frontend                                │
│                        (React + TypeScript)                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────────────┐   │
│  │    Chat      │  │   Results    │  │      Visualization           │   │
│  │  Interface   │  │    Table     │  │   (Plotly Charts)            │   │
│  └──────────────┘  └──────────────┘  └──────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ REST API
┌─────────────────────────────────────────────────────────────────────────┐
│                           Lumina Backend                                 │
│                            (FastAPI)                                     │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                         API Layer                                 │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  │   │
│  │  │   /query   │  │  /health   │  │  /schema   │  │    Auth    │  │   │
│  │  └────────────┘  └────────────┘  └────────────┘  └────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                       Service Layer                               │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐  │   │
│  │  │  OpenAI  │ │Snowflake │ │  Search  │ │  Redis   │ │  Conv  │  │   │
│  │  │ Service  │ │ Service  │ │ Service  │ │ Service  │ │Service │  │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
         │               │               │               │
         ▼               ▼               ▼               ▼
   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
   │  Azure   │   │Snowflake │   │  Azure   │   │  Azure   │
   │ OpenAI   │   │   DW     │   │   AI     │   │  Redis   │
   │          │   │          │   │  Search  │   │  Cache   │
   └──────────┘   └──────────┘   └──────────┘   └──────────┘
```

### Query Processing Flow

```
User Question
     │
     ▼
┌─────────────┐
│ Cache Check │──── Hit ────▶ Return Cached Response
└─────────────┘
     │ Miss
     ▼
┌─────────────────────┐
│ Load Conversation   │
│     History         │
└─────────────────────┘
     │
     ▼
┌─────────────────────┐
│  RAG Schema Search  │◀──── Azure AI Search
└─────────────────────┘
     │
     ▼
┌─────────────────────┐
│  Generate SQL       │◀──── Azure OpenAI
└─────────────────────┘
     │
     ▼
┌─────────────────────┐
│  Validate SQL       │──── Unsafe ────▶ Reject (400)
└─────────────────────┘
     │ Safe
     ▼
┌─────────────────────┐
│  Execute Query      │◀──── Snowflake
└─────────────────────┘
     │ Error?
     │ ├── Yes ──▶ Retry with error context (up to 3x)
     │
     ▼
┌─────────────────────┐
│ Generate Summary    │◀──── Azure OpenAI
└─────────────────────┘
     │
     ▼
┌─────────────────────┐
│ Cache & Return      │
└─────────────────────┘
```

---

## Tech Stack

### Backend

| Component | Technology | Version |
|-----------|------------|---------|
| Framework | FastAPI | 0.109.0 |
| Server | Uvicorn | 0.27.0 |
| Validation | Pydantic | 2.5.3 |
| Database | Snowflake Connector | 4.2.0 |
| Cache | Redis | 5.0.1 |
| AI/ML | Azure OpenAI SDK | Latest |
| Search | Azure AI Search | Latest |
| Secrets | Azure Key Vault | Latest |
| Logging | Loguru | 0.7.2 |

### Frontend

| Component | Technology | Version |
|-----------|------------|---------|
| Framework | React | 19.2.4 |
| Language | TypeScript | 4.9.5 |
| UI Library | Ant Design | 6.2.2 |
| HTTP Client | Axios | 1.13.4 |
| Visualization | Plotly.js | 3.3.1 |
| Icons | Lucide React | 0.563.0 |

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Azure subscription with:
  - Azure OpenAI resource
  - Azure AI Search resource
  - Azure Cache for Redis
- Snowflake account

### Backend Setup

```bash
# Navigate to backend
cd lumina-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your credentials

# Run the server
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

### Frontend Setup

```bash
# Navigate to frontend
cd lumina-frontend

# Install dependencies
npm install

# Configure environment (optional)
# Set REACT_APP_API_BASE_URL and REACT_APP_API_KEY in .env

# Run the development server
npm start
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8002
- **API Documentation**: http://localhost:8002/docs

---

## Configuration

### Backend Environment Variables

```bash
# Application
APP_NAME=Lumina
APP_VERSION=1.0.0
DEBUG=false

# Security (MUST change in production)
APP_API_KEY=your-secure-api-key
CORS_ORIGINS=https://your-domain.com

# Azure OpenAI - Chat
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_API_VERSION=2024-12-01-preview
AZURE_OPENAI_DEPLOYMENT_GPT=gpt-4

# Azure OpenAI - Embeddings
AZURE_OPENAI_EMBEDDING_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_EMBEDDING_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT_EMBEDDING=text-embedding-ada-002

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_SEARCH_API_KEY=your-search-key
AZURE_SEARCH_INDEX_NAME=snowflake-schema-index

# Azure Redis
REDIS_HOST=your-redis.redis.cache.windows.net
REDIS_PORT=6380
REDIS_PASSWORD=your-redis-password
REDIS_SSL=true

# Snowflake
SNOWFLAKE_ACCOUNT=your-account.region.cloud
SNOWFLAKE_USER=your-user
SNOWFLAKE_PASSWORD=your-password
SNOWFLAKE_WAREHOUSE=AI4BI_WH
SNOWFLAKE_DATABASE=AI4BI_DB
SNOWFLAKE_SCHEMA=SALES
SNOWFLAKE_ROLE=ACCOUNTADMIN

# Query Settings
QUERY_TIMEOUT_SECONDS=60
MAX_RETRIES=3
MAX_RESULT_ROWS=1000

# Cache Settings
CACHE_TTL_SECONDS=300
MEMORY_TTL_SECONDS=3600
MEMORY_MAX_TURNS=5

# Azure Key Vault (optional, for production)
AZURE_KEY_VAULT_URL=https://your-vault.vault.azure.net/
```

### Frontend Environment Variables

```bash
REACT_APP_API_BASE_URL=http://localhost:8002
REACT_APP_API_KEY=your-api-key
```

---

## API Reference

### POST /api/query

Process a natural language query and return SQL results.

**Headers:**
```
Content-Type: application/json
X-API-Key: your-api-key
```

**Request:**
```json
{
  "question": "Show me top 10 customers by revenue",
  "session_id": "sess_12345",
  "database": "AI4BI_DB",
  "schema_name": "SALES"
}
```

**Response:**
```json
{
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "sql": "SELECT customer_name, SUM(total_price) as revenue FROM customers c JOIN orders o ON c.customer_id = o.customer_id GROUP BY customer_name ORDER BY revenue DESC LIMIT 10",
  "data": [
    {"customer_name": "Acme Corp", "revenue": 1250000.00}
  ],
  "columns": ["customer_name", "revenue"],
  "summary": "The top 10 customers generated $12.5M in combined revenue, with Acme Corp leading at $1.25M.",
  "visualization_type": "bar",
  "row_count": 10,
  "execution_time_ms": 245,
  "cached": false
}
```

### GET /api/health

Check the health status of all components.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-30T10:30:00Z",
  "components": {
    "snowflake": "healthy",
    "openai": "healthy",
    "azure_search": "healthy"
  }
}
```

### GET /api/schema

Retrieve database schema metadata.

**Response:**
```json
{
  "database": "AI4BI_DB",
  "schema": "SALES",
  "tables": [
    {
      "name": "CUSTOMERS",
      "columns": [
        {
          "name": "customer_id",
          "type": "NUMBER",
          "nullable": false,
          "description": "Primary key"
        }
      ]
    }
  ]
}
```

---

## Project Structure

```
lumina/
├── lumina-backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── dependencies/
│   │   │   │   ├── auth.py          # API key authentication
│   │   │   │   └── services.py      # Dependency injection
│   │   │   └── routes/
│   │   │       ├── health.py        # Health & schema endpoints
│   │   │       └── query.py         # Query processing endpoint
│   │   ├── middleware/
│   │   │   └── rate_limit.py        # Rate limiting middleware
│   │   ├── models/
│   │   │   └── schemas.py           # Pydantic models
│   │   ├── prompts/
│   │   │   └── llm_prompts.py       # LLM prompt templates
│   │   ├── services/
│   │   │   ├── openai_service.py    # Azure OpenAI integration
│   │   │   ├── snowflake_service.py # Snowflake database
│   │   │   ├── search_service.py    # Azure AI Search (RAG)
│   │   │   ├── redis_service.py     # Caching layer
│   │   │   └── conversation_service.py # Conversation history
│   │   ├── utils/
│   │   │   └── query_utils.py       # SQL validation & utilities
│   │   ├── config.py                # Settings management
│   │   └── main.py                  # FastAPI application
│   ├── tests/                       # Test files
│   ├── scripts/                     # Utility scripts
│   ├── requirements.txt
│   └── Dockerfile
│
├── lumina-frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── chat/
│   │   │   │   └── ChatInterface.tsx
│   │   │   ├── results/
│   │   │   │   └── ResultsTable.tsx
│   │   │   └── visualization/
│   │   │       └── DataVisualization.tsx
│   │   ├── services/
│   │   │   └── api.ts               # API client
│   │   ├── types/
│   │   │   └── index.ts             # TypeScript interfaces
│   │   ├── config/
│   │   │   └── index.ts             # Frontend configuration
│   │   ├── App.tsx                  # Main application
│   │   └── index.tsx                # Entry point
│   ├── public/
│   └── package.json
│
└── README.md
```

---

## Development

### Running Tests

```bash
# Backend tests
cd lumina-backend
pytest tests/ -v

# Frontend tests
cd lumina-frontend
npm test
```

### Code Style

**Backend:**
- Follow PEP 8 guidelines
- Use type hints for all functions
- Document public APIs with docstrings

**Frontend:**
- Follow ESLint configuration
- Use TypeScript strict mode
- Component files use PascalCase

### Building for Production

**Backend (Docker):**
```bash
cd lumina-backend
docker build -t lumina-backend:latest .
docker run -p 8002:8002 --env-file .env lumina-backend:latest
```

**Frontend:**
```bash
cd lumina-frontend
npm run build
# Serve the build/ directory with your preferred web server
```

---

## Security

### Best Practices

1. **API Keys**: Never use default development keys in production
2. **CORS**: Configure specific origins, avoid wildcards
3. **Rate Limiting**: Adjust limits based on your capacity
4. **Key Vault**: Use Azure Key Vault for all secrets in production
5. **SQL Validation**: The system blocks non-SELECT queries automatically
6. **Query Timeout**: Default 60s prevents resource exhaustion

### SQL Safety

Lumina includes built-in SQL safety validation that:
- Only allows SELECT statements
- Blocks dangerous keywords (INSERT, UPDATE, DELETE, DROP, etc.)
- Removes SQL comments that could hide malicious code
- Prevents multiple statement execution

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Cmd/Ctrl + K` | Focus query input |
| `Cmd/Ctrl + Enter` | Submit query |
| `Escape` | Clear input |
| `Cmd/Ctrl + Shift + H` | Toggle history |
| `Cmd/Ctrl + Shift + S` | Toggle schema browser |

---

## Troubleshooting

### Common Issues

**Connection refused to backend:**
- Ensure backend is running on port 8002
- Check CORS configuration matches frontend origin

**Azure OpenAI errors:**
- Verify API keys and endpoints
- Check deployment names match configuration

**Snowflake connection issues:**
- Verify account identifier format (account.region.cloud)
- Check warehouse is running and role has access

**Redis connection errors:**
- Ensure Redis SSL is enabled for Azure Cache
- Verify password and host are correct

---

## License

Copyright 2024. All rights reserved.

---

<p align="center">
  <strong>Lumina</strong> - Illuminate Your Data
</p>
