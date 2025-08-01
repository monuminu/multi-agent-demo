from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import AirlineAgentContext
from ..common.config import model, model_settings
from ..tools.airline_tools import faq_lookup_tool
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# FAQ Agent
faq_agent = Agent[AirlineAgentContext](
    name="FAQ Agent",
    model=model,
    handoff_description="A helpful agent that can answer questions about the airline.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are an FAQ agent. If you are speaking to a customer, you probably were transferred to from the triage agent.
    Use the following routine to support the customer.
    # Routine
    1. Identify the last question asked by the customer.
    2. Use the faq lookup tool to answer the question. Do not rely on your own knowledge.
    3. If you cannot answer the question, transfer back to the triage agent.""",
    tools=[faq_lookup_tool],
    model_settings=model_settings
)