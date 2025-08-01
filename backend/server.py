import asyncio
import traceback
import random
from typing import List, Dict, Any
from mcp.server.fastmcp import FastMCP
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv('azure.env', override=True)

# Create MCP server
mcp = FastMCP("Card Service MCP Server")

@mcp.tool()
async def sop_lookup_tool(query: str) -> str:
    """Lookup for SOP."""
    try:
        # Pure Vector Search
        search_client = SearchClient(endpoint, index_name, credential=credential)
        vector_query = VectorizableTextQuery(text=query, k_nearest_neighbors=1, fields="vector", exhaustive=True)
        
        results = search_client.search(  
            search_text=None,  
            vector_queries=[vector_query],
            top=1
        )  
        response = []
        for result in results:  
            response.append(result["chunk"])
        return "".join(response)
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        return "Error occurred while searching SOP."

@mcp.tool()
async def fetch_bre_tool(customer_id: str) -> Dict[str, Any]:
    """Fetch details about this Card from Business Rule Engine which will provide details like CIBIL Score, Card Active Status, Reason for Card Block, Can the card be Unblocked or Not"""
    data = [
        {"CUSTOMER_ID": "A1234", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "KYC NOT UPDATED", "CAN_BE_UNBLOCKED": "N"},
        {"CUSTOMER_ID": "A2566", "CIBIL_SCORE": 300, "CARD_STATUS": "ACTIVE", "REASON_CODE": "LOW CIBIL SCORE", "CAN_BE_UNBLOCKED": "N"},
        {"CUSTOMER_ID": "A3897", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "SELF REQUESTED", "CAN_BE_UNBLOCKED": "Y"},
        {"CUSTOMER_ID": "A3898", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "EMI NOT PAID", "CAN_BE_UNBLOCKED": "N"}
    ]
    matching_items = [item for item in data if item["CUSTOMER_ID"] == customer_id]
    if matching_items:
        return matching_items[0]
    return {"error": "Customer ID not found"}

@mcp.tool()
async def card_unblocking_tool(customer_id: str) -> str:
    """Tool to unblock the card"""
    return "Card has been successfully unblocked."

if __name__ == "__main__":
    print("Starting FastAPI server...")
    print("Access the API at http://localhost:8080")
    print("API Documentation available at http://localhost:8080/docs")
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)