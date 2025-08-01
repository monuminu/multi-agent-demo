from __future__ import annotations as _annotations
import os
import traceback
from agents import function_tool, RunContextWrapper
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential
from ..common.contexts import CardBlockContext

# Azure Search setup
endpoint = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"]
credential = AzureKeyCredential(os.environ["AZURE_SEARCH_ADMIN_KEY"])
index_name = os.getenv("AZURE_SEARCH_INDEX", "int-vec")

@function_tool(
    name_override="sop_lookup_tool", description_override="Lookup for SOP."
)
async def sop_lookup_tool(query: str) -> str:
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

@function_tool(
    name_override="fetch_bre_tool", description_override="Fetch details about this Card from Business Rule Engine which will provide details like CIBIL Score, Card Active Status, Reason for Card Block, Can the card be Unblocked or Not"
)
async def fetch_bre_tool(customer_id: str) -> str:
    data = [
        {"CUSTOMER_ID": "A1234", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "KYC NOT UPDATED", "CAN_BE_UNBLOCKED": "N"},
        {"CUSTOMER_ID": "A2566", "CIBIL_SCORE": 300, "CARD_STATUS": "ACTIVE", "REASON_CODE": "LOW CIBIL SCORE", "CAN_BE_UNBLOCKED": "N"},
        {"CUSTOMER_ID": "A3897", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "SELF REQUESTED", "CAN_BE_UNBLOCKED": "Y"},
        {"CUSTOMER_ID": "A3898", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "EMI NOT PAID", "CAN_BE_UNBLOCKED": "N"}
    ]
    return [item for item in data if item["CUSTOMER_ID"] == customer_id][0]


@function_tool(
    name_override="card_unblocking_tool", description_override="Tool to unblock the card"
)
async def card_unblocking_tool(customer_id: str) -> str:
    return "Card has been successfully unblocked."