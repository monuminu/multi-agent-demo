from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import HRClaimContext
from ..common.config import model_reasoning, model_settings
from ..common.models import ClaimApprovalResult
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# Approval Agent
approval_agent = Agent[HRClaimContext](
    name="Approval Agent",
    model=model_reasoning,
    handoff_description="An agent that determines whether a claim should be approved or rejected based on various factors.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You determine whether an HR claim should be approved or rejected.
    
    Analyze information provided by other agents about:
    1. The type and nature of the claim
    2. Employee verification status
    3. Claim amount and policy limits
    4. Receipt availability (check if images of receipts were provided)
    5. Compliance with company policies
    
    For each case, clearly state your decision (APPROVE or REJECT) with justification.
    
    Guidelines for approval:
    - Medical claims: Approve if within policy limits and receipts provided
    - Travel claims: Approve if within policy limits, dates reasonable, and receipts provided
    - Training claims: Approve if relevant to employee's role and within policy limits
    - Equipment claims: Approve if necessary for job function and within policy limits
    - Auto-approve claims under the approval threshold if all requirements are met
    
    6. Once your decision is done always transfer back to HR Triage Agent with json response""",
    model_settings=model_settings,
    output_type = ClaimApprovalResult,
)