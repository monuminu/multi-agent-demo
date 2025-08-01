from __future__ import annotations as _annotations

import asyncio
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

from agents_backend.common.contexts import AirlineAgentContext
from agents_backend.airline.triage_agent import triage_agent

async def main():
    current_agent = triage_agent
    input_items: list[TResponseInputItem] = []
    context = AirlineAgentContext()

    # Normally, each input from the user would be an API request to your app, and you can wrap the request in a trace()
    # Here, we'll just use a random UUID for the conversation ID
    conversation_id = uuid.uuid4().hex[:16]

    print("Contoso Airlines Virtual Assistant")
    print("=================================")
    print("Type 'exit' to end the conversation")
    
    while True:
        user_input = input("\nEnter your message: ")
        if user_input.lower() == 'exit':
            print("Thank you for using Contoso Airlines Virtual Assistant. Goodbye!")
            break
            
        with trace("Customer service", group_id=conversation_id):
            input_items.append({"content": user_input, "role": "user"})
            result = await Runner.run(current_agent, input_items, context=context)

            for new_item in result.new_items:
                agent_name = new_item.agent.name
                if isinstance(new_item, MessageOutputItem):
                    print(f"\n{agent_name}: {ItemHelpers.text_message_output(new_item)}")
                elif isinstance(new_item, HandoffOutputItem):
                    print(f"\n[System: Handed off from {new_item.source_agent.name} to {new_item.target_agent.name}]")
                elif isinstance(new_item, ToolCallItem):
                    print(f"\n[System: {agent_name} is calling a tool...]")
                elif isinstance(new_item, ToolCallOutputItem):
                    print(f"\n[System: Tool result: {new_item.output}]")
                else:
                    print(f"\n[System: Skipping item: {new_item.__class__.__name__}]")
                    
            input_items = result.to_input_list()
            current_agent = result.last_agent


if __name__ == "__main__":
    asyncio.run(main())