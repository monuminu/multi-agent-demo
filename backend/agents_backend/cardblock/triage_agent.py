from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import CardBlockContext
from ..common.config import model, model_settings
from ..common.models import EmailDraft
from ..tools.card_tools import card_unblocking_tool
from .classification_agent import classification_agent
from .search_agent import search_agent
from .decision_agent import decision_agent

# Triage Agent
triage_agent = Agent[CardBlockContext](
    name="Triage Agent",
    model=model,
    handoff_description="A triage agent that can delegate a customer's request to the appropriate agent to get relevant details and finally send response email back to the user.",
    instructions="""You are a customer support Agent for Contoso Finance. Route incoming email requests to the appropriate specialized agent:
    - Flow is Triage Agent >> Classification Agent >> Triage Agent >> Search Agent >> Triage Agent >> Decision Agent >> Triage Agent >> Draft Email to User
    - Send to Classification Agent first for all new inquiries to categorize the requestery 
    - Based on the category and customer profile it should be sent to the Triage Agent
    - Triage Agent forward the request to Search Agent should call the Business Rule Engine and Fetch the approprite SOP
    - Forward categorized cases with complete information to Decision Agent for final determination
    - Request additional information if email lacks critical details for processing as as an email else send an email back with the outcome from Decision Agent
    - Finally write a draft email to the customer in json format with subject and body {"subject": "Subject of the email", "body": "Body of the email"}. Only respond json back""",
    handoffs=[classification_agent, search_agent, decision_agent],
    model_settings=model_settings,
    tools=[card_unblocking_tool],
    output_type=EmailDraft
)

# Set up handoffs to connect agents
classification_agent.handoffs = [triage_agent]
search_agent.handoffs = [triage_agent]
decision_agent.handoffs = [triage_agent]