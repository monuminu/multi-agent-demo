from __future__ import annotations as _annotations

import asyncio
import json
import uuid
from typing import Dict, Any

from agents import (
    Runner,
    ItemHelpers,
    MessageOutputItem,
    HandoffOutputItem,
    ToolCallItem,
    ToolCallOutputItem,
    TResponseInputItem,
    trace,
)

from agents_backend.common.contexts import HRClaimContext
from agents_backend.common.models import ClaimResponseDraft
from agents_backend.hr.triage_agent import triage_agent

async def process_claim(claim_content: str) -> ClaimResponseDraft:
    """
    Process an incoming HR claim submission.
    
    Args:
        claim_content: The content of the claim submission to process.
        
    Returns:
        A ClaimResponseDraft with the response to the employee.
    """
    input_items: list[TResponseInputItem] = []
    context = HRClaimContext()
    
    # Generate a conversation ID for tracing
    conversation_id = uuid.uuid4().hex[:16]
    
    with trace("HR claim processing", group_id=conversation_id):
        # Add the claim as a user input
        input_items.append({"content": claim_content, "role": "user"})
        
        # Run the agent system
        result = await Runner.run(triage_agent, input_items, context=context)
        
        # For debugging: Print the agent flow
        for new_item in result.new_items:
            agent_name = new_item.agent.name
            if isinstance(new_item, MessageOutputItem):
                message = ItemHelpers.text_message_output(new_item)
                print(f"[DEBUG] {agent_name}: {message[:100]}...")
            elif isinstance(new_item, HandoffOutputItem):
                print(f"[DEBUG] Handed off from {new_item.source_agent.name} to {new_item.target_agent.name}")
            elif isinstance(new_item, ToolCallItem):
                print(f"[DEBUG] {agent_name} is calling a tool...")
            elif isinstance(new_item, ToolCallOutputItem):
                print(f"[DEBUG] Tool result received")
        
        # Extract the final response (expected to be a ClaimResponseDraft)
        final_message = result.new_items[-1]
        if isinstance(final_message, MessageOutputItem):
            response_text = ItemHelpers.text_message_output(final_message)
            try:
                # Parse the JSON response into a ClaimResponseDraft
                claim_response_dict = json.loads(response_text)
                return ClaimResponseDraft(**claim_response_dict)
            except json.JSONDecodeError:
                # If the response isn't valid JSON, create a generic response
                return ClaimResponseDraft(
                    subject="Re: Your Claim Submission",
                    body=f"Thank you for submitting your claim. We'll process it and get back to you soon.\n\nOur team's analysis:\n{response_text[:500]}...",
                    claim_id="",
                    status="Processing"
                )
        else:
            return ClaimResponseDraft(
                subject="Re: Your Claim Submission", 
                body="Thank you for submitting your claim. Our team is reviewing your request.",
                claim_id="",
                status="Processing"
            )

async def main():
    """
    Run a demo of the HR claim submission system.
    """
    print("HR Claim Submission Processor Demo")
    print("==================================")
    print("Enter a claim to process (type 'exit' to quit):")
    
    while True:
        print("\nEnter your claim content (type 'exit' to quit, or press enter for a sample):")
        claim_content = input()
        
        if claim_content.lower() == 'exit':
            print("Exiting the demo. Goodbye!")
            break
        
        # Use a sample claim if none provided
        if not claim_content:
            claim_content = """
Subject: Medical Expense Reimbursement Request
            
Dear HR Department,

I would like to submit a claim for medical expenses I incurred last week. I visited a doctor for a routine check-up and also had some diagnostic tests done.

Here are the details:
- Employee ID: E1001
- Claim amount: $450
- Date of expense: 2025-04-10
- Claim type: Medical
- Subcategory: Doctor Consultation and Diagnostic Tests

I have the receipts available and can provide them upon request.

Thank you for processing my claim.

Regards,
John Smith
            """
            print(f"Using sample claim:\n{claim_content}\n")
        
        # Process the claim
        print("Processing claim submission...")
        claim_response = await process_claim(claim_content)
        
        # Display the response
        print("\n==== RESPONSE ====")
        print(f"Subject: {claim_response.subject}")
        if claim_response.claim_id:
            print(f"Claim ID: {claim_response.claim_id}")
        print(f"Status: {claim_response.status}")
        print(f"\n{claim_response.body}")
        print("========================")

if __name__ == "__main__":
    asyncio.run(main())