from __future__ import annotations as _annotations
from agents import function_tool
from ..common.contexts import InsuranceContext
import os
import traceback
from azure.search.documents.aio import SearchClient
from azure.search.documents.models import VectorizableTextQuery
from azure.core.credentials import AzureKeyCredential

# Azure Search setup
endpoint = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"]
credential = AzureKeyCredential(os.environ["AZURE_SEARCH_ADMIN_KEY"])
index_name = "phonepe-insuranc-index"

@function_tool(
    name_override="search_policy", description_override="Search for relevant policy documents."
)
async def search_policy(query: str, title: str = None) -> str:
    """Search for relevant policy documents.
    
    Args:
        query: The search query text
        title: Optional title to search for
    """
    try:
        print(f"Query: {query} Title: {title}")
        search_client = SearchClient(endpoint, index_name, credential=credential)
        if title is not None:
           filter = f"title eq '{title}'"
        else:
           filter = None
        search_params = {
            "search_text": query,
            "vector_queries": [VectorizableTextQuery(text=query, k_nearest_neighbors=50, fields="vector")],
            "query_type": "full",
            "top": 5,
            "select": ["title", "chunk"]
        }
        
        # Apply filter if present
        if filter:
            print(f"Applying filter: {filter}")
            search_params["filter"] = filter
        
        results = await search_client.search(**search_params)
        
        formatted_results = "No Results Found"
        formatted_results = "\n".join([f"{result['title']}\n{result['chunk']}" async for result in results])
        return formatted_results
    
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        return "Error occurred while searching SOP."