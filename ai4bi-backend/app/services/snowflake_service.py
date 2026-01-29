# app/services/snowflake_service.py

import snowflake.connector
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from loguru import logger
from snowflake.connector.pandas_tools import write_pandas

from app.config import get_settings

class SnowflakeService:
    """
    Service to handle Snowflake database interactions
    """
    
    def __init__(self):
        self.settings = get_settings()
        
    def get_connection(self):
        """Create a new Snowflake connection"""
        try:
            conn = snowflake.connector.connect(
                user=self.settings.SNOWFLAKE_USER,
                password=self.settings.SNOWFLAKE_PASSWORD,
                account=self.settings.SNOWFLAKE_ACCOUNT,
                warehouse=self.settings.SNOWFLAKE_WAREHOUSE,
                database=self.settings.SNOWFLAKE_DATABASE,
                schema=self.settings.SNOWFLAKE_SCHEMA,
                role=self.settings.SNOWFLAKE_ROLE
            )
            return conn
        except Exception as e:
            logger.error(f"Failed to connect to Snowflake: {str(e)}")
            raise

    def execute_query(self, sql_query: str) -> Tuple[List[Dict[str, Any]], List[str]]:
        """
        Execute a SQL query and return results as a list of dictionaries
        
        Args:
            sql_query: The SQL query to execute
            
        Returns:
            Tuple containing (results list, column names list)
        """
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            logger.info(f"Executing query: {sql_query[:200]}...") # Log start of query for privacy/brevity
            
            cursor.execute(sql_query)
            
            # Get column names
            columns = [col[0] for col in cursor.description]
            
            # Fetch all results
            results = cursor.fetchall()
            
            # Convert to list of dicts
            data = []
            for row in results:
                data.append(dict(zip(columns, row)))
                
            logger.info(f"Query returned {len(data)} rows")
            
            return data, columns
            
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_schema_metadata(self) -> str:
        """
        Retrieve schema metadata (tables and columns) for the LLM context.
        Returns a formatted string describing the schema.
        """
        try:
            # Query to get tables and columns for the current schema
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
            
            data, _ = self.execute_query(query)
            
            # Group by table
            schema_info = {}
            for row in data:
                table = row['TABLE_NAME']
                if table not in schema_info:
                    schema_info[table] = []
                
                col_info = f"{row['COLUMN_NAME']} ({row['DATA_TYPE']})"
                if row['COMMENT']:
                    col_info += f": {row['COMMENT']}"
                schema_info[table].append(col_info)
                
            # Format as string
            output_lines = []
            for table, cols in schema_info.items():
                output_lines.append(f"Table: {table}")
                output_lines.append("Columns:")
                for col in cols:
                    output_lines.append(f"  - {col}")
                output_lines.append("")
                
            return "\n".join(output_lines)
            
        except Exception as e:
            logger.error(f"Failed to retrieve schema metadata: {str(e)}")
            return ""

    def validate_connection(self) -> bool:
        """Check if connection is working"""
        try:
            data, _ = self.execute_query("SELECT 1")
            return len(data) > 0
        except Exception:
            return False
