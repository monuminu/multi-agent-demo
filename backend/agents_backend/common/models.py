from __future__ import annotations as _annotations
from pydantic import BaseModel, Field

# Card blocking use case models
class ClassificationResult(BaseModel):
    issue_category: str = Field(description="Category of the email")
    issue_subcategory: str = Field(description="Subcategory of the email")
    is_valid_card_unblocking_request: bool = Field(description="Whether the request is valid for unblocking the card")

class SearchResult(BaseModel):
    sop: str = Field(description="SOP For the query")
    business_rule_engine_results: str = Field(description="Details from Business Rule Engine")
    
class DecisionResult(BaseModel):
    decision: str = Field(description="Decision to keep the card blocked or unblock it")
    justification: str = Field(description="Justification for the decision")
    
class EmailDraft(BaseModel):
    subject: str = Field(description="Subject of the email")
    body: str = Field(description="Body of the email")

# HR claim use case models
class ClaimClassificationResult(BaseModel):
    claim_type: str = Field(description="Type of claim (medical, travel, etc.)")
    claim_category: str = Field(description="Category of the claim")
    is_valid_claim: bool = Field(description="Whether the request is a valid claim submission")

class ClaimValidationResult(BaseModel):
    is_valid: bool = Field(description="Whether the claim is valid and complete")
    missing_fields: list[str] = Field(description="List of missing required fields", default_factory=list)
    validation_notes: str = Field(description="Notes about the validation process")
    
class ClaimApprovalResult(BaseModel):
    is_approved: bool = Field(description="Whether the claim is approved")
    approval_status: str = Field(description="Status of the approval (approved, rejected, pending additional info)")
    justification: str = Field(description="Justification for the approval decision")
    
class ClaimResponseDraft(BaseModel):
    subject: str = Field(description="Subject of the response")
    body: str = Field(description="Body of the response")
    claim_id: str = Field(description="Generated claim ID", )
    status: str = Field(description="Status of the claim")