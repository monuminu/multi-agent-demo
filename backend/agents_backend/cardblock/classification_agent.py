from __future__ import annotations as _annotations
from agents import Agent
from ..common.contexts import CardBlockContext
from ..common.config import model, model_settings

# Categories for classification
CATEGORY_CHOICES = {  
  "categories": [  
    {  
      "name": "EMI Card Issues",  
      "subcategories": [  
        "Unable to View EMI Card",  
        "Unblock EMI Card",  
        "Activation for Online Shopping"  
      ]  
    },  
    {  
      "name": "Loan-Related Issues",  
      "subcategories": [  
        "EMI Payment Not Reflected",  
        "Bounce Charges/Overdue Charges",  
        "Loan Application Status",  
        "Loan Cancellation Requests",  
        "Loan Disbursement Delays",  
        "Loan Foreclosure Refund"  
      ]  
    },  
    {  
      "name": "Refund Requests",  
      "subcategories": [  
        "Excess EMI Deduction Refund",  
        "Overcharged EMI Refund",  
        "EMI Card Fee Refund"  
      ]  
    },  
    {  
      "name": "Account Updates",  
      "subcategories": [  
        "Mobile Number Update",  
        "Email ID Update",  
        "Address Update (Residential/Communication)",  
        "KYC Update",  
        "Name Correction",  
        "Date of Birth Update",  
        "PAN Card Update"  
      ]  
    },  
    {  
      "name": "Service Complaints",  
      "subcategories": [  
        "ECS Issues (Failed Auto-Debit)",  
        "Miscommunication Regarding Loan Terms",  
        "Delay in Resolution",  
        "Unprofessional Customer Service"  
      ]  
    },  
    {  
      "name": "Loan Offers",  
      "subcategories": [  
        "Pre-Approved Loan Queries",  
        "Loan Eligibility Questions",  
        "Interest Rate and Tenure Concerns"  
      ]  
    },  
    {  
      "name": "Account and Card Closures",  
      "subcategories": [  
        "EMI Card Deactivation",  
        "Removal of Bank Details and Mandates",  
        "Auto-Pay Cancellation Requests"  
      ]  
    },  
    {  
      "name": "Flexi Loan Queries",  
      "subcategories": [  
        "Interest Rate Details",  
        "Tenure Extension",  
        "Repayment Instructions"  
      ]  
    },  
    {  
      "name": "Document Requests",  
      "subcategories": [  
        "Loan Agreement Copy",  
        "NOC (No Objection Certificate)",  
        "Account Statements (Loan/Deposit)"  
      ]  
    }
  ]  
}

# Classification Agent
classification_agent = Agent[CardBlockContext](
    name="Classification Agent",
    model=model,
    handoff_description="An agent that analyzes and categorizes card block issues into specific categories for further processing.",
    instructions=f"""Analyze incoming emails to classify card block issues into category and subcategory.:
    Here are the categories:
    {CATEGORY_CHOICES}
    Once you get the classified category transfer back to triage agent and respond in json format""",
    model_settings=model_settings,
)