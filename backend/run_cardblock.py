from __future__ import annotations as _annotations

import asyncio
import json
import uuid
from typing import Dict, Any

from agents_backend import (
    Runner,
    ItemHelpers,
    MessageOutputItem,
    HandoffOutputItem,
    ToolCallItem,
    ToolCallOutputItem,
    TResponseInputItem,
    trace,
)

from agents_backend.common.contexts import CardBlockContext
from agents_backend.common.models import EmailDraft
from agents_backend.cardblock.triage_agent import triage_agent

async def process_email(email_content: str) -> EmailDraft:
    """
    Process an incoming email for card blocking scenarios.
    
    Args:
        email_content: The content of the email to process.
        
    Returns:
        An EmailDraft with the subject and body of the response.
    """
    input_items: list[TResponseInputItem] = []
    context = CardBlockContext()
    
    # Generate a conversation ID for tracing
    conversation_id = uuid.uuid4().hex[:16]
    
    with trace("Email processing", group_id=conversation_id):
        # Add the email as a user input
        input_items.append({"content": email_content, "role": "user"})
        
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
        
        # Extract the final response (expected to be an EmailDraft)
        final_message = result.new_items[-1]
        if isinstance(final_message, MessageOutputItem):
            response_text = ItemHelpers.text_message_output(final_message)
            try:
                # Parse the JSON response into an EmailDraft
                email_draft_dict = json.loads(response_text)
                return EmailDraft(**email_draft_dict)
            except json.JSONDecodeError:
                # If the response isn't valid JSON, create a generic response
                return EmailDraft(
                    subject="Re: Your Card Inquiry",
                    body=f"Thank you for contacting us. We'll investigate your request and get back to you soon.\n\nOur team's analysis:\n{response_text[:500]}..."
                )
        else:
            return EmailDraft(
                subject="Re: Your Card Inquiry", 
                body="Thank you for contacting us. Our team is reviewing your request."
            )

async def main():
    """
    Run a demo of the card blocking email system.
    """
    print("Card Blocking Email Processor Demo")
    print("==================================")
    print("Enter an email to process (type 'exit' to quit):")
    
    while True:
        print("\nEnter your email content (type 'exit' to quit, or press enter for a sample):")
        email_content = input()
        
        if email_content.lower() == 'exit':
            print("Exiting the demo. Goodbye!")
            break
        
        # Use a sample email if none provided
        if not email_content:
            email_content = """
Subject: Need help with my blocked EMI card
            
Dear Customer Service,

I'm writing because my EMI card (number ending in 6789) has been blocked. I'm not sure why this happened. 
I've been a customer for 3 years and have always made payments on time.
My customer ID is A3897.

Can you please help me unblock my card as soon as possible? I need to make an important purchase.

Thank you,
John Smith
            """
            print(f"Using sample email:\n{email_content}\n")
        
        # Process the email
        print("Processing email...")
        email_draft = await process_email(email_content)
        
        # Display the response
        print("\n==== RESPONSE EMAIL ====")
        print(f"Subject: {email_draft.subject}")
        print(f"\n{email_draft.body}")
        print("========================")

if __name__ == "__main__":
    asyncio.run(main())