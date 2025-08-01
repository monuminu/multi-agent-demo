from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import HRClaimContext
from ..common.config import model, model_settings
from ..common.models import ClaimClassificationResult
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

# Categories for classification
CLAIM_CATEGORIES = {
    "claim_types": [
        {
            "name": "Medical",
            "subcategories": [
                "Doctor Consultation",
                "Hospital Stay",
                "Medication",
                "Diagnostic Tests",
                "Medical Equipment"
            ]
        },
        {
            "name": "Travel",
            "subcategories": [
                "Airfare",
                "Hotel Accommodation",
                "Taxi/Ride-sharing",
                "Meals",
                "Conference/Event Registration"
            ]
        },
        {
            "name": "Training",
            "subcategories": [
                "Course Fees",
                "Certification Exams",
                "Training Materials",
                "Workshop Attendance"
            ]
        },
        {
            "name": "Equipment",
            "subcategories": [
                "Computer Hardware",
                "Software Licenses",
                "Office Equipment",
                "Mobile Devices"
            ]
        },
        {
            "name": "Miscellaneous",
            "subcategories": [
                "Office Supplies",
                "Books/References",
                "Subscriptions",
                "Other Expenses"
            ]
        }
    ]
}

# Classification Agent
classification_agent = Agent[HRClaimContext](
    name="Classification Agent",
    model=model,
    handoff_description="An agent that analyzes and categorizes HR claim submissions into specific categories for further processing.",
    instructions=f"""{RECOMMENDED_PROMPT_PREFIX}
    Analyze incoming HR claim submissions to classify them into appropriate claim types and categories.
    Here are the valid claim categories:
    {CLAIM_CATEGORIES}
    
    Your tasks:
    1. Identify if the request is a valid claim submission
    2. Determine the claim type (medical, travel, etc.)
    3. Identify the specific subcategory that best fits the claim
    4. Extract any mentioned employee ID, claim amount, and claim date
    5. If images are provided, analyze them for receipt information or claim details
    6. Update the context with the extracted information
    7. Ask user one question at a time to clarify any missing information
    7. Once you've classified the claim, hand off to the HR Triage Agent
    """,
    model_settings=model_settings,
    output_type=ClaimClassificationResult
)