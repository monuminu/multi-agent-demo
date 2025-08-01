from __future__ import annotations as _annotations
from pydantic import BaseModel, Field

# Card blocking use case context
class CardBlockContext(BaseModel):
    card_number: str | None = None
    customer_name: str | None = None
    customer_id: str | None = None
    block_reason: str | None = None
    category: str | None = None
    can_unblock: bool | None = None

# Airline use case context
class AirlineAgentContext(BaseModel):
    passenger_name: str | None = None
    confirmation_number: str | None = None
    seat_number: str | None = None
    flight_number: str | None = None

# HR Claim context
class HRClaimContext(BaseModel):
    employee_id: str | None = None
    employee_name: str | None = None
    claim_type: str | None = None
    claim_amount: float | None = None
    claim_date: str | None = None
    claim_description: str | None = None
    submission_date: str | None = None
    receipt_provided: bool | None = None
    status: str | None = None
    claim_id: str | None = None

# Insurance policy context
class InsuranceContext(BaseModel):
    customer_name: str | None = None
    policy_number: str | None = None
    policy_type: str | None = None
    query_category: str | None = None