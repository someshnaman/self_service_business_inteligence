# AI4BI - Phase 1: Foundation Implementation Guide
## Weeks 1-2: Infrastructure & Project Setup

---

# Overview

| Item | Details |
|------|---------|
| **Duration** | 2 weeks |
| **Goal** | Set up all infrastructure and project scaffolding |
| **Output** | Working dev environment with all services connected |

---

# Checklist

- [ ] 1.1 Snowflake Setup
- [ ] 1.2 Azure Resource Group & Services
- [ ] 1.3 FastAPI Backend Project
- [ ] 1.4 React Frontend Project
- [ ] 1.5 Environment Configuration
- [ ] 1.6 Verify All Connections

---

# 1.1 Snowflake Setup

## Step 1: Create Free Snowflake Account

1. Go to: https://signup.snowflake.com/
2. Choose:
   - **Cloud Provider**: Azure
   - **Region**: East US 2 (or your preferred)
   - **Edition**: Standard (free trial = $400 credits)

## Step 2: Create Project Database and Copy TPC-H Data

Run these SQL commands in Snowflake Worksheets:

```sql
-- ============================================
-- STEP 1: Create Warehouse
-- ============================================
CREATE WAREHOUSE IF NOT EXISTS AI4BI_WH 
    WITH WAREHOUSE_SIZE = 'XSMALL' 
    AUTO_SUSPEND = 300        -- 5 minutes
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE;

USE WAREHOUSE AI4BI_WH;

-- ============================================
-- STEP 2: Create Database and Schema
-- ============================================
CREATE DATABASE IF NOT EXISTS AI4BI_DB;
CREATE SCHEMA IF NOT EXISTS AI4BI_DB.SALES;

USE DATABASE AI4BI_DB;
USE SCHEMA SALES;

-- ============================================
-- STEP 3: Create Tables with Business-Friendly Names
-- ============================================

-- REGIONS (5 rows)
CREATE OR REPLACE TABLE REGIONS AS 
SELECT 
    R_REGIONKEY AS region_id,
    R_NAME AS region_name,
    R_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.REGION;

-- NATIONS (25 rows)
CREATE OR REPLACE TABLE NATIONS AS 
SELECT 
    N_NATIONKEY AS nation_id,
    N_NAME AS nation_name,
    N_REGIONKEY AS region_id,
    N_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.NATION;

-- CUSTOMERS (150,000 rows)
CREATE OR REPLACE TABLE CUSTOMERS AS 
SELECT 
    C_CUSTKEY AS customer_id,
    C_NAME AS customer_name,
    C_ADDRESS AS address,
    C_NATIONKEY AS nation_id,
    C_PHONE AS phone,
    C_ACCTBAL AS account_balance,
    C_MKTSEGMENT AS market_segment,
    C_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.CUSTOMER;

-- SUPPLIERS (10,000 rows)
CREATE OR REPLACE TABLE SUPPLIERS AS 
SELECT 
    S_SUPPKEY AS supplier_id,
    S_NAME AS supplier_name,
    S_ADDRESS AS address,
    S_NATIONKEY AS nation_id,
    S_PHONE AS phone,
    S_ACCTBAL AS account_balance,
    S_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.SUPPLIER;

-- PRODUCTS (200,000 rows)
CREATE OR REPLACE TABLE PRODUCTS AS 
SELECT 
    P_PARTKEY AS product_id,
    P_NAME AS product_name,
    P_MFGR AS manufacturer,
    P_BRAND AS brand,
    P_TYPE AS product_type,
    P_SIZE AS size,
    P_CONTAINER AS container,
    P_RETAILPRICE AS retail_price,
    P_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.PART;

-- PRODUCT_SUPPLIERS (800,000 rows)
CREATE OR REPLACE TABLE PRODUCT_SUPPLIERS AS 
SELECT 
    PS_PARTKEY AS product_id,
    PS_SUPPKEY AS supplier_id,
    PS_AVAILQTY AS available_quantity,
    PS_SUPPLYCOST AS supply_cost,
    PS_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.PARTSUPP;

-- ORDERS (1,500,000 rows)
CREATE OR REPLACE TABLE ORDERS AS 
SELECT 
    O_ORDERKEY AS order_id,
    O_CUSTKEY AS customer_id,
    O_ORDERSTATUS AS order_status,
    O_TOTALPRICE AS total_price,
    O_ORDERDATE AS order_date,
    O_ORDERPRIORITY AS order_priority,
    O_CLERK AS clerk,
    O_SHIPPRIORITY AS ship_priority,
    O_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS;

-- LINE_ITEMS (6,001,215 rows) - Main fact table
CREATE OR REPLACE TABLE LINE_ITEMS AS 
SELECT 
    L_ORDERKEY AS order_id,
    L_PARTKEY AS product_id,
    L_SUPPKEY AS supplier_id,
    L_LINENUMBER AS line_number,
    L_QUANTITY AS quantity,
    L_EXTENDEDPRICE AS extended_price,
    L_DISCOUNT AS discount,
    L_TAX AS tax,
    L_RETURNFLAG AS return_flag,
    L_LINESTATUS AS line_status,
    L_SHIPDATE AS ship_date,
    L_COMMITDATE AS commit_date,
    L_RECEIPTDATE AS receipt_date,
    L_SHIPINSTRUCT AS ship_instructions,
    L_SHIPMODE AS ship_mode,
    L_COMMENT AS comment
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.LINEITEM;

-- ============================================
-- STEP 4: Verify Tables
-- ============================================
SHOW TABLES IN SCHEMA AI4BI_DB.SALES;

-- Check row counts
SELECT 'REGIONS' as table_name, COUNT(*) as row_count FROM REGIONS
UNION ALL SELECT 'NATIONS', COUNT(*) FROM NATIONS
UNION ALL SELECT 'CUSTOMERS', COUNT(*) FROM CUSTOMERS
UNION ALL SELECT 'SUPPLIERS', COUNT(*) FROM SUPPLIERS
UNION ALL SELECT 'PRODUCTS', COUNT(*) FROM PRODUCTS
UNION ALL SELECT 'PRODUCT_SUPPLIERS', COUNT(*) FROM PRODUCT_SUPPLIERS
UNION ALL SELECT 'ORDERS', COUNT(*) FROM ORDERS
UNION ALL SELECT 'LINE_ITEMS', COUNT(*) FROM LINE_ITEMS;

-- ============================================
-- STEP 5: Test Query
-- ============================================
-- "Total revenue by region"
SELECT 
    r.region_name,
    SUM(l.extended_price) AS total_revenue
FROM LINE_ITEMS l
JOIN ORDERS o ON l.order_id = o.order_id
JOIN CUSTOMERS c ON o.customer_id = c.customer_id
JOIN NATIONS n ON c.nation_id = n.nation_id
JOIN REGIONS r ON n.region_id = r.region_id
GROUP BY r.region_name
ORDER BY total_revenue DESC;
```

## Step 3: Create Service Account for API

```sql
-- ============================================
-- STEP 6: Create Role and User for API
-- ============================================

-- Create role for AI4BI application
CREATE ROLE IF NOT EXISTS AI4BI_APP_ROLE;

-- Grant permissions
GRANT USAGE ON WAREHOUSE AI4BI_WH TO ROLE AI4BI_APP_ROLE;
GRANT USAGE ON DATABASE AI4BI_DB TO ROLE AI4BI_APP_ROLE;
GRANT USAGE ON SCHEMA AI4BI_DB.SALES TO ROLE AI4BI_APP_ROLE;
GRANT SELECT ON ALL TABLES IN SCHEMA AI4BI_DB.SALES TO ROLE AI4BI_APP_ROLE;

-- Create service user (replace password!)
CREATE USER IF NOT EXISTS AI4BI_SERVICE_USER
    PASSWORD = 'YourSecurePassword123!'  -- CHANGE THIS!
    DEFAULT_ROLE = AI4BI_APP_ROLE
    DEFAULT_WAREHOUSE = AI4BI_WH
    DEFAULT_NAMESPACE = AI4BI_DB.SALES;

-- Grant role to user
GRANT ROLE AI4BI_APP_ROLE TO USER AI4BI_SERVICE_USER;

-- ============================================
-- STEP 7: Note Your Connection Details
-- ============================================
-- You'll need these for the backend:
-- Account: <your-account>.<region>.azure (find in Snowflake URL)
-- User: AI4BI_SERVICE_USER
-- Password: YourSecurePassword123!
-- Warehouse: AI4BI_WH
-- Database: AI4BI_DB
-- Schema: SALES
-- Role: AI4BI_APP_ROLE
```

## Step 4: Save Connection Details

Create a note with your Snowflake details:
```
SNOWFLAKE_ACCOUNT=xy12345.east-us-2.azure
SNOWFLAKE_USER=AI4BI_SERVICE_USER
SNOWFLAKE_PASSWORD=YourSecurePassword123!
SNOWFLAKE_WAREHOUSE=AI4BI_WH
SNOWFLAKE_DATABASE=AI4BI_DB
SNOWFLAKE_SCHEMA=SALES
SNOWFLAKE_ROLE=AI4BI_APP_ROLE
```

---

# 1.2 Azure Resource Setup

## Option A: Azure Portal (UI)

### Create Resource Group
1. Go to Azure Portal → Resource Groups → Create
2. Name: `ai4bi-rg`
3. Region: `East US 2`

### Create Azure OpenAI Service
1. Search "Azure OpenAI" → Create
2. Resource Group: `ai4bi-rg`
3. Name: `ai4bi-openai`
4. Region: `East US 2`
5. Pricing: `Standard S0`

### Deploy Models in Azure OpenAI Studio
1. Go to Azure OpenAI Studio (oai.azure.com)
2. Deployments → Create:
   - **GPT-4**: Name=`ai4bi-gpt4`, Model=`gpt-4`
   - **Ada-002**: Name=`ai4bi-embeddings`, Model=`text-embedding-ada-002`

### Create Azure AI Search
1. Search "Azure AI Search" → Create
2. Resource Group: `ai4bi-rg`
3. Name: `ai4bi-search`
4. Pricing: `Basic` (for dev) or `Standard S1` (for prod)

### Create Azure Cache for Redis
1. Search "Azure Cache for Redis" → Create
2. Resource Group: `ai4bi-rg`
3. Name: `ai4bi-redis`
4. Pricing: `Basic C0` (for dev) or `Standard C1` (for prod)

### Create Azure Key Vault
1. Search "Key Vault" → Create
2. Resource Group: `ai4bi-rg`
3. Name: `ai4bi-keyvault`

## Option B: Azure CLI (Script)

```bash
# Login to Azure
az login

# Set variables
RESOURCE_GROUP="ai4bi-rg"
LOCATION="eastus2"

# Create Resource Group
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create Azure OpenAI (if available in your subscription)
az cognitiveservices account create \
    --name ai4bi-openai \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --kind OpenAI \
    --sku S0

# Create Azure AI Search
az search service create \
    --name ai4bi-search \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --sku basic

# Create Azure Cache for Redis
az redis create \
    --name ai4bi-redis \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --sku Basic \
    --vm-size c0

# Create Key Vault
az keyvault create \
    --name ai4bi-keyvault \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION
```

## Step: Store Secrets in Key Vault

```bash
# Store Snowflake credentials
az keyvault secret set --vault-name ai4bi-keyvault \
    --name snowflake-account --value "xy12345.east-us-2.azure"

az keyvault secret set --vault-name ai4bi-keyvault \
    --name snowflake-user --value "AI4BI_SERVICE_USER"

az keyvault secret set --vault-name ai4bi-keyvault \
    --name snowflake-password --value "YourSecurePassword123!"

# Store Azure OpenAI key (get from portal)
az keyvault secret set --vault-name ai4bi-keyvault \
    --name azure-openai-key --value "your-openai-key"
```

---

# 1.3 FastAPI Backend Project

## Step 1: Create Project Structure

```bash
# Create project directory
mkdir ai4bi-backend
cd ai4bi-backend

# Create directory structure
mkdir -p app/{api/{routes,dependencies,middleware},services,models,prompts,utils}
mkdir -p tests scripts k8s

# Create __init__.py files
touch app/__init__.py
touch app/api/__init__.py
touch app/api/routes/__init__.py
touch app/api/dependencies/__init__.py
touch app/api/middleware/__init__.py
touch app/services/__init__.py
touch app/models/__init__.py
touch app/prompts/__init__.py
touch app/utils/__init__.py
touch tests/__init__.py
```

## Step 2: Create requirements.txt

```
# requirements.txt

# Web Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0
python-multipart==0.0.6

# Azure OpenAI
openai==1.12.0

# Azure Services
azure-identity==1.15.0
azure-keyvault-secrets==4.7.0
azure-search-documents==11.4.0

# Snowflake
snowflake-connector-python==3.6.0

# Data Processing
pandas==2.1.4

# Caching
redis==5.0.1

# SQL Parsing
sqlparse==0.4.4

# Utilities
python-dotenv==1.0.0
httpx==0.26.0

# Authentication
python-jose[cryptography]==3.3.0
PyJWT==2.8.0

# Testing
pytest==7.4.4
pytest-asyncio==0.23.3

# Logging
loguru==0.7.2
```

## Step 3: Create Configuration (app/config.py)

```python
# app/config.py

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App
    APP_NAME: str = "AI4BI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_API_KEY: str
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    AZURE_OPENAI_DEPLOYMENT_GPT4: str = "ai4bi-gpt4"
    AZURE_OPENAI_DEPLOYMENT_EMBEDDING: str = "ai4bi-embeddings"
    
    # Azure AI Search
    AZURE_SEARCH_ENDPOINT: str
    AZURE_SEARCH_API_KEY: str
    AZURE_SEARCH_INDEX_NAME: str = "snowflake-schema-index"
    
    # Azure Redis
    REDIS_HOST: str
    REDIS_PORT: int = 6380
    REDIS_PASSWORD: str
    REDIS_SSL: bool = True
    
    # Snowflake
    SNOWFLAKE_ACCOUNT: str
    SNOWFLAKE_USER: str
    SNOWFLAKE_PASSWORD: str
    SNOWFLAKE_WAREHOUSE: str = "AI4BI_WH"
    SNOWFLAKE_DATABASE: str = "AI4BI_DB"
    SNOWFLAKE_SCHEMA: str = "SALES"
    SNOWFLAKE_ROLE: str = "AI4BI_APP_ROLE"
    
    # Cache Settings
    CACHE_TTL_SECONDS: int = 300  # 5 minutes
    MEMORY_TTL_SECONDS: int = 3600  # 1 hour
    MEMORY_MAX_TURNS: int = 5
    
    # Query Settings
    QUERY_TIMEOUT_SECONDS: int = 60
    MAX_RETRIES: int = 3
    MAX_RESULT_ROWS: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
```

## Step 4: Create Main Application (app/main.py)

```python
# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger
import sys

from app.config import get_settings
from app.api.routes import query, health


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    settings = get_settings()
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # Startup
    logger.info("Initializing services...")
    # Add any startup logic here (e.g., warm up connections)
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="AI4BI API",
    description="Natural Language to SQL API",
    version=get_settings().APP_VERSION,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(query.router, prefix="/api", tags=["query"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "AI4BI API",
        "version": get_settings().APP_VERSION,
        "docs": "/docs"
    }
```

## Step 5: Create Health Route (app/api/routes/health.py)

```python
# app/api/routes/health.py

from fastapi import APIRouter
from datetime import datetime

from app.config import get_settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    settings = get_settings()
    
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "components": {
            "api": "healthy"
            # Add more component checks later
        }
    }
```

## Step 6: Create Query Route Placeholder (app/api/routes/query.py)

```python
# app/api/routes/query.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

router = APIRouter()


class QueryRequest(BaseModel):
    """Request model for query endpoint"""
    question: str
    session_id: str
    database: str = "AI4BI_DB"
    schema_name: str = "SALES"  # 'schema' is reserved in Pydantic


class QueryResponse(BaseModel):
    """Response model for query endpoint"""
    sql: str
    data: List[dict]
    columns: List[str]
    summary: str
    visualization_type: str
    row_count: int
    cached: bool = False
    query_id: Optional[str] = None
    execution_time_ms: Optional[int] = None


@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process natural language query
    
    This is a placeholder - will be implemented in Phase 3
    """
    # Placeholder response for testing
    return QueryResponse(
        sql="SELECT 'Hello World' AS message",
        data=[{"message": "Hello World"}],
        columns=["message"],
        summary="This is a placeholder response. Full implementation coming in Phase 3.",
        visualization_type="table",
        row_count=1,
        cached=False,
        query_id="placeholder-001",
        execution_time_ms=100
    )
```

## Step 7: Create Routes __init__.py

```python
# app/api/routes/__init__.py

from app.api.routes import health, query

__all__ = ["health", "query"]
```

## Step 8: Create .env.example

```bash
# .env.example

# App
APP_NAME=AI4BI
DEBUG=true

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://ai4bi-openai.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT_GPT4=ai4bi-gpt4
AZURE_OPENAI_DEPLOYMENT_EMBEDDING=ai4bi-embeddings

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://ai4bi-search.search.windows.net
AZURE_SEARCH_API_KEY=your-search-key-here
AZURE_SEARCH_INDEX_NAME=snowflake-schema-index

# Azure Redis
REDIS_HOST=ai4bi-redis.redis.cache.windows.net
REDIS_PORT=6380
REDIS_PASSWORD=your-redis-key-here
REDIS_SSL=true

# Snowflake
SNOWFLAKE_ACCOUNT=xy12345.east-us-2.azure
SNOWFLAKE_USER=AI4BI_SERVICE_USER
SNOWFLAKE_PASSWORD=your-snowflake-password
SNOWFLAKE_WAREHOUSE=AI4BI_WH
SNOWFLAKE_DATABASE=AI4BI_DB
SNOWFLAKE_SCHEMA=SALES
SNOWFLAKE_ROLE=AI4BI_APP_ROLE

# Cache Settings
CACHE_TTL_SECONDS=300
MEMORY_TTL_SECONDS=3600
MEMORY_MAX_TURNS=5

# Query Settings
QUERY_TIMEOUT_SECONDS=60
MAX_RETRIES=3
MAX_RESULT_ROWS=1000
```

## Step 9: Create Dockerfile

```dockerfile
# Dockerfile

FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ app/

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Step 10: Run Locally

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy .env.example to .env and fill in values
cp .env.example .env

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Test the API
# Open: http://localhost:8000/docs
```

---

# 1.4 React Frontend Project

## Step 1: Create React App

```bash
# Create React app with TypeScript
npx create-react-app ai4bi-frontend --template typescript

cd ai4bi-frontend

# Install dependencies
npm install antd @ant-design/icons
npm install axios
npm install plotly.js react-plotly.js
npm install @types/react-plotly.js
npm install react-router-dom
npm install @azure/msal-browser @azure/msal-react
```

## Step 2: Create Project Structure

```bash
# Create directories
mkdir -p src/{components/{chat,results,visualization,common},services,hooks,types,utils,config}
```

## Step 3: Create Configuration (src/config/index.ts)

```typescript
// src/config/index.ts

export const config = {
  apiUrl: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  
  // Azure AD (for Phase 4)
  auth: {
    clientId: process.env.REACT_APP_AZURE_CLIENT_ID || '',
    authority: process.env.REACT_APP_AZURE_AUTHORITY || '',
    redirectUri: process.env.REACT_APP_REDIRECT_URI || 'http://localhost:3000',
  },
};
```

## Step 4: Create API Service (src/services/api.ts)

```typescript
// src/services/api.ts

import axios from 'axios';
import { config } from '../config';

const api = axios.create({
  baseURL: config.apiUrl,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor (for auth tokens later)
api.interceptors.request.use((config) => {
  // Add auth token here in Phase 4
  return config;
});

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export interface QueryRequest {
  question: string;
  session_id: string;
  database?: string;
  schema_name?: string;
}

export interface QueryResponse {
  sql: string;
  data: Record<string, any>[];
  columns: string[];
  summary: string;
  visualization_type: string;
  row_count: number;
  cached: boolean;
  query_id?: string;
  execution_time_ms?: number;
}

export const queryApi = {
  submitQuery: async (request: QueryRequest): Promise<QueryResponse> => {
    const response = await api.post<QueryResponse>('/api/query', request);
    return response.data;
  },
  
  healthCheck: async () => {
    const response = await api.get('/api/health');
    return response.data;
  },
};

export default api;
```

## Step 5: Create Types (src/types/index.ts)

```typescript
// src/types/index.ts

export interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  queryResult?: QueryResult;
}

export interface QueryResult {
  sql: string;
  data: Record<string, any>[];
  columns: string[];
  summary: string;
  visualizationType: string;
  rowCount: number;
  cached: boolean;
}

export interface ChatState {
  messages: Message[];
  isLoading: boolean;
  sessionId: string;
}
```

## Step 6: Create Chat Components

### ChatInput (src/components/chat/ChatInput.tsx)

```typescript
// src/components/chat/ChatInput.tsx

import React, { useState } from 'react';
import { Input, Button, Space } from 'antd';
import { SendOutlined } from '@ant-design/icons';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

const ChatInput: React.FC<ChatInputProps> = ({ onSend, disabled }) => {
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (input.trim()) {
      onSend(input.trim());
      setInput('');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <Space.Compact style={{ width: '100%' }}>
      <Input
        size="large"
        placeholder="Ask a question about your data..."
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyPress={handleKeyPress}
        disabled={disabled}
        style={{ borderRadius: '8px 0 0 8px' }}
      />
      <Button
        type="primary"
        size="large"
        icon={<SendOutlined />}
        onClick={handleSend}
        disabled={disabled || !input.trim()}
        style={{ borderRadius: '0 8px 8px 0' }}
      >
        Send
      </Button>
    </Space.Compact>
  );
};

export default ChatInput;
```

### ChatMessage (src/components/chat/ChatMessage.tsx)

```typescript
// src/components/chat/ChatMessage.tsx

import React from 'react';
import { Card, Typography, Table, Collapse } from 'antd';
import { UserOutlined, RobotOutlined } from '@ant-design/icons';
import { Message } from '../../types';

const { Text, Paragraph } = Typography;
const { Panel } = Collapse;

interface ChatMessageProps {
  message: Message;
}

const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.type === 'user';

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: isUser ? 'flex-end' : 'flex-start',
        marginBottom: 16,
      }}
    >
      <Card
        style={{
          maxWidth: '80%',
          backgroundColor: isUser ? '#e6f7ff' : '#f5f5f5',
          borderRadius: 12,
        }}
        bodyStyle={{ padding: 16 }}
      >
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: 8 }}>
          {!isUser && <RobotOutlined style={{ fontSize: 20, color: '#1890ff' }} />}
          
          <div style={{ flex: 1 }}>
            {isUser ? (
              <Text>{message.content}</Text>
            ) : (
              <>
                {/* Summary */}
                <Paragraph style={{ marginBottom: 16 }}>
                  {message.queryResult?.summary || message.content}
                </Paragraph>

                {/* Data Table */}
                {message.queryResult?.data && message.queryResult.data.length > 0 && (
                  <Table
                    dataSource={message.queryResult.data.map((row, i) => ({ ...row, key: i }))}
                    columns={message.queryResult.columns.map((col) => ({
                      title: col,
                      dataIndex: col,
                      key: col,
                    }))}
                    size="small"
                    pagination={{ pageSize: 5 }}
                    style={{ marginBottom: 16 }}
                  />
                )}

                {/* SQL Viewer */}
                {message.queryResult?.sql && (
                  <Collapse ghost>
                    <Panel header="View SQL Query" key="sql">
                      <pre
                        style={{
                          backgroundColor: '#282c34',
                          color: '#abb2bf',
                          padding: 12,
                          borderRadius: 8,
                          overflow: 'auto',
                          fontSize: 12,
                        }}
                      >
                        {message.queryResult.sql}
                      </pre>
                    </Panel>
                  </Collapse>
                )}
              </>
            )}
          </div>

          {isUser && <UserOutlined style={{ fontSize: 20, color: '#1890ff' }} />}
        </div>
      </Card>
    </div>
  );
};

export default ChatMessage;
```

### ChatContainer (src/components/chat/ChatContainer.tsx)

```typescript
// src/components/chat/ChatContainer.tsx

import React, { useState, useRef, useEffect } from 'react';
import { Card, Spin, message as antMessage } from 'antd';
import { v4 as uuidv4 } from 'uuid';
import ChatInput from './ChatInput';
import ChatMessage from './ChatMessage';
import { Message } from '../../types';
import { queryApi } from '../../services/api';

const ChatContainer: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState(() => uuidv4());
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (question: string) => {
    // Add user message
    const userMessage: Message = {
      id: uuidv4(),
      type: 'user',
      content: question,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Call API
      const response = await queryApi.submitQuery({
        question,
        session_id: sessionId,
        database: 'AI4BI_DB',
        schema_name: 'SALES',
      });

      // Add assistant message
      const assistantMessage: Message = {
        id: uuidv4(),
        type: 'assistant',
        content: response.summary,
        timestamp: new Date(),
        queryResult: {
          sql: response.sql,
          data: response.data,
          columns: response.columns,
          summary: response.summary,
          visualizationType: response.visualization_type,
          rowCount: response.row_count,
          cached: response.cached,
        },
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      antMessage.error('Failed to process query. Please try again.');
      console.error('Query error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card
      style={{
        height: '100vh',
        display: 'flex',
        flexDirection: 'column',
      }}
      bodyStyle={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        padding: 24,
        overflow: 'hidden',
      }}
    >
      {/* Messages Area */}
      <div
        style={{
          flex: 1,
          overflowY: 'auto',
          marginBottom: 16,
        }}
      >
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', color: '#999', marginTop: 100 }}>
            <h2>Welcome to AI4BI</h2>
            <p>Ask questions about your data in plain English</p>
            <p style={{ fontSize: 12 }}>
              Try: "Show me top 10 products by revenue"
            </p>
          </div>
        )}

        {messages.map((message) => (
          <ChatMessage key={message.id} message={message} />
        ))}

        {isLoading && (
          <div style={{ textAlign: 'center', padding: 20 }}>
            <Spin size="large" tip="Analyzing your question..." />
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <ChatInput onSend={handleSend} disabled={isLoading} />
    </Card>
  );
};

export default ChatContainer;
```

## Step 7: Update App.tsx

```typescript
// src/App.tsx

import React from 'react';
import { ConfigProvider, Layout, Typography } from 'antd';
import ChatContainer from './components/chat/ChatContainer';

const { Header, Content } = Layout;
const { Title } = Typography;

const App: React.FC = () => {
  return (
    <ConfigProvider
      theme={{
        token: {
          colorPrimary: '#1890ff',
        },
      }}
    >
      <Layout style={{ minHeight: '100vh' }}>
        <Header
          style={{
            background: '#001529',
            display: 'flex',
            alignItems: 'center',
            padding: '0 24px',
          }}
        >
          <Title level={3} style={{ color: '#fff', margin: 0 }}>
            AI4BI
          </Title>
        </Header>
        <Content style={{ padding: 0 }}>
          <ChatContainer />
        </Content>
      </Layout>
    </ConfigProvider>
  );
};

export default App;
```

## Step 8: Install uuid

```bash
npm install uuid
npm install @types/uuid --save-dev
```

## Step 9: Create .env

```bash
# .env
REACT_APP_API_URL=http://localhost:8000
```

## Step 10: Run Frontend

```bash
npm start
# Opens http://localhost:3000
```

---

# 1.5 Environment Configuration

## Backend .env (fill with your values)

```bash
# Copy from .env.example and fill in real values
cp .env.example .env

# Edit .env with your actual credentials
```

## Frontend .env

```bash
REACT_APP_API_URL=http://localhost:8000
```

---

# 1.6 Verify All Connections

## Test Checklist

| Test | Command/Action | Expected Result |
|------|----------------|-----------------|
| Snowflake | Run test query in worksheet | Returns data |
| Backend | `curl http://localhost:8000/api/health` | `{"status": "healthy"}` |
| Frontend | Open http://localhost:3000 | Chat UI loads |
| API Call | Type question, click Send | Placeholder response |

## Quick Test Script

```bash
# Test backend health
curl http://localhost:8000/api/health

# Test query endpoint
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "test", "session_id": "test-123"}'
```

---

# Summary: Phase 1 Complete

## What We've Built

| Component | Status | Notes |
|-----------|--------|-------|
| Snowflake Database | ✅ | 8 tables with TPC-H data |
| Snowflake Service Account | ✅ | AI4BI_SERVICE_USER with role |
| Azure Resources | ✅ | OpenAI, Search, Redis, Key Vault |
| FastAPI Backend | ✅ | Scaffold with health endpoint |
| React Frontend | ✅ | Chat UI with placeholder |
| Environment Config | ✅ | .env files configured |

## Files Created

### Backend
```
ai4bi-backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   └── api/
│       ├── __init__.py
│       └── routes/
│           ├── __init__.py
│           ├── health.py
│           └── query.py
├── requirements.txt
├── Dockerfile
├── .env.example
└── .env
```

### Frontend
```
ai4bi-frontend/
├── src/
│   ├── App.tsx
│   ├── config/
│   │   └── index.ts
│   ├── services/
│   │   └── api.ts
│   ├── types/
│   │   └── index.ts
│   └── components/
│       └── chat/
│           ├── ChatContainer.tsx
│           ├── ChatInput.tsx
│           └── ChatMessage.tsx
├── .env
└── package.json
```

---

# Next: Phase 2 - RAG Pipeline

In Phase 2, we will:
1. Extract schema metadata from Snowflake
2. Create entity-based chunks for each table
3. Generate embeddings with Ada-002
4. Set up Azure AI Search index
5. Implement hybrid search retrieval

**Ready for Phase 2?**
