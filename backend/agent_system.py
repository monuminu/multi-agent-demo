from __future__ import annotations as _annotations
from dotenv import load_dotenv
import os
import json
import logging
import traceback
load_dotenv('azure.env', override=True)
from openai.types.responses import ResponseTextDeltaEvent
from openai import AsyncAzureOpenAI
from azure.ai.projects.models import (
    AgentStreamEvent,
    MessageDeltaChunk,
    MessageRole,
    ThreadRun,
)
from agents_backend import (
    Agent,
    RunContextWrapper,
    Runner,
    TResponseInputItem,
    function_tool,
    handoff,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
    set_default_openai_client,
    set_default_openai_api,
    ModelSettings,
    trace,
)
from agents_backend import Agent, Runner


import asyncio
import random
import uuid
from typing import Dict, Any

from pydantic import BaseModel, Field
from agents_backend import (
    Agent,
    Runner,
    RunContextWrapper,
    function_tool,
    trace
)

from openai.types.responses import (
    EasyInputMessageParam,
    Response,
    ResponseCompletedEvent,
    ResponseContentPartAddedEvent,
    ResponseContentPartDoneEvent,
    ResponseCreatedEvent,
    ResponseFileSearchToolCallParam,
    ResponseFunctionCallArgumentsDeltaEvent,
    ResponseFunctionToolCall,
    ResponseFunctionToolCallParam,
    ResponseInputContentParam,
    ResponseInputImageParam,
    ResponseInputTextParam,
    ResponseOutputItem,
    ResponseOutputItemAddedEvent,
    ResponseOutputItemDoneEvent,
    ResponseOutputMessage,
    ResponseOutputMessageParam,
    ResponseOutputRefusal,
    ResponseOutputText,
    ResponseRefusalDeltaEvent,
    ResponseTextDeltaEvent,
    ResponseUsage,
)
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter
from azure.monitor.opentelemetry import configure_azure_monitor
exporter = AzureMonitorTraceExporter.from_connection_string(
    os.environ["APPLICATIONINSIGHTS_CONNECTION_STRING"]
)
from openinference.instrumentation.openai_agents import OpenAIAgentsInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace import TracerProvider


from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential

endpoint = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"]
credential = AzureKeyCredential(os.environ["AZURE_SEARCH_ADMIN_KEY"])
index_name = os.getenv("AZURE_SEARCH_INDEX", "int-vec")

tracer_provider = TracerProvider()
trace.set_tracer_provider(tracer_provider)
tracer = trace.get_tracer(__name__)
span_processor = BatchSpanProcessor(exporter, schedule_delay_millis=60000)
trace.get_tracer_provider().add_span_processor(span_processor)
OpenAIAgentsInstrumentor().instrument()

configure_azure_monitor(connection_string=os.environ["APPLICATIONINSIGHTS_CONNECTION_STRING"])


# Disable verbose connection logs
logger = logging.getLogger("azure.core.pipeline.policies.http_logging_policy")
logger.setLevel(logging.WARNING)
set_tracing_disabled(False)

azure_client = AsyncAzureOpenAI(
    api_version=os.environ["OPENAI_API_VERSION"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)
DEPLOYMENT_NAME = "gpt-4o-sweden"
DEPLOYMENT_NAME_REASONING = "o3-mini"
DEPLOYMENT_NAME_MINI = "gpt-4o-mini"
model_slm = OpenAIChatCompletionsModel(
        model=DEPLOYMENT_NAME_MINI,
        openai_client=azure_client,
    )

model=OpenAIChatCompletionsModel(
        model=DEPLOYMENT_NAME,
        openai_client=azure_client,
    )
model_reasoning = OpenAIChatCompletionsModel(
        model=DEPLOYMENT_NAME,
        openai_client=azure_client,
    )

model_settings = ModelSettings(
    max_tokens=1024,
    temperature=0,
    top_p=0.1,
    frequency_penalty=0.0,
    presence_penalty=0.0,
    parallel_tool_calls=False,
    tool_choice="auto"
)

CATEGORY_CHOICES = {  
  "categories": [  
    {  
      "name": "EMI Card Issues",  
      "subcategories": [  
        "Unable to View EMI Card",  
        "Unblock EMI Card",  
        "Activation for Online Shopping"  
      ]  
    },  
    {  
      "name": "Loan-Related Issues",  
      "subcategories": [  
        "EMI Payment Not Reflected",  
        "Bounce Charges/Overdue Charges",  
        "Loan Application Status",  
        "Loan Cancellation Requests",  
        "Loan Disbursement Delays",  
        "Loan Foreclosure Refund"  
      ]  
    },  
    {  
      "name": "Refund Requests",  
      "subcategories": [  
        "Excess EMI Deduction Refund",  
        "Overcharged EMI Refund",  
        "EMI Card Fee Refund"  
      ]  
    },  
    {  
      "name": "Account Updates",  
      "subcategories": [  
        "Mobile Number Update",  
        "Email ID Update",  
        "Address Update (Residential/Communication)",  
        "KYC Update",  
        "Name Correction",  
        "Date of Birth Update",  
        "PAN Card Update"  
      ]  
    },  
    {  
      "name": "Service Complaints",  
      "subcategories": [  
        "ECS Issues (Failed Auto-Debit)",  
        "Miscommunication Regarding Loan Terms",  
        "Delay in Resolution",  
        "Unprofessional Customer Service"  
      ]  
    },  
    {  
      "name": "Loan Offers",  
      "subcategories": [  
        "Pre-Approved Loan Queries",  
        "Loan Eligibility Questions",  
        "Interest Rate and Tenure Concerns"  
      ]  
    },  
    {  
      "name": "Account and Card Closures",  
      "subcategories": [  
        "EMI Card Deactivation",  
        "Removal of Bank Details and Mandates",  
        "Auto-Pay Cancellation Requests"  
      ]  
    },  
    {  
      "name": "Flexi Loan Queries",  
      "subcategories": [  
        "Interest Rate Details",  
        "Tenure Extension",  
        "Repayment Instructions"  
      ]  
    },  
    {  
      "name": "Document Requests",  
      "subcategories": [  
        "Loan Agreement Copy",  
        "NOC (No Objection Certificate)",  
        "Account Statements (Loan/Deposit)"  
      ]  
    }
  ]  
}

@function_tool(
    name_override="sop_lookup_tool", description_override="Lookup for SOP."
)
async def sop_lookup_tool(query: str) -> str:
    try:
        # Pure Vector Search

        search_client = SearchClient(endpoint, index_name, credential=credential)
        vector_query = VectorizableTextQuery(text=query, k_nearest_neighbors=1, fields="vector", exhaustive=True)
        # Use the below query to pass in the raw vector query instead of the query vectorization
        # vector_query = RawVectorQuery(vector=generate_embeddings(query), k_nearest_neighbors=3, fields="vector")  
        
        results = search_client.search(  
            search_text=None,  
            vector_queries= [vector_query],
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
    data  = [{"CUSTOMER_ID": "A1234", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "KYC NOT UPDATED", "CAN_BE_UNBLOCKED": "N"},
             {"CUSTOMER_ID": "A2566", "CIBIL_SCORE": 300, "CARD_STATUS": "ACTIVE", "REASON_CODE": "LOW CIBIL SCORE", "CAN_BE_UNBLOCKED": "N"},
             {"CUSTOMER_ID": "A3897", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "SELF REQUESTED", "CAN_BE_UNBLOCKED": "Y"},
             {"CUSTOMER_ID": "A3898", "CIBIL_SCORE": 700, "CARD_STATUS": "ACTIVE", "REASON_CODE": "EMI NOT PAID", "CAN_BE_UNBLOCKED": "N"}]
    return [item for item in data if item["CUSTOMER_ID"] == customer_id][0]


@function_tool(
    name_override="card_unblocking_tool", description_override="Tool to unblock the card"
)
async def card_unblocking_tool(customer_id: str) -> str:
    return "Card has been successfully unblocked."

# Context class for card blocking scenario
class CardBlockContext(BaseModel):
    card_number: str | None = None
    customer_name: str | None = None
    customer_id: str | None = None
    block_reason: str | None = None
    category: str | None = None
    can_unblock: bool | None = None


class ClassificationResult(BaseModel):
    issue_category: str = Field(description="Category of the email")
    issue_subcategory: str = Field(description="Subcategory of the email")
    is_valid_card_unblocking_request: bool = Field(description="Whether the request is valid for unblocking the card")

class SearchResult(BaseModel):
    sop: str = Field(description="SOP For the query")
    business_rule_engine_results: str = Field(description="Details from Business Rule Engine")
    
class DecisionResult(BaseModel):
    decision: str = Field(description="Decision to keep the card blocked or unblock it")
    justification: str = Field(description="Justification for the decision")
    
class EmailDraft(BaseModel):
    subject: str = Field(description="Subject of the email")
    body: str = Field(description="Body of the email")

# Setup agents with context
decision_agent = Agent[CardBlockContext](
    name="Decision Agent",
    model = model_reasoning,
    handoff_description="An agent that determines whether a card should remain blocked or be unblocked based on various factors.",
    instructions="""You determine whether a card should remain blocked or be unblocked.
    Analyze information provided by other agents about:
    1. The nature of the reported incident (fraud, lost card, suspicious activity)
    2. Customer verification status
    3. Risk assessment metrics
    4. Compliance with SOP guidelines
    For each case, clearly state your decision (UNBLOCK or KEEP BLOCKED) with justification.
    Include any conditional requirements for unblocking (e.g., identity verification).
    5. Once your decision is done transfer backt to triage agent""",
    model_settings = model_settings,
)

classification_agent = Agent[CardBlockContext](
    name="Classification Agent",
    model = model,
    handoff_description="An agent that analyzes and categorizes card block issues into specific categories for further processing.",
    instructions=f"""Analyze incoming emails to classify card block issues into category and subcategory.:
    Here are the categories:
    {CATEGORY_CHOICES}
    Once you get the classified category transfer back to triage agent and respond in json format""",
    #output_type = ClassificationResult,
    model_settings = model_settings,
)

search_agent = Agent[CardBlockContext](
    name="Search Agent",
    model = model,
    tools=[sop_lookup_tool, fetch_bre_tool],
    handoff_description="An agent that searches Standard Operating Procedures to find relevant policies for card blocking scenarios.",
    instructions="""You search Standard Operating Procedures (SOP) documents for card blocking policies.
    When receiving a query:
    1. Extract key terms related to card blocking scenarios
    2. Use the sop_lookup_tool to find relevant procedures
    3. Summarize the applicable policies, requirements for unblocking, verification steps required
    4. Include specific SOP reference numbers and compliance requirements
    Provide concise, accurate information directly from the SOP without interpretation.
    5. Once you get the relevant information handoff to triage agent Do NOT make any decision using approprite tool call""",
    model_settings = model_settings,
)

triage_agent = Agent[CardBlockContext](
    name="Triage Agent",
    model = model,
    handoff_description="A triage agent that can delegate a customer's request to the appropriate agent to get relevant details and finally send response email back to the user.",
    instructions="""You are a customer support Agent for Contoso Finance. Route incoming email requests to the appropriate specialized agent:
    - Flow is Triage Agent >> Classification Agent >> Triage Agent >> Search Agent >> Triage Agent >> Decision Agent >> Triage Agent >> Draft Email to User
    - Send to Classification Agent first for all new inquiries to categorize the requestery 
    - Based on the category and customer profile it should be sent to the Triage Agent
    - Triage Agent forward the request to Search Agent should call the Business Rule Engine and Fetch the approprite SOP
    - Forward categorized cases with complete information to Decision Agent for final determination
    - Request additional information if email lacks critical details for processing as as an email else send an email back with the outcome from Decision Agent
    - Finally write a draft email to the customer in json format with subject and body {""subject"": "Subject of the email", "body": "Body of the email"}. Only respond json back""",
    handoffs=[classification_agent, search_agent, decision_agent],
    model_settings = model_settings,
    tools=[card_unblocking_tool],
    output_type = EmailDraft
)

# Set up handoffs between agents
#triage_agent.handoffs.append(classification_agent)
classification_agent.handoffs.append(triage_agent)
search_agent.handoffs.append(triage_agent)
decision_agent.handoffs.append(triage_agent)