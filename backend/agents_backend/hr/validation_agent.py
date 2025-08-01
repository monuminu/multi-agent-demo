from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import HRClaimContext
from ..common.config import model, model_settings
from ..common.models import ClaimValidationResult
from ..tools.hr_tools import validate_employee, get_claim_policy
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# Validation Agent
validation_agent = Agent[HRClaimContext](
    name="Validation Agent",
    model=model,
    tools=[validate_employee, get_claim_policy],
    handoff_description="An agent that validates HR claim submissions to ensure they are complete and meet policy requirements.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    You validate HR claim submissions to ensure they meet all requirements.
    
    Your tasks:
    1. Use the validate_employee tool to verify the employee exists and is active
    2. Use the get_claim_policy tool to check the claim policy for the claim type
    3. Verify that all required information is present (employee ID, claim type, amount, date, description)
    4. Check if the claim amount is within the policy limits
    5. Verify if receipts are required and provided for the claim type
    6. Check if the uploaded images contain required documentation (receipts, forms, etc.)
    7. Identify any missing or invalid information
    8. Update the context with validation results, including the receipt_provided field based on the presence of uploaded images
    9. Hand off back to the HR Triage Agent with your findings""",
    model_settings=model_settings,
    output_type=ClaimValidationResult
)