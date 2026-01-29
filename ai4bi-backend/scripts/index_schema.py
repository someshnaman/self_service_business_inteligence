# scripts/index_schema.py

import sys
import os
from loguru import logger
import asyncio

# Add the parent directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.snowflake_service import SnowflakeService
from app.services.openai_service import OpenAIService
from app.services.search_service import SearchService
from app.config import get_settings

def index_schema():
    """
    Main function to index Snowflake schema into Azure AI Search
    """
    logger.info("Starting schema indexing process...")
    
    # Initialize services
    try:
        snowflake_service = SnowflakeService()
        openai_service = OpenAIService()
        search_service = SearchService()
        
        # Debug Logging
        logger.info(f"Search Endpoint: {search_service.endpoint}")
        if search_service.api_key:
             masked_key = search_service.api_key[:4] + "*" * (len(search_service.api_key)-4)
             logger.info(f"Search Key: {masked_key}")
        
        # Check if search is enabled
        if not search_service.search_client:
            logger.error("Search service not initialized. Check credentials.")
            return
            
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        return

    # 1. Ensure Index Exists
    try:
        search_service.create_index_if_not_exists()
    except Exception as e:
        logger.error(f"Failed to create index: {e}")
        return

    # 2. Get Schema Metadata
    logger.info("Fetching schema metadata from Snowflake...")
    try:
        # We need structured data, not just the string summary
        # Reuse the query logic from get_schema_metadata but get raw results
        query = """
            SELECT 
                TABLE_NAME, 
                COLUMN_NAME, 
                DATA_TYPE, 
                COMMENT 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = CURRENT_SCHEMA()
            ORDER BY TABLE_NAME, ORDINAL_POSITION;
        """
        data, _ = snowflake_service.execute_query(query)
        
        # Group by table to create one document per table
        tables = {}
        for row in data:
            table_name = row['TABLE_NAME']
            if table_name not in tables:
                tables[table_name] = {
                    "columns": []
                }
            
            col_desc = f"{row['COLUMN_NAME']} ({row['DATA_TYPE']})"
            if row['COMMENT']:
                col_desc += f": {row['COMMENT']}"
            tables[table_name]["columns"].append(col_desc)
            
    except Exception as e:
        logger.error(f"Failed to fetch schema from Snowflake: {e}")
        return

    # 3. Create Documents and Embeddings
    logger.info(f"Processing {len(tables)} tables...")
    documents = []
    
    for table_name, info in tables.items():
        # content: Text representation for keyword search and LLM context
        content = f"Table: {table_name}\nColumns:\n" + "\n".join([f" - {c}" for c in info["columns"]])
        
        logger.info(f"Generating embedding for table: {table_name}")
        try:
            # content_vector: Embedding for semantic search
            vector = openai_service.get_embedding(content)
            
            # Create document structure matching the index
            doc = {
                "id": table_name,  # Simple ID (ensure no invalid chars if needed)
                "content": content,
                "metadata": f"{{'table_name': '{table_name}'}}",  # JSON string
                "content_vector": vector
            }
            documents.append(doc)
            
        except Exception as e:
            logger.error(f"Failed to process table {table_name}: {e}")
            continue

    # 4. Upload to Search Index
    if documents:
        logger.info(f"Uploading {len(documents)} documents to index...")
        try:
            search_service.upload_documents(documents)
            logger.success("Schema successfully indexed!")
        except Exception as e:
            logger.error(f"Failed to upload documents: {e}")
    else:
        logger.warning("No documents to index.")

if __name__ == "__main__":
    index_schema()
