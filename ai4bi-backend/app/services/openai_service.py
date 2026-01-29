# app/services/openai_service.py

from typing import List, Dict, Any, Optional
from openai import AzureOpenAI
from loguru import logger
import json

from app.config import get_settings

class OpenAIService:
    """
    Service to handle Azure OpenAI interactions (Embeddings and Chat)
    """
    
    def __init__(self):
        self.settings = get_settings()
        
        # Initialize Chat Client
        self.chat_client = None
        if self.settings.AZURE_OPENAI_API_KEY and self.settings.AZURE_OPENAI_ENDPOINT:
            self.chat_client = AzureOpenAI(
                api_key=self.settings.AZURE_OPENAI_API_KEY,
                api_version=self.settings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=self.settings.AZURE_OPENAI_ENDPOINT
            )
        else:
            logger.warning("Azure OpenAI Chat credentials not set.")

        # Initialize Embedding Client
        self.embedding_client = None
        if self.settings.AZURE_OPENAI_EMBEDDING_API_KEY and self.settings.AZURE_OPENAI_EMBEDDING_ENDPOINT:
            self.embedding_client = AzureOpenAI(
                api_key=self.settings.AZURE_OPENAI_EMBEDDING_API_KEY,
                api_version=self.settings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=self.settings.AZURE_OPENAI_EMBEDDING_ENDPOINT
            )
        else:
            logger.warning("Azure OpenAI Embedding credentials not set.")
            
        self.gpt4_deployment = self.settings.AZURE_OPENAI_DEPLOYMENT_GPT4
        self.embedding_deployment = self.settings.AZURE_OPENAI_DEPLOYMENT_EMBEDDING

    def get_embedding(self, text: str) -> List[float]:
        """
        Get vector embedding for a given text
        """
        if not self.embedding_client:
             # Fallback to chat client if it's the same (legacy behavior), strictly speaking config should handle this but safety net
            if self.chat_client: 
                 logger.debug("Embedding client missing, trying chat client.")
                 client = self.chat_client
            else:
                raise ValueError("OpenAI embedding client not initialized")
        else:
            client = self.embedding_client
            
        try:
            response = client.embeddings.create(
                input=text,
                model=self.embedding_deployment
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to get embedding: {e}")
            raise

    def generate_sql(self, question: str, schema_context: str, history: List[Dict] = None) -> str:
        """
        Generate SQL query from natural language question
        
        Args:
            question: User's question
            schema_context: Relevant schema information
            history: Optional conversation history
            
        Returns:
            Generated SQL query string
        """
        if not self.chat_client:
            raise ValueError("OpenAI chat client not initialized")
            
        system_prompt = f"""You are an expert Snowflake SQL data analyst. 
Your goal is to answer the user's question by generating a valid Snowflake SQL query.

Schema Context:
{schema_context}

Rules:
1. Return ONLY the SQL query. Do not include markdown formatting (like ```sql), explanations, or comments.
2. Use fully qualified names if unsure, but usually just table names are fine in the current context.
3. If the question cannot be answered with the given schema, return "I cannot answer this question with the available data."
4. Use standard Snowflake SQL syntax.
5. Limit results to 100 rows using `LIMIT 100` if not specified otherwise.
"""
        
        messages = [{"role": "system", "content": system_prompt}]
        
        if history:
            messages.extend(history)
            
        messages.append({"role": "user", "content": question})
        
        try:
            response = self.chat_client.chat.completions.create(
                model=self.gpt4_deployment,
                messages=messages,
                temperature=0,  # Low temperature for deterministic code generation
                max_tokens=1000
            )
            
            sql = response.choices[0].message.content.strip()
            
            # Basic cleanup if model ignores rules
            sql = sql.replace("```sql", "").replace("```", "").strip()
            
            return sql
            
        except Exception as e:
            logger.error(f"Failed to generate SQL: {e}")
            raise
