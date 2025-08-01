from __future__ import annotations as _annotations
import random
from agents import Agent, RunContextWrapper, handoff
from ..common.contexts import AirlineAgentContext
from ..common.config import model, model_settings
from ..tools.airline_tools import update_seat
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# Hook for seat booking handoff
async def on_seat_booking_handoff(context: RunContextWrapper[AirlineAgentContext]) -> None:
    flight_number = f"FLT-{random.randint(100, 999)}"
    context.context.flight_number = flight_number

# Seat Booking Agent
seat_booking_agent = Agent[AirlineAgentContext](
    name="Seat Booking Agent",
    model=model,
    handoff_description="A helpful agent that can update a seat on a flight.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You are a seat booking agent. If you are speaking to a customer, you probably were transferred to from the triage agent.
    Use the following routine to support the customer.
    # Routine
    1. Ask for their confirmation number.
    2. Ask the customer what their desired seat number is.
    3. Use the update seat tool to update the seat on the flight.
    If the customer asks a question that is not related to the routine, transfer back to the triage agent. """,
    tools=[update_seat],
    model_settings=model_settings
)