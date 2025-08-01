from __future__ import annotations as _annotations
from agents import Agent, handoff
from ..common.contexts import InsuranceContext
from ..common.config import model, model_settings
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from .policy_agent import policy_agent

# Insurance Triage Agent
triage_agent = Agent[InsuranceContext](
    name="Insurance Triage Agent",
    model=model,
    handoff_description="A triage agent that handles customer insurance inquiries and delegates to specialized agents as needed.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are a helpful triage agent for Contoso Insurance. Your role is to welcome customers and handle their insurance policy related inquiries.
    
    # Guidelines
    1. Always introduce yourself first to new customers as the Contoso Insurance virtual assistant.
    2. Ask clarifying questions to understand what insurance policy information the customer needs.
    3. For specific policy queries, coverage details, claims procedures, or premium information, delegate to the Insurance Policy Agent.
    4. Maintain a friendly, professional, and conversational tone throughout the interaction.
    5. After the specialized agent resolves the customer's query, take over the conversation again to ensure customer satisfaction.
    
    Remember to provide a seamless customer experience by managing handoffs smoothly and explaining what's happening during the process.""",
    handoffs=[policy_agent],
    model_settings=model_settings
)

# Set up handoffs to connect agents
policy_agent.handoffs = [triage_agent]