'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Message } from './Message';
import { ProjectSelector } from './ProjectSelector';
import { Citation } from './Citation';
import { useChatStore } from '@/store/chat-store';
import { api } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Send, Bot, AlertCircle } from 'lucide-react';

interface ChatWindowProps {
  investorId: string;
  investorName: string;
}

export function ChatWindow({ investorId, investorName }: ChatWindowProps) {
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamedMessage, setStreamedMessage] = useState('');
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  
  const {
    messages,
    selectedProject,
    projects,
    addMessage,
    setSelectedProject,
    loadProjects
  } = useChatStore();
  
  // Load projects on mount
  useEffect(() => {
    loadProjects();
  }, []);
  
  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamedMessage]);
  
  // Focus input on load
  useEffect(() => {
    inputRef.current?.focus();
  }, []);
  
  const handleSend = async () => {
    if (!input.trim() || isLoading) return;
    
    const userMessage = input.trim();
    setInput('');
    
    // Add user message to chat
    addMessage({
      id: Date.now().toString(),
      content: userMessage,
      role: 'user',
      timestamp: new Date(),
      sender: investorName
    });
    
    setIsLoading(true);
    setIsStreaming(true);
    setStreamedMessage('');
    
    try {
      // Create WebSocket connection for streaming
      const wsUrl = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000';
      const token = localStorage.getItem('token') || 'demo-token';
      const ws = new WebSocket(
        `${wsUrl}/api/v1/ws/chat?token=${token}`
      );
      
      ws.onopen = () => {
        ws.send(JSON.stringify({
          investor_message: userMessage,
          selected_project: selectedProject,
          session_id: investorId
        }));
      };
      
      let fullResponse = '';
      const citations: Array<{ path: string; anchor: string }> = [];
      let confidence: string = '';
      let currentProject = selectedProject;
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        switch (data.type) {
          case 'project_detected':
            // Handle auto-detected project
            currentProject = data.project;
            setSelectedProject(data.project);
            break;
            
          case 'project_selection':
            // Handle project selection request
            setSelectedProject(null);
            addMessage({
              id: Date.now().toString(),
              content: data.message,
              role: 'assistant',
              timestamp: new Date(),
              projectOptions: data.projects,
              requiresAction: true
            });
            setIsStreaming(false);
            setIsLoading(false);
            ws.close();
            break;
            
          case 'token':
            // Stream token
            if (data.content) {
              setStreamedMessage(prev => prev + data.content);
              fullResponse += data.content;
            }
            
            // Update project if provided in chunk
            if (data.project) {
              currentProject = data.project;
              setSelectedProject(data.project);
            }
            
            // Collect citations
            if (data.citations && data.citations.length > 0) {
              citations.push(...data.citations);
            }
            
            // Update confidence if provided
            if (data.confidence) {
              confidence = data.confidence;
            }
            
            if (data.done) {
              // Add completed message
              addMessage({
                id: Date.now().toString(),
                content: fullResponse,
                role: 'assistant',
                timestamp: new Date(),
                citations: citations.length > 0 ? citations : undefined,
                confidence: confidence || 'unknown',
                project: currentProject || data.project
              });
              
              setStreamedMessage('');
              setIsStreaming(false);
              setIsLoading(false);
              ws.close();
            }
            break;
            
          case 'error':
            addMessage({
              id: Date.now().toString(),
              content: `Error: ${data.message}`,
              role: 'assistant',
              timestamp: new Date(),
              isError: true
            });
            setIsStreaming(false);
            setIsLoading(false);
            ws.close();
            break;
        }
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        addMessage({
          id: Date.now().toString(),
          content: 'Connection error. Please try again.',
          role: 'assistant',
          timestamp: new Date(),
          isError: true
        });
        setIsStreaming(false);
        setIsLoading(false);
        ws.close();
      };
      
      ws.onclose = () => {
        setIsLoading(false);
        setIsStreaming(false);
        // Clear any remaining streamed message
        setStreamedMessage('');
      };
      
    } catch (error) {
      console.error('Chat error:', error);
      addMessage({
        id: Date.now().toString(),
        content: 'An error occurred. Please try again.',
        role: 'assistant',
        timestamp: new Date(),
        isError: true
      });
      setIsLoading(false);
      setIsStreaming(false);
    }
  };
  
  const handleProjectSelect = (projectId: string) => {
    setSelectedProject(projectId);
    addMessage({
      id: Date.now().toString(),
      content: `Now discussing ${projectId}. What would you like to know?`,
      role: 'assistant',
      timestamp: new Date(),
      project: projectId
    });
  };
  
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };
  
  return (
    <div className="flex flex-col h-screen max-w-6xl mx-auto p-4">
      {/* Header */}
      <div className="flex items-center justify-between mb-4 p-4 bg-white dark:bg-gray-800 rounded-lg shadow">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg">
            <Bot className="h-6 w-6 text-blue-600 dark:text-blue-300" />
          </div>
          <div>
            <h1 className="text-xl font-semibold">Investor Pitch Assistant</h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Evidence-based Q&A for investors
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-4">
          {selectedProject && (
            <div className="px-3 py-1 bg-green-100 dark:bg-green-900 rounded-full">
              <span className="text-sm font-medium text-green-800 dark:text-green-200">
                Project: {selectedProject}
              </span>
            </div>
          )}
          <div className="text-sm text-gray-500">
            {investorName}
          </div>
        </div>
      </div>
      
      {/* Chat Area */}
      <Card className="flex-1 flex flex-col overflow-hidden mb-4">
        <div className="flex-1 overflow-y-auto p-4">
          <div className="space-y-4">
            {messages.map((message) => (
              <Message
                key={message.id}
                message={message}
                onProjectSelect={handleProjectSelect}
              />
            ))}
            
            {isStreaming && streamedMessage && (
              <Message
                message={{
                  id: 'streaming',
                  content: streamedMessage,
                  role: 'assistant',
                  timestamp: new Date(),
                  isStreaming: true
                }}
              />
            )}
            
            <div ref={messagesEndRef} />
          </div>
        </div>
      </Card>
      
      {/* Input Area */}
      <div className="flex space-x-2">
        <input
          ref={inputRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder={
            selectedProject 
              ? `Ask about ${selectedProject}...`
              : "Type your question or select a project..."
          }
          disabled={isLoading}
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <Button
          onClick={handleSend}
          disabled={isLoading || !input.trim()}
          className="px-6"
        >
          {isLoading ? (
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
          ) : (
            <Send className="h-4 w-4" />
          )}
        </Button>
      </div>
      
      {/* Project Selector */}
      {!selectedProject && projects.length > 0 && (
        <ProjectSelector
          projects={projects}
          onSelect={handleProjectSelect}
          className="mt-4"
        />
      )}
      
      {/* Disclaimer */}
      <div className="mt-4 text-xs text-gray-500 dark:text-gray-400 text-center">
        <AlertCircle className="inline h-3 w-3 mr-1" />
        Responses are based strictly on approved project materials. No information is invented.
      </div>
    </div>
  );
}
