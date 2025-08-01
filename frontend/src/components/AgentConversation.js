import React, { useEffect, useRef } from 'react';
import AgentMessage from './AgentMessage';

const AgentConversation = ({ events, isProcessing }) => {
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when new messages appear
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [events]);
  
  // Process events for display
  const processedEvents = events.filter(event => {
    // Filter out events without content or empty content
    if (event.type === 'text_delta' && (!event.content || event.content.trim() === '')) {
      return false;
    }
    return true;
  });

  return (
    <div className="agent-conversation overflow-y-auto mt-4 p-4 bg-gray-50 rounded-lg shadow-inner max-h-[80vh] min-h-[500px]" style={{ backgroundColor: 'var(--bg-secondary)' }}>
      {processedEvents.length === 0 && !isProcessing ? (
        <div className="empty-state text-center py-16" style={{ color: 'var(--text-secondary)' }}>
          <div className="flex flex-col items-center">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12 mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" style={{ color: 'var(--text-secondary)' }}>
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
            </svg>
            <p>Submit your message to start the conversation</p>
          </div>
        </div>
      ) : (
        <div className="messages space-y-4">
          {processedEvents.map((event, index) => (
            <AgentMessage 
              key={index} 
              event={event} 
              isProcessing={isProcessing && index === processedEvents.length - 1 && event.agent !== 'User'} 
            />
          ))}
          
          {/* Show loading message when processing and no events yet or last event is from user */}
          {isProcessing && (processedEvents.length === 0 || 
                           (processedEvents.length > 0 && processedEvents[processedEvents.length - 1].agent === 'User')) && (
            <AgentMessage 
              event={{agent: 'Agent'}} 
              isProcessing={true} 
            />
          )}
          
          <div ref={messagesEndRef} />
        </div>
      )}
    </div>
  );
};

export default AgentConversation;