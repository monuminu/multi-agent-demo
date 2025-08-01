from __future__ import annotations as _annotations
import os
import uuid
import traceback
from datetime import datetime
from agents import function_tool, RunContextWrapper
from ..common.contexts import HRClaimContext

# Mock database of claims and policies
CLAIM_POLICIES = {
    "medical": {
        "max_amount": 5000.00,
        "requires_receipt": True,
        "approval_threshold": 1000.00,
        "time_limit_days": 30
    },
    "travel": {
        "max_amount": 2000.00,
        "requires_receipt": True,
        "approval_threshold": 500.00,
        "time_limit_days": 15
    },
    "training": {
        "max_amount": 3000.00,
        "requires_receipt": True,
        "approval_threshold": 800.00, 
        "time_limit_days": 60
    },
    "equipment": {
        "max_amount": 1500.00,
        "requires_receipt": True,
        "approval_threshold": 300.00,
        "time_limit_days": 30
    },
    "miscellaneous": {
        "max_amount": 500.00,
        "requires_receipt": True,
        "approval_threshold": 100.00,
        "time_limit_days": 15
    }
}

# Mock employee database for validation
EMPLOYEE_DATABASE = {
    "E1001": {"name": "John Smith", "department": "Engineering", "active": True},
    "E1002": {"name": "Sarah Johnson", "department": "Marketing", "active": True},
    "E1003": {"name": "Michael Brown", "department": "Finance", "active": True},
    "E1004": {"name": "Emily Davis", "department": "Human Resources", "active": True},
    "E1005": {"name": "David Wilson", "department": "Operations", "active": False}
}

# Mock claim database
CLAIMS_DATABASE = {}

@function_tool(
    name_override="validate_employee", description_override="Validate if an employee exists and is active"
)
async def validate_employee(employee_id: str) -> dict:
    """
    Validates if an employee exists and is active in the database.
    
    Args:
        employee_id: The ID of the employee to validate.
        
    Returns:
        A dictionary with validation results including employee details if found.
    """
    if employee_id in EMPLOYEE_DATABASE:
        employee = EMPLOYEE_DATABASE[employee_id]
        return {
            "exists": True,
            "active": employee["active"],
            "name": employee["name"],
            "department": employee["department"]
        }
    return {
        "exists": False,
        "active": False
    }

@function_tool(
    name_override="get_claim_policy", description_override="Get claim policy details for a claim type"
)
async def get_claim_policy(claim_type: str) -> dict:
    """
    Gets the policy details for a specific claim type.
    
    Args:
        claim_type: The type of claim (medical, travel, etc.)
        
    Returns:
        A dictionary with policy details for the claim type.
    """
    claim_type = claim_type.lower()
    if claim_type in CLAIM_POLICIES:
        return CLAIM_POLICIES[claim_type]
    return {
        "error": "Claim type not found",
        "available_types": list(CLAIM_POLICIES.keys())
    }

@function_tool(
    name_override="register_claim", description_override="Register a new claim in the system"
)
async def register_claim(context: RunContextWrapper[HRClaimContext]) -> dict:
    """
    Registers a new claim in the system.
    
    Args:
        context: The context containing claim information.
        
    Returns:
        A dictionary with the registration result including the claim ID.
    """
    try:
        claim_id = f"CLM-{uuid.uuid4().hex[:8].upper()}"
        
        # Extract claim data from context
        claim_data = {
            "claim_id": claim_id,
            "employee_id": context.context.employee_id,
            "employee_name": context.context.employee_name,
            "claim_type": context.context.claim_type,
            "claim_amount": context.context.claim_amount,
            "claim_date": context.context.claim_date,
            "claim_description": context.context.claim_description,
            "submission_date": datetime.now().strftime("%Y-%m-%d"),
            "receipt_provided": context.context.receipt_provided,
            "status": "Submitted"
        }
        
        # Save to mock database
        CLAIMS_DATABASE[claim_id] = claim_data
        
        # Update context with claim ID
        context.context.claim_id = claim_id
        context.context.status = "Submitted"
        
        return {
            "success": True,
            "claim_id": claim_id,
            "status": "Submitted",
            "message": "Claim registered successfully."
        }
    except Exception as e:
        print(f"Error registering claim: {e}")
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to register claim."
        }

@function_tool(
    name_override="update_claim_status", description_override="Update the status of a claim"
)
async def update_claim_status(claim_id: str, status: str) -> dict:
    """
    Updates the status of a claim.
    
    Args:
        claim_id: The ID of the claim to update.
        status: The new status to set.
        
    Returns:
        A dictionary with the update result.
    """
    if claim_id in CLAIMS_DATABASE:
        CLAIMS_DATABASE[claim_id]["status"] = status
        return {
            "success": True,
            "claim_id": claim_id,
            "status": status,
            "message": f"Claim status updated to '{status}'."
        }
    return {
        "success": False,
        "error": "Claim not found",
        "message": "Failed to update claim status."
    }