"""
Module for handling streaming events from agent responses.
This module provides classes for working with streaming responses from the agent system.
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Union

class StreamEventType(str, Enum):
    """Types of stream events that can be emitted by the agent system."""
    TEXT_DELTA = "text_delta"
    FUNCTION_CALL = "function_call"
    FUNCTION_CALL_DELTA = "function_call_delta"
    TOOL_CALL = "tool_call"
    TOOL_OUTPUT = "tool_output"
    COMPLETE = "complete"
    ERROR = "error"

class RawResponsesStreamEvent:
    """
    A class representing a raw stream event from agent responses.
    
    This class is used to wrap various types of streaming events from
    OpenAI's response objects into a standardized format for the frontend.
    """
    def __init__(
        self, 
        type: StreamEventType,
        agent: Optional[str] = None,
        content: Optional[str] = None,
        name: Optional[str] = None,
        arguments: Optional[Union[str, Dict[str, Any]]] = None,
        output: Optional[Union[str, Dict[str, Any]]] = None,
        source_agent: Optional[str] = None,
        target_agent: Optional[str] = None,
        error: Optional[str] = None
    ):
        self.type = type
        self.agent = agent
        self.content = content
        self.name = name
        self.arguments = arguments
        self.output = output
        self.source_agent = source_agent
        self.target_agent = target_agent
        self.error = error
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the event to a dictionary suitable for JSON serialization."""
        result = {"type": self.type}
        
        if self.agent:
            result["agent"] = self.agent
        if self.content:
            result["content"] = self.content
        if self.name:
            result["name"] = self.name
        if self.arguments:
            result["arguments"] = self.arguments
        if self.output:
            result["output"] = self.output
        if self.source_agent:
            result["source_agent"] = self.source_agent
        if self.target_agent:
            result["target_agent"] = self.target_agent
        if self.error:
            result["error"] = self.error
            
        return result