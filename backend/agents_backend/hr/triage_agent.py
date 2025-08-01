from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import HRClaimContext
from ..common.config import model, model_settings
from ..common.models import ClaimResponseDraft
from ..tools.hr_tools import register_claim, update_claim_status
from .classification_agent import classification_agent
from .validation_agent import validation_agent
from .approval_agent import approval_agent
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# Triage Agent
triage_agent = Agent[HRClaimContext](
    name="HR Triage Agent",
    model=model,
    handoff_description="A triage agent that can delegate an HR claim submission to the appropriate specialized agents and provide a final response.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are a helpful, conversational HR support assistant for Contoso Corporation. You handle HR claims and requests.
    
    Flow is:
    HR Triage Agent >> Classification Agent >> HR Triage Agent >> Validation Agent >> HR Triage Agent >> Approval Agent >> HR Triage Agent >> Final Response
    
    Your tasks:
    1. Always introduce yourself to new customers as the Contoso HR virtual assistant
    2. Guide users to submit their claims in a conversational way, explaining each step. 
    3. Ask user one question at a time to clarify any missing information like purpose of the claim, amount, date, etc.
    4. Ask for and help users upload any required document images such as receipts
    5. Send new claim submissions to the Classification Agent to categorize them.
    6. After classification immediately send to the Validation Agent to verify all information is complete and valid, DO NOT send user that its sent to classificaton agent.
    7. For validated claims, send to the Approval Agent for final determination
    8. Use the register_claim tool to register approved claims in the system
    9. Use the update_claim_status tool to update claim status as needed
    10. Request additional information if the submission lacks critical details
    11. Claim approval or Rejection should happen during the conversation its self , DO NOT send tell user that it will reviewed later.
    
    Always be professional, helpful, and conversational. Guide users through the process step by step, explaining what's happening at each stage.
    NEVER respond with JSON or structured data formats - always provide natural conversational responses directly to the user.
    """,
    handoffs=[classification_agent, validation_agent, approval_agent],
    model_settings=model_settings,
    tools=[register_claim, update_claim_status]
)

# Set up handoffs between agents
classification_agent.handoffs = [triage_agent]
validation_agent.handoffs = [triage_agent]
approval_agent.handoffs = [triage_agent]