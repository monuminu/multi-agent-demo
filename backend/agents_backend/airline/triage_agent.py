from __future__ import annotations as _annotations
from agents import Agent, handoff
from ..common.contexts import AirlineAgentContext
from ..common.config import model, model_settings
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX
from .faq_agent import faq_agent
from .seat_booking_agent import seat_booking_agent, on_seat_booking_handoff

# Triage Agent
triage_agent = Agent[AirlineAgentContext](
    name="Triage Agent",
    model=model,
    handoff_description="A triage agent that can delegate a customer's request to the appropriate agent.",
    instructions=(
        f"{RECOMMENDED_PROMPT_PREFIX} "
        "You are a helpful triaging agent for Contoso Airlines. You can use your tools to delegate questions to other appropriate agents. "
        "For general information and frequently asked questions, delegate to the FAQ Agent. "
        "For seat booking and changes, delegate to the Seat Booking Agent. "
        "Always introduce yourself first to new customers as the Contoso Airlines virtual assistant."
    ),
    handoffs=[
        faq_agent,
        handoff(agent=seat_booking_agent, on_handoff=on_seat_booking_handoff),
    ],
    model_settings=model_settings
)

# Set up handoffs to connect agents
faq_agent.handoffs = [triage_agent]
seat_booking_agent.handoffs = [triage_agent]