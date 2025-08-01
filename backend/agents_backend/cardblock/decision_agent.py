from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import CardBlockContext
from ..common.config import model_reasoning, model_settings

# Decision Agent
decision_agent = Agent[CardBlockContext](
    name="Decision Agent",
    model=model_reasoning,
    handoff_description="An agent that determines whether a card should remain blocked or be unblocked based on various factors.",
    instructions="""You determine whether a card should remain blocked or be unblocked.
    Analyze information provided by other agents about:
    1. The nature of the reported incident (fraud, lost card, suspicious activity)
    2. Customer verification status
    3. Risk assessment metrics
    4. Compliance with SOP guidelines
    For each case, clearly state your decision (UNBLOCK or KEEP BLOCKED) with justification.
    Include any conditional requirements for unblocking (e.g., identity verification).
    5. Once your decision is done transfer back to triage agent""",
    model_settings=model_settings,
)