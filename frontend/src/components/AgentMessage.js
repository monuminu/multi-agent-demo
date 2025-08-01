import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import './AgentMessage.css';

const AgentMessage = ({ event, isProcessing }) => {
  // Add state for managing collapse/expand functionality
  const [isToolOutputExpanded, setIsToolOutputExpanded] = useState(false);
  
  // Toggle function for tool output expansion
  const toggleToolOutput = () => {
    setIsToolOutputExpanded(!isToolOutputExpanded);
  };

  // Helper function to process text content before rendering with ReactMarkdown
  const processContent = (content) => {
    if (typeof content !== 'string') {
      return typeof content === 'object' ? JSON.stringify(content) : String(content);
    }
    return content;
  };

  // Handle final output event
  if (event.final_output) {
    // Check if final_output is an object with subject and body
    if (typeof event.final_output === 'object' && event.final_output.subject && event.final_output.body) {
      // Get agent type from context if available
      const agentType = event.agentType || 
                       (event.context && event.context.agent_type) || 
                       (event.agent_id && event.agent_id.includes('chat') ? 'chat' : 'email');
      
      // Use chat interface for chat-type agents
      if (agentType === 'chat' || (event.agent && event.agent.toLowerCase().includes('triage'))) {
        // Format agent responses as conversational messages for chat interface
        return (
          <div className="message-content">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{processContent(event.final_output.body)}</ReactMarkdown>
          </div>
        );
      } else {
        // Email format for agents using email interface
        return (
          <div className="final-output-card email-draft">
            <div className="final-output-header">
              <span className="checkmark-icon">✓</span>
              <h3>Email Draft</h3>
            </div>
            <div className="email-container">
              <div className="email-header">
                <div className="email-subject">
                  <span className="subject-label">Subject:</span> {event.final_output.subject}
                </div>
              </div>
              <div className="email-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]} unwrapDisallowed={true}>{processContent(event.final_output.body)}</ReactMarkdown>
              </div>
            </div>
          </div>
        );
      }
    } else {
      // Handle different types of final_output correctly
      const finalOutputContent = processContent(event.final_output);
          
      return (
        <div className="message-content">
          <ReactMarkdown remarkPlugins={[remarkGfm]} unwrapDisallowed={true}>{finalOutputContent}</ReactMarkdown>
        </div>
      );
    }
  }

  // Processing indicator to show when the agent is working
  if (isProcessing && !event.type) {
    return (
      <div className="agent-message processing-message">
        <div className="message-icon">
          <span className="agent-avatar">{event.agent?.charAt(0).toUpperCase() || 'A'}</span>
        </div>
        <div className="message-content">
          <div className="agent-name">
            {event.agent || 'Agent'}
            <span className="typing-indicator">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
            </span>
          </div>
          <div className="loading-message">
            <div className="loader-container">
              <div className="loader"></div>
              <p>Processing your request...</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Handle different event types
  let messageContent = null;

  // Text delta events
  if (event.type === 'text_delta') {
    messageContent = (
      <div className="message-content">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{processContent(event.content)}</ReactMarkdown>
      </div>
    );
  }
  // Handoff events
  else if (event.type === 'handoff') {
    messageContent = (
      <div className="message-handoff">
        <p>
          <span className="font-semibold">{event.source_agent}</span> is transferring to <span className="font-semibold">{event.target_agent}</span>
        </p>
      </div>
    );
  }
  // Tool call events
  else if (event.type === 'tool_called') {
    messageContent = (
      <div className="message-tool-call">
        <p>
          <span className="font-semibold">Using tool:</span> {event.name} <br />
          <span className="font-semibold">Arguments:</span> {event.arguments}
        </p>
      </div>
    );
  }
  // Tool output events
  else if (event.type === 'tool_output') {
    messageContent = (
      <div className="message-tool-output">
        <p>
          <span className="font-semibold">Tool output:</span> <br />
          <button onClick={toggleToolOutput} className="toggle-button">
            {isToolOutputExpanded ? 'Collapse' : 'Expand'}
          </button>
        </p>
        {isToolOutputExpanded && (
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{processContent(event.output)}</ReactMarkdown>
        )}
      </div>
    );
  }
  // Image events
  else if (event.type === 'image') {
    messageContent = (
      <div className="message-image">
        <img 
          src={event.content} 
          alt={event.name || "Uploaded image"} 
          className="uploaded-image rounded-lg max-w-full max-h-72 my-2"
        />
        {event.name && <p className="text-xs text-gray-500 mt-1">{event.name}</p>}
      </div>
    );
  }
  // Default case
  else {
    messageContent = (
      <div className="message-unknown">
        <p>Unsupported event type: {event.type}</p>
      </div>
    );
  }

  // Determine message class based on agent
  const isUser = event.agent === 'User';
  const messageClass = isUser ? 'message-user' : 'message-agent';

  return (
    <div className={`agent-message ${messageClass} ${event.type ? event.type : ''}`}>
      <div className="message-icon">
        {isUser ? (
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        ) : (
          <span className="agent-avatar">{event.agent?.charAt(0).toUpperCase() || 'A'}</span>
        )}
      </div>
      <div className="message-container">
        <div className="agent-name">
          {event.agent || 'Agent'}
          {isProcessing && event.agent !== 'User' && (
            <span className="typing-indicator">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
            </span>
          )}
        </div>
        {messageContent}
      </div>
    </div>
  );
};

export default AgentMessage;