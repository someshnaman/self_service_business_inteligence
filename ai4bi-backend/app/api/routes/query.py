# app/api/routes/query.py

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Any, Dict
from datetime import datetime
from loguru import logger
import time

from app.services.snowflake_service import SnowflakeService
from app.services.openai_service import OpenAIService
from app.services.search_service import SearchService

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
    """
    start_time = time.time()
    logger.info(f"Received query: {request.question}")

    # Initialize Services
    # In a real app, use dependency injection (Depends) to get singleton instances
    try:
        snowflake_service = SnowflakeService()
        openai_service = OpenAIService()
        search_service = SearchService()
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise HTTPException(status_code=500, detail="Internal Service Error")

    try:
        # 1. Retrieve Context (RAG)
        schema_context = ""
        try:
            # Get embedding for the question
            vector = openai_service.get_embedding(request.question)
            
            # Search for relevant tables
            if search_service.search_client:
                try:
                    search_results = search_service.search(
                        query_text=request.question,
                        vector=vector,
                        top_k=5 # Limit context window usage
                    )
                    
                    # Construct context string
                    if search_results:
                        schema_context = "Relevant Tables:\n\n" + "\n\n".join([r['content'] for r in search_results])
                        logger.info(f"Retrieved {len(search_results)} relevant tables from search")
                    else:
                        logger.warning("No relevant tables found in search index. Falling back to full schema.")
                        schema_context = snowflake_service.get_schema_metadata()
                except Exception as ex:
                    logger.warning(f"Search execution failed: {ex}")
                    schema_context = snowflake_service.get_schema_metadata()
            else:
                 logger.warning("Search service not configured. Using full schema context.")
                 schema_context = snowflake_service.get_schema_metadata()
                
        except Exception as e:
            logger.warning(f"RAG step failed, proceeding with full schema context: {e}")
            schema_context = snowflake_service.get_schema_metadata()

        # 2. Generate SQL
        logger.info("Generating SQL...")
        sql_query = openai_service.generate_sql(
            question=request.question, 
            schema_context=schema_context
        )
        logger.info(f"Generated SQL: {sql_query}")

        if "I cannot answer" in sql_query:
            return QueryResponse(
                sql="",
                data=[],
                columns=[],
                summary="I cannot answer this question with the available data.",
                visualization_type="none",
                row_count=0,
                execution_time_ms=int((time.time() - start_time) * 1000)
            )

        # 3. Execute SQL
        logger.info("Executing SQL...")
        data, columns = snowflake_service.execute_query(sql_query)
        
        # 4. Generate Summary (Optional - Phase 3, simplified here)
        summary = f"Found {len(data)} results for your query."

        # 5. Determine Visualization (Simple heuristic)
        viz_type = "table"
        if len(data) > 0:
            if len(columns) == 2 and any(isinstance(row[columns[1]], (int, float)) for row in data):
                 viz_type = "bar"
            elif "date" in columns[0].lower() or "time" in columns[0].lower():
                 viz_type = "line"

        return QueryResponse(
            sql=sql_query,
            data=data,
            columns=columns,
            summary=summary,
            visualization_type=viz_type,
            row_count=len(data),
            execution_time_ms=int((time.time() - start_time) * 1000)
        )

    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
