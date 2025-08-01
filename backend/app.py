from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents_backend.stream_events import RawResponsesStreamEvent
from openai.types.responses import (
    ResponseFunctionCallArgumentsDeltaEvent,
    ResponseTextDeltaEvent,
)
import uuid
import json
import asyncio
from typing import List, Dict, Any, Optional
import traceback
# Import our agent systems
from agents_backend.airline.triage_agent import triage_agent as airline_triage_agent
from agents_backend.cardblock.triage_agent import triage_agent as cardblock_triage_agent
from agents_backend.hr.triage_agent import triage_agent as hr_triage_agent
from agents_backend.insurance.triage_agent import triage_agent as insurance_triage_agent
from agents import Runner
from agents_backend.common.contexts import AirlineAgentContext, CardBlockContext, HRClaimContext, InsuranceContext

class AgentRequest(BaseModel):
    content: str
    agent_id: str

class EmailRequest(BaseModel):
    email_content: str

class AgentListResponse(BaseModel):
    agents: List[Dict[str, Any]]

app = FastAPI()

# Configure CORS for frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Explicitly allow the React dev server origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

manager = ConnectionManager()

# Define available agents
AVAILABLE_AGENTS = [
    {
        "id": "airline-support",
        "title": "Airline Support",
        "description": "Helps with flight information and seat bookings",
        "type": "chat",
        "icon": "plane",
        "color": "blue",
        "agentRef": "airline_triage_agent"
    },
    {
        "id": "card-support",
        "title": "Card Support",
        "description": "Helps with card blocking and related issues",
        "type": "email",
        "icon": "credit-card",
        "color": "green",
        "agentRef": "cardblock_triage_agent"
    },
    {
        "id": "hr-support",
        "title": "HR Support",
        "description": "Process HR claims and requests",
        "type": "chat",
        "icon": "user-tie",
        "color": "purple",
        "agentRef": "hr_triage_agent"
    },
    {
        "id": "insurance-support",
        "title": "Insurance Support",
        "description": "Answers questions about insurance policies and coverage",
        "type": "chat",
        "icon": "headset",
        "color": "indigo",
        "agentRef": "insurance_triage_agent"
    }
]

@app.get("/api/agents")
async def get_agents():
    """Return list of available agents"""
    return {"agents": AVAILABLE_AGENTS}

@app.post("/api/submit-request")
async def submit_request(request: AgentRequest):
    """Generic endpoint to submit a request to any agent"""
    try:
        # Generate a transaction ID for the WebSocket connection
        return {"transaction_id": str(uuid.uuid4())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/submit-email")
async def submit_email(request: EmailRequest):
    """Legacy endpoint for email submissions (Card support agent)"""
    try:
        # Generate a transaction ID for the WebSocket connection
        return {"transaction_id": str(uuid.uuid4())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/api/ws/{transaction_id}")
async def websocket_endpoint(websocket: WebSocket, transaction_id: str):
    await manager.connect(websocket)
    try:
        # Get the request content from the client
        data = await websocket.receive_text()
        request_data = json.loads(data)
        
        # Determine which agent to use based on agent_id if provided
        agent_id = request_data.get("agent_id", None)
        content = request_data.get("content", request_data.get("email_content", ""))
        
        # Check if there's existing conversation history
        conversation_history = request_data.get("conversation_history", [])
        
        # Initialize input_items with conversation history or create a new one
        input_items = conversation_history if conversation_history else []
        
        # Add the current user message
        if "files" in request_data:
            # For HR support with images, structure the input differently
            files = request_data.get("files", [])
            image_inputs = []
            
            # Add each file as an image input
            for file in files:
                image_inputs.append({
                    "type": "input_image",
                    "image_url": file.get("url", ""),
                    "detail": "high"
                })
                
            # Add text content if present
            if content:
                image_inputs.append({
                    "type": "input_text",
                    "text": content
                })
                
            # Structure according to the required format
            input_items.append({
                "role": "user",
                "content": image_inputs
            })
        else:
            input_items.append({"role": "user", "content":[{"type": "input_text","text": content}]})
        
        # Select the appropriate agent and context based on agent_id
        if agent_id == "airline-support" or agent_id == "customer-support":
            starting_agent = airline_triage_agent
            context = AirlineAgentContext()
        elif agent_id == "hr-support":
            starting_agent = hr_triage_agent
            context = HRClaimContext()
        elif agent_id == "insurance-support":
            starting_agent = insurance_triage_agent
            context = InsuranceContext()
        else:  # Default to card support for email requests
            starting_agent = cardblock_triage_agent
            context = CardBlockContext()
        
        result = await Runner.run(starting_agent, input_items, context=context)
        
        # Process and send the results back to the client
        for new_item in result.new_items:
            event_data = {}
            if hasattr(new_item, "agent"):
                agent_name = new_item.agent.name
                if hasattr(new_item, "content") and new_item.content:
                    # Message output event
                    event_data = {
                        "type": "text_delta",
                        "agent": agent_name,
                        "content": str(new_item.content)
                    }
                elif hasattr(new_item, "source_agent") and hasattr(new_item, "target_agent"):
                    # Handoff event
                    event_data = {
                        "type": "handoff",
                        "source_agent": new_item.source_agent.name,
                        "target_agent": new_item.target_agent.name
                    }
                elif new_item.type == "tool_call_item":
                    event_data = {
                        "type": "tool_called",
                        "agent": agent_name,
                        "name": new_item.raw_item.name,
                        "arguments": str(new_item.raw_item.arguments),
                        "call_id": new_item.raw_item.call_id
                    }
                elif hasattr(new_item, "output"):
                    event_data = {
                        "type": "tool_output",
                        "agent": agent_name,
                        "output": str(new_item.output),
                        "call_id": new_item.raw_item.get("call_id", None)
                    }
            
            if event_data:
                await websocket.send_json(event_data)
        
        # Send the final response
        conversation_items = result.to_input_list()
        
        if agent_id == "hr-support" and isinstance(result.final_output, str):
            # HR support with conversational responses
            await websocket.send_json({
                "type": "text_delta",
                "agent": result.last_agent.name,
                "content": result.final_output
            })
        elif isinstance(result.final_output, str):
            # If the final output is a string, send it as a text delta
            await websocket.send_json({
                "type": "text_delta",
                "agent": result.last_agent.name,
                "content": result.final_output
            })
        else:
            # For structured outputs like EmailDraft from card support
            await websocket.send_json({
                "type": "complete",
                "final_agent": result.last_agent.name,
                "final_output": result.final_output.model_dump(mode="json")
            })
            
        # Send the updated conversation history to the client
        await websocket.send_json({
            "type": "conversation_history",
            "history": conversation_items
        })
        
        await websocket.close()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        traceback.print_exc()
        await websocket.send_json({"error": str(e)})
        manager.disconnect(websocket)