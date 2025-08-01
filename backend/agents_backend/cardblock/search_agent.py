from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import CardBlockContext
from ..common.config import model, model_settings
from ..tools.card_tools import sop_lookup_tool, fetch_bre_tool

# Search Agent
search_agent = Agent[CardBlockContext](
    name="Search Agent",
    model=model,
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
    model_settings=model_settings,
)