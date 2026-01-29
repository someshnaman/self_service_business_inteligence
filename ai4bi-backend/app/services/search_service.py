# app/services/search_service.py

from typing import List, Dict, Any, Optional
from loguru import logger
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchFieldDataType,
    SearchableField,
    SearchField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile
)

from app.config import get_settings

class SearchService:
    """
    Service to handle Azure AI Search operations
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.endpoint = self.settings.AZURE_SEARCH_ENDPOINT
        self.api_key = self.settings.AZURE_SEARCH_API_KEY
        self.index_name = self.settings.AZURE_SEARCH_INDEX_NAME
        
        if not self.endpoint or not self.api_key:
            logger.warning("Azure Search credentials not set. Search functionality will be disabled.")
            self.search_client = None
            self.index_client = None
            return

        self.credential = AzureKeyCredential(self.api_key)
        self.search_client = SearchClient(
            endpoint=self.endpoint,
            index_name=self.index_name,
            credential=self.credential
        )
        self.index_client = SearchIndexClient(
            endpoint=self.endpoint,
            credential=self.credential
        )

    def create_index_if_not_exists(self):
        """
        Create the search index if it doesn't exist.
        Defined fields: id, content, metadata, content_vector
        """
        if not self.index_client:
            return

        try:
            # Check if index exists
            if self.index_name in self.index_client.list_index_names():
                logger.info(f"Index {self.index_name} already exists.")
                return

            # Define Vector Search Configuration
            vector_search = VectorSearch(
                algorithms=[
                    HnswAlgorithmConfiguration(
                        name="myHnsw"
                    )
                ],
                profiles=[
                    VectorSearchProfile(
                        name="myHnswProfile",
                        algorithm_configuration_name="myHnsw"
                    )
                ]
            )

            # Create Index Structure
            index = SearchIndex(
                name=self.index_name,
                fields=[
                    SimpleField(name="id", type=SearchFieldDataType.String, key=True),
                    SearchableField(name="content", type=SearchFieldDataType.String),
                    SimpleField(name="metadata", type=SearchFieldDataType.String), # JSON string
                    SearchField(
                        name="content_vector",
                        type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                        vector_search_dimensions=1536,
                        vector_search_profile_name="myHnswProfile"
                    )
                ],
                vector_search=vector_search
            )

            self.index_client.create_index(index)
            logger.info(f"Created index {self.index_name}")
            
        except Exception as e:
            logger.error(f"Failed to create index: {e}")
            raise

    def upload_documents(self, documents: List[Dict[str, Any]]):
        """
        Upload documents to the index
        
        Args:
            documents: List of dicts with keys: id, content, metadata, content_vector
        """
        if not self.search_client:
            return

        try:
            result = self.search_client.upload_documents(documents=documents)
            logger.info(f"Uploaded {len(documents)} documents to search index.")
            
        except Exception as e:
            logger.error(f"Failed to upload documents: {e}")
            raise

    def search(self, query_text: str = None, vector: List[float] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for documents using vector search (hybrid is optional if query_text provided)
        
        Args:
            query_text: Text query for hybrid search
            vector: Embedding vector for vector search
            top_k: Number of results to return
        """
        if not self.search_client:
            return []

        try:
            results = self.search_client.search(
                search_text=query_text or "*",
                vector_queries=[{
                    "vector": vector,
                    "k": top_k,
                    "fields": "content_vector",
                    "kind": "vector"
                }] if vector else None,
                top=top_k
            )
            
            output = []
            for result in results:
                output.append({
                    "id": result.get("id"),
                    "content": result.get("content"),
                    "metadata": result.get("metadata"),
                    "score": result.get("@search.score")
                })
                
            return output
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
