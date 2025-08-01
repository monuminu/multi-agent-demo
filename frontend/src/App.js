import React, { useState, useRef, useEffect } from 'react';
import EmailForm from './components/EmailForm';
import AgentConversation from './components/AgentConversation';
import ThemeToggle from './components/ThemeToggle/ThemeToggle';
import { ThemeProvider } from './contexts/ThemeContext';
import './App.css';

function App() {
  const [transactionId, setTransactionId] = useState(null);
  const [events, setEvents] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState(null);
  const [currentAgent, setCurrentAgent] = useState(null);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [availableAgents, setAvailableAgents] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [chatMessage, setChatMessage] = useState('');
  const [conversationHistory, setConversationHistory] = useState([]);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const fileInputRef = useRef(null);
  const socketRef = useRef(null);
  const dropAreaRef = useRef(null);

  // Fetch available agents on component mount
  useEffect(() => {
    fetchAgents();
  }, []);

  // Clean up WebSocket connection when component unmounts
  useEffect(() => {
    return () => {
      if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
        socketRef.current.close();
      }
    };
  }, []);

  // Setup drag and drop event handlers
  useEffect(() => {
    if (dropAreaRef.current && selectedAgent?.type === 'chat') {
      const dropArea = dropAreaRef.current;
      
      const preventDefaults = (e) => {
        e.preventDefault();
        e.stopPropagation();
      };
      
      const highlight = () => {
        dropArea.classList.add('drop-area-highlight');
      };
      
      const unhighlight = () => {
        dropArea.classList.remove('drop-area-highlight');
      };
      
      const handleDrop = (e) => {
        preventDefaults(e);
        unhighlight();
        
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
      };
      
      // Add event listeners
      ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
      });
      
      ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, highlight, false);
      });
      
      ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, unhighlight, false);
      });
      
      dropArea.addEventListener('drop', handleDrop, false);
      
      // Cleanup
      return () => {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
          dropArea.removeEventListener(eventName, preventDefaults, false);
        });
        
        ['dragenter', 'dragover'].forEach(eventName => {
          dropArea.removeEventListener(eventName, highlight, false);
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
          dropArea.removeEventListener(eventName, unhighlight, false);
        });
        
        dropArea.removeEventListener('drop', handleDrop, false);
      };
    }
  }, [selectedAgent]);

  const fetchAgents = async () => {
    try {
      // Use consistent API base URL across the application
      const apiBaseUrl = window.ENV_CONFIG?.REACT_APP_API_BASE_URL || 'http://localhost:8080';
      
      // Attempt to fetch from API
      let response;
      try {
        response = await fetch(`${apiBaseUrl}/api/agents`);
      } catch (e) {
        console.warn('Failed to fetch agents from API:', e);
        // Fallback to hardcoded agents
        setAvailableAgents([
          {
            "id": "airline-support",
            "title": "Airline Support",
            "description": "Helps with flight information and seat bookings",
            "type": "chat",
            "icon": "plane",
            "color": "blue"
          },
          {
            "id": "card-support",
            "title": "Card Support",
            "description": "Helps with card blocking and related issues",
            "type": "email",
            "icon": "credit-card",
            "color": "green"
          },
          {
            "id": "hr-support",
            "title": "HR Support",
            "description": "Process HR claims and requests",
            "type": "chat",
            "icon": "user-tie", 
            "color": "purple"
          },
          {
            "id": "insurance-support",
            "title": "Insurance Support",
            "description": "Answers questions about insurance policies and coverage",
            "type": "chat",
            "icon": "headset",
            "color": "indigo"
          }
        ]);
        return;
      }
      
      if (!response.ok) {
        throw new Error('Failed to fetch agents');
      }
      
      const data = await response.json();
      setAvailableAgents(data.agents || []);
    } catch (err) {
      console.error('Error fetching agents:', err);
      setError('Failed to load agents. Please try again later.');
    }
  };

  const handleAgentSelect = (agent) => {
    setSelectedAgent(agent);
    setEvents([]);
    setError(null);
    setCurrentAgent(null);
    setTransactionId(null);
    setChatMessage('');
    setConversationHistory([]);
    setUploadedFiles([]);
  };

  const handleCloseAgent = () => {
    setSelectedAgent(null);
    setEvents([]);
    setError(null);
    setCurrentAgent(null);
    setConversationHistory([]);
    setUploadedFiles([]);
  };

  const connectWebsocket = async (id, payload) => {
    // Use localhost for local development
    const wsBaseUrl = window.ENV_CONFIG?.REACT_APP_WS_BASE_URL || 'ws://localhost:8080';
    
    socketRef.current = new WebSocket(`${wsBaseUrl}/api/ws/${id}`);
    
    socketRef.current.onopen = () => {
      socketRef.current.send(JSON.stringify(payload));
    };
    
    socketRef.current.onmessage = (event) => {
      try {
        const eventData = JSON.parse(event.data);
        
        if (eventData.error) {
          setError(eventData.error);
          setIsProcessing(false);
          return;
        }
        
        // Update agent name if present
        if (eventData.agent) {
          setCurrentAgent(eventData.agent);
        }
        
        // Set isProcessing to false when the final output is received
        if (eventData.type === 'complete') {
          setIsProcessing(false);
        }
        
        // Store conversation history when it's received from the backend
        if (eventData.type === 'conversation_history') {
          setConversationHistory(eventData.history || []);
        } else {
          setEvents(prev => [...prev, eventData]);
        }
      } catch (err) {
        console.error('Error parsing websocket message:', err);
        setError('Error processing response');
        setIsProcessing(false);
      }
    };
    
    socketRef.current.onclose = () => {
      setIsProcessing(false);
    };
    
    socketRef.current.onerror = (err) => {
      console.error('WebSocket error:', err);
      setError('WebSocket connection failed. Please try again.');
      setIsProcessing(false);
    };
  };

  const handleFiles = (fileList) => {
    // Convert FileList to Array
    const filesArray = Array.from(fileList);
    
    // Filter for image files only
    const imageFiles = filesArray.filter(file => file.type.startsWith('image/'));
    
    // Convert to base64 and create URLs
    const filePromises = imageFiles.map(file => {
      return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = (e) => {
          resolve({
            name: file.name,
            type: file.type,
            size: file.size,
            url: e.target.result
          });
        };
        reader.readAsDataURL(file);
      });
    });
    
    // Set uploaded files state once all files are processed
    Promise.all(filePromises).then(fileData => {
      setUploadedFiles(prev => [...prev, ...fileData]);
    });
  };

  const handleFileSelect = (e) => {
    if (e.target.files.length > 0) {
      handleFiles(e.target.files);
    }
  };

  const triggerFileSelect = () => {
    fileInputRef.current.click();
  };

  const removeFile = (index) => {
    setUploadedFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleSubmitEmail = async (email) => {
    if (!selectedAgent) return;
    
    try {
      // Close existing socket if open
      if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
        socketRef.current.close();
      }
      
      // Use localhost for local development
      const apiBaseUrl = window.ENV_CONFIG?.REACT_APP_API_BASE_URL || 'http://localhost:8080';
      
      setIsProcessing(true);
      setEvents([]);
      setError(null);
      setCurrentAgent(null);
      
      // Get transaction ID
      const response = await fetch(`${apiBaseUrl}/api/submit-email`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          email_content: email,
          conversation_history: conversationHistory 
        }),
      });
      
      if (!response.ok) {
        throw new Error(`Failed to submit request to ${selectedAgent.title}`);
      }
      
      const data = await response.json();
      const id = data.transaction_id;
      setTransactionId(id);
      
      // Connect to websocket with payload
      const payload = { 
        agent_id: selectedAgent.id, 
        email_content: email,
        conversation_history: conversationHistory,
        files: uploadedFiles.length > 0 ? uploadedFiles : undefined
      };
      await connectWebsocket(id, payload);
      
      // Clear uploaded files after submission
      setUploadedFiles([]);
    } catch (err) {
      console.error('Error:', err);
      setError(err.message);
      setIsProcessing(false);
    }
  };

  const handleSubmitChat = async (e) => {
    e.preventDefault();
    if (!selectedAgent || (!chatMessage.trim() && uploadedFiles.length === 0) || isProcessing) return;
    
    try {
      // Close existing socket if open
      if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
        socketRef.current.close();
      }
      
      // Use localhost for local development
      const apiBaseUrl = window.ENV_CONFIG?.REACT_APP_API_BASE_URL || 'http://localhost:8080';
      
      setIsProcessing(true);
      // Keep existing events instead of clearing them
      // setEvents([]);
      setError(null);
      setCurrentAgent(null);
      
      // Record user message in events - append to existing events instead of resetting
      if (chatMessage.trim()) {
        setEvents(prev => [...prev, {
          type: 'text_delta',
          agent: 'User',
          content: chatMessage
        }]);
      }
      
      // If there are uploaded files, show them in the chat
      if (uploadedFiles.length > 0) {
        uploadedFiles.forEach(file => {
          setEvents(prev => [...prev, {
            type: 'image',
            agent: 'User',
            content: file.url,
            name: file.name
          }]);
        });
      }
      
      // Get transaction ID
      const response = await fetch(`${apiBaseUrl}/api/submit-request`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          content: chatMessage,
          agent_id: selectedAgent.id,
          conversation_history: conversationHistory,
          files: uploadedFiles.length > 0 ? uploadedFiles : undefined
        }),
      });
      
      if (!response.ok) {
        throw new Error(`Failed to submit request to ${selectedAgent.title}`);
      }
      
      const data = await response.json();
      const id = data.transaction_id;
      setTransactionId(id);
      
      // Connect to websocket with payload
      const payload = { 
        agent_id: selectedAgent.id, 
        content: chatMessage,
        conversation_history: conversationHistory,
        files: uploadedFiles.length > 0 ? uploadedFiles : undefined
      };
      await connectWebsocket(id, payload);
      
      // Clear chat message and uploaded files
      setChatMessage('');
      setUploadedFiles([]);
    } catch (err) {
      console.error('Error:', err);
      setError(err.message);
      setIsProcessing(false);
    }
  };

  // Filter agents based on search term
  const filteredAgents = availableAgents.filter(agent => 
    agent.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    agent.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <ThemeProvider>
      <div className="App bg-gray-50 min-h-screen">
        <header className="bg-white shadow-sm p-4 mb-6 relative">
          <div className="container mx-auto">
            <div className="flex justify-between items-center">
              <div>
                <h1 className="text-3xl font-bold text-indigo-700">Multi-Agent Playground</h1>
                <p className="text-gray-600">Explore airline, card support and HR agent systems</p>
              </div>
              <div className="theme-toggle-container">
                <ThemeToggle />
              </div>
            </div>
          </div>
        </header>
        
        <main className="container mx-auto px-4 pb-8">
          <div className="flex flex-col lg:flex-row gap-8">
            {/* Agent List */}
            <div className="w-full lg:w-1/4 bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-semibold mb-4 text-gray-800">Available Agents</h2>
              <div className="space-y-4">
                {/* Search Box */}
                <div className="relative">
                  <input 
                    type="text" 
                    placeholder="Search agents..." 
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 search-input"
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                  />
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 absolute right-3 top-3 text-gray-400 search-icon" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                </div>

                {/* Agent Categories */}
                <div className="flex space-x-2 mb-4 overflow-x-auto pb-2">
                  <button className="px-3 py-1 bg-indigo-100 text-indigo-700 rounded-full text-sm whitespace-nowrap">All</button>
                  <button className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm whitespace-nowrap">Chat</button>
                  <button className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm whitespace-nowrap">Email</button>
                </div>

                {/* Agents Grid */}
                <div className="grid grid-cols-1 gap-4">
                  {filteredAgents.map((agent) => (
                    <div 
                      key={agent.id}
                      className={`agent-card bg-white border border-gray-200 rounded-lg p-4 cursor-pointer transition-all duration-300 hover:shadow-lg hover:-translate-y-1 ${selectedAgent?.id === agent.id ? 'ring-2 ring-indigo-500' : ''}`}
                      onClick={() => handleAgentSelect(agent)}
                    >
                      <div className="flex items-start">
                        <div className={`bg-${agent.color}-100 p-3 rounded-lg mr-4`}>
                          {agent.icon === 'plane' && (
                            <svg xmlns="http://www.w3.org/2000/svg" className={`h-6 w-6 text-${agent.color}-600`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                            </svg>
                          )}
                          {agent.icon === 'credit-card' && (
                            <svg xmlns="http://www.w3.org/2000/svg" className={`h-6 w-6 text-${agent.color}-600`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
                            </svg>
                          )}
                          {agent.icon === 'user-tie' && (
                            <svg xmlns="http://www.w3.org/2000/svg" className={`h-6 w-6 text-${agent.color}-600`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                            </svg>
                          )}
                          {agent.icon === 'headset' && (
                            <svg xmlns="http://www.w3.org/2000/svg" className={`h-6 w-6 text-${agent.color}-600`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 17V7m0 10a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2h2a2 2 0 012 2m0 10a2 2 0 002 2h2a2 2 0 002-2M9 7a2 2 0 012-2h2a2 2 0 012 2m0 10V7m0 10a2 2 0 002 2h2a2 2 0 002-2V7a2 2 0 00-2-2h-2a2 2 0 00-2 2" />
                            </svg>
                          )}
                        </div>
                        <div>
                          <h3 className="font-semibold text-gray-800">{agent.title}</h3>
                          <p className="text-sm text-gray-500 mt-1">{agent.description}</p>
                          <div className="mt-2">
                            <span className={`inline-block px-2 py-1 text-xs rounded-full ${
                              agent.type === 'chat' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'
                            }`}>
                              {agent.type === 'chat' ? 'Chat Interface' : 'Email Interface'}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}

                  {filteredAgents.length === 0 && (
                    <div className="text-center py-8 text-gray-500">
                      No agents found matching your search.
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Agent Interaction Section */}
            {selectedAgent ? (
              <div className="w-full lg:w-3/4 bg-white rounded-lg shadow-md p-6">
                <div className="flex justify-between items-center mb-6">
                  <div>
                    <h2 className="text-xl font-semibold text-gray-800">{selectedAgent.title}</h2>
                    <p className="text-sm text-gray-500">{selectedAgent.description}</p>
                  </div>
                  <button 
                    onClick={handleCloseAgent}
                    className="text-gray-500 hover:text-gray-700"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>

                {/* Email Interface */}
                {selectedAgent.type === 'email' && (
                  <div>
                    {/* File Drop Area for agents that support file uploads */}
                    {selectedAgent.type === 'email' && selectedAgent.id !== 'card-support' && (
                      <div className="mb-6">
                        <div 
                          ref={dropAreaRef}
                          className="drop-area border-2 border-dashed border-indigo-300 rounded-lg p-6 text-center cursor-pointer hover:bg-indigo-50 transition-colors"
                          onClick={triggerFileSelect}
                        >
                          <svg xmlns="http://www.w3.org/2000/svg" className="h-12 w-12 mx-auto text-indigo-400 mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                          </svg>
                          <p className="mb-1 text-indigo-600 font-medium">Drop images here or click to upload</p>
                          <p className="text-xs text-gray-500">Support for HR documents, receipts, or other claim evidence</p>
                          <input 
                            ref={fileInputRef}
                            type="file" 
                            multiple 
                            accept="image/*" 
                            className="hidden" 
                            onChange={handleFileSelect}
                          />
                        </div>
                        
                        {/* Image Preview */}
                        {uploadedFiles.length > 0 && (
                          <div className="mt-4">
                            <h3 className="text-sm font-medium text-gray-700 mb-2">Uploaded Images ({uploadedFiles.length})</h3>
                            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
                              {uploadedFiles.map((file, index) => (
                                <div key={index} className="relative group">
                                  <img 
                                    src={file.url} 
                                    alt={file.name} 
                                    className="h-24 w-full object-cover rounded-lg border border-gray-200"
                                  />
                                  <button
                                    className="absolute top-1 right-1 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
                                    onClick={(e) => {
                                      e.stopPropagation();
                                      removeFile(index);
                                    }}
                                  >
                                    ×
                                  </button>
                                  <p className="text-xs text-gray-500 truncate mt-1">{file.name}</p>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                
                    <EmailForm onSubmit={handleSubmitEmail} disabled={isProcessing} />
                    
                    {error && <div className="error mt-4 p-3 bg-red-100 text-red-700 rounded-lg">{error}</div>}
                    
                    {currentAgent && (
                      <div className="current-agent mt-4 mb-4 p-4 border border-gray-200 rounded-lg bg-gray-50">
                        <div className="flex items-center">
                          <div className="agent-avatar w-10 h-10 rounded-full bg-indigo-600 text-white flex items-center justify-center text-xl font-semibold mr-3">
                            {currentAgent.charAt(0).toUpperCase()}
                          </div>
                          <div className="agent-info">
                            <span className="agent-label text-xs text-gray-500">Current Agent</span>
                            <h2 className="text-lg font-medium">{currentAgent}</h2>
                          </div>
                        </div>
                      </div>
                    )}
                    
                    <AgentConversation 
                      events={events} 
                      isProcessing={isProcessing} 
                    />
                  </div>
                )}

                {/* Chat Interface */}
                {selectedAgent.type === 'chat' && (
                  <div>
                    <div className="chat-history mb-4">
                      <AgentConversation 
                        events={events} 
                        isProcessing={isProcessing}
                      />
                    </div>
                    
                    {error && <div className="error mb-4 p-3 bg-red-100 text-red-700 rounded-lg">{error}</div>}
                    
                    {/* File upload for chat agents that need file uploads */}
                    {selectedAgent.type === 'chat' && selectedAgent.id !== 'airline-support' && (
                      <div>
                        <input 
                          ref={fileInputRef}
                          type="file" 
                          multiple 
                          accept="image/*" 
                          className="hidden" 
                          onChange={handleFileSelect}
                        />
                        
                        {/* Image Preview */}
                        {uploadedFiles.length > 0 && (
                          <div className="mb-4">
                            <div className="flex flex-wrap gap-2">
                              {uploadedFiles.map((file, index) => (
                                <div key={index} className="relative group">
                                  <img 
                                    src={file.url} 
                                    alt={file.name} 
                                    className="h-16 w-16 object-cover rounded-lg border border-gray-200"
                                  />
                                  <button
                                    className="absolute top-1 right-1 bg-red-500 text-white rounded-full w-5 h-5 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity text-xs"
                                    onClick={(e) => {
                                      e.stopPropagation();
                                      removeFile(index);
                                    }}
                                  >
                                    ×
                                  </button>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                    
                    <form onSubmit={handleSubmitChat} className="flex gap-2">
                      <input 
                        type="text" 
                        placeholder="Type your message..." 
                        className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 chat-input"
                        value={chatMessage}
                        onChange={(e) => setChatMessage(e.target.value)}
                        disabled={isProcessing}
                      />
                      
                      {/* Add file upload button */}
                      {selectedAgent.type === 'chat' && selectedAgent.id !== 'airline-support' && (
                        <button 
                          type="button"
                          onClick={triggerFileSelect}
                          className="px-3 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
                          disabled={isProcessing}
                        >
                          <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                          </svg>
                        </button>
                      )}
                      
                      <button 
                        type="submit"
                        className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
                        disabled={isProcessing || (!chatMessage.trim() && uploadedFiles.length === 0)}
                      >
                        <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                          <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
                        </svg>
                      </button>
                    </form>
                  </div>
                )}
              </div>
            ) : (
              /* Empty State */
              <div className="w-full lg:w-3/4 bg-white rounded-lg shadow-md p-6 flex flex-col items-center justify-center">
                <div className="text-center max-w-md py-12">
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-16 w-16 text-gray-300 mb-4 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
                  </svg>
                  <h3 className="text-xl font-medium text-gray-700 mb-2">Select an Agent System</h3>
                  <p className="text-gray-500 mb-6">Choose one of our agent systems from the list to get started:</p>
                  <div className="flex justify-center gap-4 flex-wrap">
                    {availableAgents.length > 0 && (
                      <>
                        <button 
                          onClick={() => handleAgentSelect(availableAgents.find(a => a.type === 'chat'))}
                          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                        >
                          Airline Support Bot
                        </button>
                        <button 
                          onClick={() => handleAgentSelect(availableAgents.find(a => a.id === 'card-support'))}
                          className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                        >
                          Card Block Assistant
                        </button>
                        <button 
                          onClick={() => handleAgentSelect(availableAgents.find(a => a.id === 'hr-support'))}
                          className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
                        >
                          HR Support Agent
                        </button>
                      </>
                    )}
                  </div>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>
    </ThemeProvider>
  );
}

export default App;